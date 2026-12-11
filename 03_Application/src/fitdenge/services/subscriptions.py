"""M5 Abonelik – FR-11, FR-12, BR-02, BR-03, BR-04, BR-05, BR-06, NFR-08, UC-04, SRS 6.1, 6.3,
V-01, V-02, V-11, V-15, V-26, V-30, V-31.

* Uzman listesi (FR-11, BR-02): yalnızca başvurusu APPROVED uzmanlar; filtre uzman türüdür
  (V-15: Diyetisyen / Spor Koçu). Kontenjan: ACTIVE abonelik sayısı / 20 (BR-04).
* Abone olma (FR-12, SRS 6.1 K1-K5): kontroller ve kayıt yazma kilidi altında yapılır
  (``begin_write``; UC-04 5b, NFR-08): eşzamanlı son kontenjan isteklerinden yalnızca biri
  başarılı olur, kontenjan 20'yi aşmaz. Abonelik ve özel oda tek transaction'dadır; oda
  oluşturulamazsa abonelik de geri alınır (UC-04 6a, NFR-08).
* Abonelik başlangıçtaki aylık ücreti saklar (FR-12, RR-08); uzmanın sonradan yaptığı ücret
  değişikliği (V-26) yalnızca yeni abonelikleri etkiler; iade saklanan ücretten hesaplanır.
* Süre (BR-05, V-02): bitiş = başlangıç + 30 gün; now ≥ bitiş olan ACTIVE abonelik EXPIRED olur.
  V-30: ``expire_due`` hem periyodik zamanlayıcıda hem abonelikle ilgili her okuma/yazmadan
  önce çalışır; idempotenttir (ikinci çalışma hiçbir şeyi değiştirmez).
* İptal (BR-06, V-01): başlangıçtan itibaren geçen süre 72:00 dahil ≤ 72 saatse %100, sonra %0
  iade; süre mutlak zamandan (UTC) hesaplanır (TC-U-109). CANCELLED ve EXPIRED son durumdur:
  iptal 409, kayıtlar değişmez (AC-10.3, SRS 6.3, V-11).
"""

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import ColumnElement, Exists, exists, func, select, update
from sqlalchemy.orm import Session, sessionmaker

from fitdenge.core.clock import Clock, to_utc
from fitdenge.core.errors import AppError, ConflictError, ForbiddenError, NotFoundError
from fitdenge.db import begin_write
from fitdenge.models import (
    EXPERT_ROLES,
    ApplicationStatus,
    ExpertApplication,
    ExpertProfile,
    Room,
    Subscription,
    SubscriptionStatus,
    User,
    UserRole,
)

logger = logging.getLogger("fitdenge.subscriptions")

CAPACITY = 20  # BR-04
DURATION = timedelta(days=30)  # BR-05, V-02
REFUND_WINDOW = timedelta(hours=72)  # BR-06, V-01: 72:00 dahil
KURUS = Decimal("0.01")

# AC'lerdeki mesajlar birebir (UI-04).
CAPACITY_FULL_MESSAGE = "Kontenjan dolu"  # AC-08.2
SAME_ROLE_MESSAGES = {
    UserRole.DIETITIAN: "Aynı anda tek diyetisyen aboneliğiniz olabilir",  # AC-08.3
    UserRole.COACH: "Aynı anda tek spor koçu aboneliğiniz olabilir",  # AC-08.3 üslubu (V-07)
}
# AC'de metni olmayan mesajlar AC üslubunda Türkçe (V-07).
EXPERT_NOT_FOUND = "Uzman bulunamadı"  # SRS 6.1 K1
ALREADY_SUBSCRIBED_MESSAGE = "Bu uzmana zaten aktif aboneliğiniz var"  # SRS 6.1 K3
NOT_ACTIVE_MESSAGE = "Bu abonelik zaten iptal edilmiş veya sona ermiş"  # AC-10.3
SUBSCRIPTION_NOT_FOUND = "Abonelik bulunamadı"
ROOM_NOT_FOUND = "Oda bulunamadı"


# --- BR-05 / V-02 / V-30: süre dolumu ------------------------------------------------------
def expire_due(session: Session, now: datetime) -> int:
    """now ≥ bitiş olan ACTIVE abonelikleri EXPIRED yapar (V-02); commit etmez.

    İdempotent (V-30): süresi dolan kalmadıysa yazma yapılmaz ve 0 döner. Önce okunur ki
    dolan abonelik yokken yazma kilidi alınmasın.
    """
    due = (Subscription.status == SubscriptionStatus.ACTIVE) & (Subscription.ends_at <= now)
    if not session.scalar(select(exists().where(due))):
        return 0
    result = session.execute(
        update(Subscription).where(due).values(status=SubscriptionStatus.EXPIRED)
    )
    count = int(getattr(result, "rowcount", 0) or 0)
    logger.info("Süresi dolan %d abonelik EXPIRED yapıldı (BR-05)", count)
    return count


def expire_and_commit(session: Session, now: datetime) -> int:
    """Okuma uç noktalarından önce (V-30): süresi dolanlar EXPIRED yapılır ve kaydedilir."""
    count = expire_due(session, now)
    if count:
        session.commit()
    return count


def run_expiry(factory: sessionmaker[Session], clock: Clock) -> int:
    """Zamanlayıcının tek çalışması (V-30, SRS 6.3 "zamanlayıcı")."""
    with factory() as session:
        return expire_and_commit(session, clock.now())


# --- FR-11 uzman listesi ------------------------------------------------------------------
def _approved() -> Exists:
    """BR-02 APPROVED uzman. FR-20, V-50: pasif hesap listede görünmez ve abone alınamaz (404)."""
    return exists().where(
        ExpertApplication.user_id == User.id,
        ExpertApplication.status == ApplicationStatus.APPROVED,
        User.is_active.is_(True),
    )


def active_count(session: Session, expert_id: int) -> int:
    """BR-04: uzmanın ACTIVE abonelik (danışan) sayısı."""
    return (
        session.scalar(
            select(func.count())
            .select_from(Subscription)
            .where(
                Subscription.expert_id == expert_id,
                Subscription.status == SubscriptionStatus.ACTIVE,
            )
        )
        or 0
    )


@dataclass(frozen=True)
class ExpertCard:
    """FR-11: listede ve profilde gösterilen uzman bilgileri."""

    user: User
    profile: ExpertProfile
    active_clients: int

    @property
    def is_full(self) -> bool:
        return self.active_clients >= CAPACITY


def approved_experts(session: Session, role: UserRole | None = None) -> list[ExpertCard]:
    """FR-11, BR-02: APPROVED uzmanlar, ada göre; ``role`` verilirse yalnızca o tür (V-15)."""
    query = (
        select(User, ExpertProfile)
        .join(ExpertProfile, ExpertProfile.user_id == User.id)
        .where(User.role.in_(EXPERT_ROLES), _approved())
        .order_by(User.full_name, User.id)
    )
    if role is not None:
        query = query.where(User.role == role)
    rows = session.execute(query).all()
    return [ExpertCard(user, profile, active_count(session, user.id)) for user, profile in rows]


def approved_expert(session: Session, expert_id: int) -> ExpertCard:
    """FR-11 profil (UC-04 adım 3); APPROVED değilse veya yoksa 404 (SRS 6.1 K1, BR-02)."""
    row = session.execute(
        select(User, ExpertProfile)
        .join(ExpertProfile, ExpertProfile.user_id == User.id)
        .where(User.id == expert_id, User.role.in_(EXPERT_ROLES), _approved())
    ).first()
    if row is None:
        raise NotFoundError(EXPERT_NOT_FOUND, code="EXPERT_NOT_FOUND")
    user, profile = row
    return ExpertCard(user, profile, active_count(session, user.id))


# --- FR-12 abone olma (SRS 6.1) -----------------------------------------------------------
def _active_of(session: Session, client: User) -> list[Subscription]:
    return list(
        session.scalars(
            select(Subscription).where(
                Subscription.client_id == client.id,
                Subscription.status == SubscriptionStatus.ACTIVE,
            )
        )
    )


def subscription_block(session: Session, client: User, card: ExpertCard) -> ConflictError | None:
    """SRS 6.1 K2-K4 (K1 ``approved_expert``'te); engel yoksa None (K5)."""
    if card.is_full:
        return ConflictError(CAPACITY_FULL_MESSAGE, code="CAPACITY_FULL")  # K2, BR-04
    active = _active_of(session, client)
    if any(s.expert_id == card.user.id for s in active):
        return ConflictError(ALREADY_SUBSCRIBED_MESSAGE, code="ALREADY_SUBSCRIBED")  # K3
    role = card.user.role
    if any(s.expert_role == role for s in active):
        return ConflictError(SAME_ROLE_MESSAGES[role], code="SAME_ROLE_ACTIVE")  # K4, V-15
    return None


def create_room(session: Session, subscription: Subscription, now: datetime) -> Room:
    """Özel oda (FR-13, UC-04 adım 6); aboneliğin transaction'ında (NFR-08)."""
    room = Room(subscription_id=subscription.id, created_at=now)
    session.add(room)
    session.flush()
    return room


def subscribe(
    session: Session, client: User, expert_id: int, now: datetime
) -> tuple[Subscription, Room]:
    """FR-12, UC-04 adım 5-6: kilit altında 6.1 kontrolleri, ACTIVE abonelik + oda, commit.

    Herhangi bir hata (ör. oda oluşturulamaz, UC-04 6a) aboneliği de geri alır (NFR-08).
    """
    session.rollback()  # önceki okumalar kapanır; kilit kontrollerden önce alınır
    begin_write(session)
    try:
        expire_due(session, now)
        card = approved_expert(session, expert_id)  # K1
        block = subscription_block(session, client, card)
        if block is not None:
            raise block
        subscription = Subscription(
            client_id=client.id,
            expert_id=card.user.id,
            expert_role=card.user.role,
            status=SubscriptionStatus.ACTIVE,
            monthly_fee=card.profile.monthly_fee,  # FR-12, RR-08: başlangıç ücreti saklanır
            started_at=now,
            ends_at=now + DURATION,  # V-02
        )
        session.add(subscription)
        session.flush()
        room = create_room(session, subscription, now)
        session.commit()
    except AppError:
        session.commit()  # yalnızca süre dolumu (V-30) yazılmıştır; kural reddi kayıt açmaz
        raise
    except Exception:
        session.rollback()
        raise
    return subscription, room


# --- BR-06 iptal ve iade -------------------------------------------------------------------
def refund_for(fee: Decimal, started_at: datetime, cancelled_at: datetime) -> Decimal:
    """BR-06, V-01: geçen süre ≤ 72:00 ise %100, sonra %0; mutlak zaman (TC-U-109), Decimal."""
    elapsed = to_utc(cancelled_at) - to_utc(started_at)
    rate = Decimal(1) if elapsed <= REFUND_WINDOW else Decimal(0)
    return (fee * rate).quantize(KURUS, rounding=ROUND_HALF_UP)


def owned_subscription(session: Session, client: User, subscription_id: int) -> Subscription:
    """Aboneliğin sahibi danışan; yoksa 404, başkasınınsa 403 (NFR-05)."""
    subscription = session.get(Subscription, subscription_id)
    if subscription is None:
        raise NotFoundError(SUBSCRIPTION_NOT_FOUND)
    if subscription.client_id != client.id:
        raise ForbiddenError()
    return subscription


def cancel(session: Session, client: User, subscription_id: int, now: datetime) -> Subscription:
    """FR-12, BR-06: ACTIVE → CANCELLED, iade kaydı; ACTIVE değilse 409, kayıt değişmez."""
    session.rollback()
    begin_write(session)
    try:
        expire_due(session, now)
        subscription = owned_subscription(session, client, subscription_id)
        if subscription.status != SubscriptionStatus.ACTIVE:
            raise ConflictError(NOT_ACTIVE_MESSAGE, code="SUBSCRIPTION_NOT_ACTIVE")
        subscription.status = SubscriptionStatus.CANCELLED
        subscription.cancelled_at = now
        subscription.refund_amount = refund_for(
            subscription.monthly_fee, subscription.started_at, now
        )
        session.commit()
    except AppError:
        session.commit()  # yalnızca süre dolumu (V-30) yazılmıştır; kayıt değişmez (AC-10.3)
        raise
    except Exception:
        session.rollback()
        raise
    return subscription


# --- Aboneliklerim ve oda özeti (V-31) -----------------------------------------------------
@dataclass(frozen=True)
class SubscriptionView:
    """Aboneliklerim satırı ve oda özeti: abonelik, taraflar ve oda."""

    subscription: Subscription
    client: User
    expert: User
    room: Room | None


def _views(session: Session, condition: ColumnElement[bool]) -> list[SubscriptionView]:
    rows = session.execute(
        select(Subscription, Room)
        .outerjoin(Room, Room.subscription_id == Subscription.id)
        .where(condition)
        .order_by(Subscription.started_at.desc(), Subscription.id.desc())
    )
    return [
        SubscriptionView(
            subscription,
            session.get_one(User, subscription.client_id),
            session.get_one(User, subscription.expert_id),
            room,
        )
        for subscription, room in rows
    ]


def view_of(session: Session, subscription: Subscription) -> SubscriptionView:
    return _views(session, Subscription.id == subscription.id)[0]


def subscriptions_of(session: Session, client: User) -> list[SubscriptionView]:
    """Aboneliklerim: danışanın tüm abonelikleri (ACTIVE, CANCELLED, EXPIRED), yeniden eskiye."""
    return _views(session, Subscription.client_id == client.id)


def room_view(session: Session, user: User, room_id: int) -> SubscriptionView:
    """V-31: oda özeti yalnızca aboneliğin iki tarafına açıktır (NFR-05, AC-09.5); yoksa 404."""
    room = session.get(Room, room_id)
    if room is None:
        raise NotFoundError(ROOM_NOT_FOUND)
    subscription = session.get_one(Subscription, room.subscription_id)
    if user.id not in (subscription.client_id, subscription.expert_id):
        raise ForbiddenError()
    return view_of(session, subscription)
