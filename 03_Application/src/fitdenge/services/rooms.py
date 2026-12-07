"""M6 Özel oda – FR-13, FR-14, FR-15, FR-16, BR-02, BR-05, BR-08, BR-13, NFR-05, NFR-08, UC-05,
SRS 6.3, V-08, V-11, V-12, V-30, V-31, V-35..V-41.

* Erişim (V-31, NFR-05, AC-09.5): odayı yalnızca aboneliğin danışanı ve uzmanı görür; diğerleri
  403, olmayan oda 404.
* Salt okunur oda (BR-05, V-41): abonelik ACTIVE değilse mesaj, program, günlük özet ve madde
  işareti yazma istekleri 409 ``ROOM_READ_ONLY``; okuma açık kalır.
* Yazma işlemleri ``begin_write`` kilidi altında (M5 kalıbı, NFR-08): süre dolumu (V-30), ACTIVE
  denetimi ve kayıt aynı işlemdedir; aynı anda gelen iki istek güncel durumu görür.
* Mesaj (FR-13, UC-05 7a): kırpılarak 1-1000 karakter, zaman sırasıyla; ``after`` ile yalnızca
  yeni mesajlar (V-35). Uzmanın karta yanıtı ``replyToCardId`` ile karta bağlanır (FR-15);
  danışan karta yanıt veremez, 403 (V-42), normal mesaj yazar (UC-05 5a).
* Program (FR-14, V-36..V-39): yalnızca odanın uzmanı atar/günceller; tür uzman türünden.
* Madde işareti (FR-16, SRS 6.3, BR-08): yalnızca danışan; Tamamlandı ↔ Atlandı; BEKLİYOR'a dönüş
  409; madde günü bugün..bugün−7 dışında 400. Uyum = tamamlanan / toplam × 100, half-up (V-12).
* Danışan kayıtları (FR-15, BR-13, RR-06): yalnızca ACTIVE abonelikte odanın uzmanı; tarih
  abonelik başlangıç gününden 7 gün öncesinden itibaren (V-08), pencere dışı tarih kayıt döndürmez.
* Günlük özet (FR-15, V-40): danışan, bugünün değerleriyle günde tek kart; not 0-500.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.clock import local_date
from fitdenge.core.errors import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    ValidationAppError,
)
from fitdenge.db import begin_write
from fitdenge.models import (
    DailySummaryCard,
    Message,
    Program,
    ProgramItem,
    ProgramItemStatus,
    ProgramType,
    Room,
    Subscription,
    SubscriptionStatus,
    User,
    UserRole,
)
from fitdenge.services.energy import day_balance
from fitdenge.services.subscriptions import ROOM_NOT_FOUND, expire_due
from fitdenge.services.tracking_date import FUTURE_DATE_MESSAGE, LOCKED_MESSAGE, earliest_date
from fitdenge.services.water import water_day

# V-41 (AC-09.4 "Abonelik sona erdi" uyarısı); M5 oda özetindeki metinlerle aynı.
READ_ONLY_MESSAGES = {
    SubscriptionStatus.CANCELLED: "Abonelik iptal edildi; oda salt okunur.",
    SubscriptionStatus.EXPIRED: "Abonelik sona erdi; oda salt okunur.",
}
# AC'de metni olmayan mesajlar AC üslubunda (V-07).
CLIENT_LOGS_CLOSED = "Abonelik aktif değil; danışan kayıtları görüntülenemez"  # BR-13, RR-06
CARD_NOT_FOUND = "Günlük özet kartı bulunamadı"
ITEM_NOT_FOUND = "Program maddesi bulunamadı"
SUMMARY_EXISTS = "Bugünün özeti zaten gönderildi"  # V-40
NO_PENDING_BACK = "Madde Bekliyor durumuna geri alınamaz"  # SRS 6.3, V-11
START_IN_PAST = "Program başlangıcı bugünden önce olamaz"  # V-36
END_BEFORE_START = "Bitiş tarihi başlangıç tarihinden önce olamaz"  # V-36
PAST_LOCKED = "Bugünden önceki günler değiştirilemez"  # V-38
DAYS_MISMATCH = "Aralıktaki her gün için bir kez madde girilmelidir"  # V-37

CLIENT_LOG_WINDOW = timedelta(days=7)  # BR-13, V-08
PROGRAM_TYPES = {UserRole.DIETITIAN: ProgramType.DIET, UserRole.COACH: ProgramType.EXERCISE}


# --- Erişim ve salt okunur oda ---------------------------------------------------------------
@dataclass(frozen=True)
class RoomAccess:
    """Oda, aboneliği ve isteği yapanın odadaki rolü."""

    room: Room
    subscription: Subscription
    is_client: bool

    @property
    def is_expert(self) -> bool:
        return not self.is_client

    @property
    def read_only(self) -> bool:
        return self.subscription.status != SubscriptionStatus.ACTIVE


def room_access(session: Session, user: User, room_id: int) -> RoomAccess:
    """V-31, NFR-05: oda yoksa 404; aboneliğin tarafı değilse 403."""
    room = session.get(Room, room_id)
    if room is None:
        raise NotFoundError(ROOM_NOT_FOUND)
    subscription = session.get_one(Subscription, room.subscription_id)
    if user.id not in (subscription.client_id, subscription.expert_id):
        raise ForbiddenError()
    return RoomAccess(room, subscription, user.id == subscription.client_id)


def ensure_writable(access: RoomAccess) -> None:
    """BR-05, V-41: ACTIVE olmayan odaya yazma 409 ``ROOM_READ_ONLY``."""
    if access.read_only:
        raise ConflictError(READ_ONLY_MESSAGES[access.subscription.status], code="ROOM_READ_ONLY")


def ensure_client(access: RoomAccess) -> None:
    if not access.is_client:
        raise ForbiddenError()


def ensure_expert(access: RoomAccess) -> None:
    if not access.is_expert:
        raise ForbiddenError()


def write[T](session: Session, now: datetime, action: Callable[[], T]) -> T:
    """Yazma kilidi altında süre dolumu (V-30) + işlem + commit (NFR-08, M5 ``subscribe`` kalıbı).

    Kural reddinde (AppError) yalnızca süre dolumu yazılmış olabilir; o kaydedilir. Diğer
    hatalarda her şey geri alınır.
    """
    session.rollback()
    begin_write(session)
    try:
        expire_due(session, now)
        result = action()
        session.commit()
    except AppError:
        session.commit()
        raise
    except Exception:
        session.rollback()
        raise
    return result


def writable_access(session: Session, user: User, room_id: int) -> RoomAccess:
    access = room_access(session, user, room_id)
    ensure_writable(access)
    return access


# --- FR-13 mesajlar ---------------------------------------------------------------------------
def messages_of(session: Session, room: Room, after: int | None = None) -> list[Message]:
    """FR-13: odanın mesajları zaman sırasıyla; ``after`` verilirse yalnızca daha yeni kimlikler
    (V-35 yoklaması)."""
    query = select(Message).where(Message.room_id == room.id)
    if after is not None:
        query = query.where(Message.id > after)
    return list(session.scalars(query.order_by(Message.created_at, Message.id)))


def cards_of(session: Session, room: Room) -> list[DailySummaryCard]:
    """FR-15: odanın günlük özet kartları, eskiden yeniye."""
    return list(
        session.scalars(
            select(DailySummaryCard)
            .where(DailySummaryCard.room_id == room.id)
            .order_by(DailySummaryCard.created_at, DailySummaryCard.id)
        )
    )


def _card_in_room(session: Session, room: Room, card_id: int) -> DailySummaryCard:
    card = session.get(DailySummaryCard, card_id)
    if card is None or card.room_id != room.id:
        raise ValidationAppError(CARD_NOT_FOUND, field_errors={"replyToCardId": CARD_NOT_FOUND})
    return card


def post_message(
    session: Session,
    user: User,
    room_id: int,
    body: str,
    now: datetime,
    reply_to_card_id: int | None = None,
) -> Message:
    """FR-13 (UC-05 5a, 7), FR-15 karta yanıt (AC-09.3, V-42: yalnızca uzman); ``body`` şemada
    1-1000 doğrulanmıştır."""

    def action() -> Message:
        access = writable_access(session, user, room_id)
        if reply_to_card_id is not None:
            ensure_expert(access)  # V-42, AC-09.3: karta yanıtı yalnızca uzman yazar; danışan 403
            _card_in_room(session, access.room, reply_to_card_id)
        message = Message(
            room_id=access.room.id,
            sender_id=user.id,
            body=body,
            reply_to_card_id=reply_to_card_id,
            created_at=now,
        )
        session.add(message)
        session.flush()
        return message

    return write(session, now, action)


# --- FR-14 program ---------------------------------------------------------------------------
@dataclass(frozen=True)
class DayPlan:
    """İstekteki bir gün: tarih ve kırpılmış madde metinleri (V-37 şemada doğrulanır)."""

    day: date
    items: list[str]


def program_of(session: Session, room: Room) -> Program | None:
    return session.scalars(select(Program).where(Program.room_id == room.id)).first()


def items_of(session: Session, program: Program) -> list[ProgramItem]:
    return list(
        session.scalars(
            select(ProgramItem)
            .where(ProgramItem.program_id == program.id)
            .order_by(ProgramItem.item_date, ProgramItem.position, ProgramItem.id)
        )
    )


def subscription_end_day(subscription: Subscription) -> date:
    """V-36: aboneliğin bitiş günü (Europe/Istanbul takvim günü, V-08)."""
    return local_date(subscription.ends_at)


def subscription_start_day(subscription: Subscription) -> date:
    return local_date(subscription.started_at)


def _check_range(start: date, end: date, today: date, last_day: date, has_past: bool) -> None:
    """V-36: başlangıç ≥ bugün (yeni program ya da geçmiş günü olmayan program), başlangıç ≤
    bitiş ≤ abonelik bitiş günü."""
    errors: dict[str, str] = {}
    if start < today and not has_past:
        errors["startDate"] = START_IN_PAST
    if end < start:
        errors["endDate"] = END_BEFORE_START
    elif end > last_day:
        errors["endDate"] = f"Bitiş tarihi abonelik bitiş gününü ({last_day:%d.%m.%Y}) aşamaz"
    if errors:
        raise ValidationAppError(next(iter(errors.values())), field_errors=errors)


def _check_days(start: date, end: date, days: list[DayPlan]) -> None:
    """V-37: aralıktaki her gün tam bir kez, sırayla."""
    expected = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    if [d.day for d in days] != expected:
        raise ValidationAppError(DAYS_MISMATCH, field_errors={"days": DAYS_MISMATCH})


def _past_plan(items: list[ProgramItem], today: date) -> dict[date, list[str]]:
    plan: dict[date, list[str]] = {}
    for item in items:
        if item.item_date < today:
            plan.setdefault(item.item_date, []).append(item.description)
    return plan


def _check_past_unchanged(old: list[ProgramItem], days: list[DayPlan], today: date) -> None:
    """V-38 (BUG-004): bugünden önceki günler kilitlidir. İstekte olmayan geçmiş günler (eski
    programın günleri ve aradaki boş günler) olduğu gibi korunur; istekte gelen her geçmiş gün
    kayıtlı haliyle (madde metinleri, sırasıyla) aynı olmalıdır, aksi 400."""
    stored = _past_plan(old, today)
    if any(stored.get(d.day) != d.items for d in days if d.day < today):
        raise ValidationAppError(PAST_LOCKED, field_errors={"days": PAST_LOCKED})


def _take_match(old_day: list[ProgramItem], text: str) -> ProgramItem | None:
    """V-38: aynı gün + aynı metinli ilk eşleşmeyen eski madde."""
    for item in old_day:
        if item.description == text:
            old_day.remove(item)
            return item
    return None


def _place_day(
    session: Session, program: Program, plan: DayPlan, old_day: list[ProgramItem]
) -> None:
    """V-38, BUG-005: günün maddeleri istekteki sırayla; eşleşen eski madde yerinde kalır
    (kimliği ve işareti değişmez), diğerleri yeni kimlikle BEKLİYOR eklenir."""
    for position, text in enumerate(plan.items):
        kept = _take_match(old_day, text)
        if kept is not None:
            kept.position = position
            continue
        session.add(
            ProgramItem(
                program_id=program.id,
                item_date=plan.day,
                position=position,
                description=text,
                status=ProgramItemStatus.PENDING,
            )
        )


def _rewrite_from_today(
    session: Session, program: Program, old: list[ProgramItem], days: list[DayPlan], today: date
) -> None:
    """V-38, BUG-005: bugün ve sonrası istekteki gibi olur (``_place_day``); kullanılmayan eski
    madde silinir (kimliği yeniden verilmez, AUTOINCREMENT). Geçmiş günlere dokunulmaz."""
    remaining: dict[date, list[ProgramItem]] = {}
    for item in old:
        if item.item_date >= today:
            remaining.setdefault(item.item_date, []).append(item)
    for plan in (d for d in days if d.day >= today):
        _place_day(session, program, plan, remaining.setdefault(plan.day, []))
    for unused in remaining.values():
        for item in unused:
            session.delete(item)


def save_program(
    session: Session,
    user: User,
    room_id: int,
    *,
    start: date,
    end: date,
    days: list[DayPlan],
    today: date,
    now: datetime,
) -> Program:
    """FR-14, UC-05 1 / 1a: program atama veya güncelleme (V-36..V-39)."""

    def action() -> Program:
        access = writable_access(session, user, room_id)
        ensure_expert(access)  # FR-14, BR-02: atayan odanın (onaylı) uzmanıdır; danışan 403
        program = program_of(session, access.room)
        old = items_of(session, program) if program else []
        has_past = program is not None and program.start_date < today
        _check_range(start, end, today, subscription_end_day(access.subscription), has_past)
        _check_days(start, end, days)
        _check_past_unchanged(old, days, today)
        if program is None:
            program = Program(
                room_id=access.room.id,
                program_type=PROGRAM_TYPES[UserRole(access.subscription.expert_role)],  # V-39
                start_date=start,
                end_date=end,
                created_at=now,
            )
            session.add(program)
            session.flush()
        else:
            # V-38 (BUG-004): geçmiş günü olan programın başlangıcı korunur (istek bugünden
            # başlayabilir; aradaki boş günler boş kalır).
            first = min(program.start_date, start) if has_past else start
            program.start_date, program.end_date, program.updated_at = first, end, now
        _rewrite_from_today(session, program, old, days, today)
        session.flush()
        return program

    return write(session, now, action)


# --- FR-16 madde işareti ve uyum yüzdesi -----------------------------------------------------
def adherence(items: list[ProgramItem]) -> int | None:
    """FR-16, V-12: tamamlanan / toplam × 100, tam sayıya half-up; madde yoksa None."""
    if not items:
        return None
    done = sum(1 for item in items if item.status == ProgramItemStatus.COMPLETED)
    value = Decimal(done * 100) / Decimal(len(items))
    return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _check_item_day(item_date: date, today: date) -> None:
    """BR-08 (V-08): madde günü bugün..bugün−7; dışı 400, alan ``status``. Mesajlar takip
    kayıtlarıyla aynıdır (AC-05.4 "Gelecek tarihe kayıt girilemez", TC-U-102)."""
    message = None
    if item_date > today:
        message = FUTURE_DATE_MESSAGE
    elif item_date < earliest_date(today):
        message = LOCKED_MESSAGE
    if message:
        raise ValidationAppError(message, field_errors={"status": message})


def apply_item_status(
    item: ProgramItem, status: ProgramItemStatus, *, today: date, now: datetime
) -> ProgramItem:
    """FR-16, SRS 6.3 geçişleri (veritabanısız birim, TC-U-98..103): Bekliyor → Tamamlandı /
    Atlandı ve ikisi arasında değişim; Bekliyor'a geri dönüş 409 (V-11); BR-08 penceresi
    dışı 400. Hatada madde değişmez."""
    if status == ProgramItemStatus.PENDING:
        raise ConflictError(NO_PENDING_BACK, code="ITEM_STATUS_INVALID")  # V-11
    _check_item_day(item.item_date, today)
    item.status = status
    item.status_updated_at = now
    return item


def item_access(session: Session, user: User, item_id: int) -> tuple[ProgramItem, RoomAccess]:
    item = session.get(ProgramItem, item_id)
    if item is None:
        raise NotFoundError(ITEM_NOT_FOUND)
    program = session.get_one(Program, item.program_id)
    return item, room_access(session, user, program.room_id)


def mark_item(
    session: Session,
    user: User,
    item_id: int,
    status: ProgramItemStatus,
    *,
    today: date,
    now: datetime,
) -> ProgramItem:
    """FR-16, SRS 6.3: danışan Tamamlandı/Atlandı işaretler veya ikisi arasında değiştirir."""

    def action() -> ProgramItem:
        item, access = item_access(session, user, item_id)
        ensure_client(access)  # FR-16: işaretleyen danışandır; uzman 403 (TC-I-53)
        ensure_writable(access)  # V-41
        apply_item_status(item, status, today=today, now=now)
        session.flush()
        return item

    return write(session, now, action)


def day_items(session: Session, program: Program, day: date) -> list[ProgramItem]:
    return list(
        session.scalars(
            select(ProgramItem)
            .where(ProgramItem.program_id == program.id, ProgramItem.item_date == day)
            .order_by(ProgramItem.position, ProgramItem.id)
        )
    )


# --- FR-15 danışan kayıtları (BR-13) ---------------------------------------------------------
def client_window_start(subscription: Subscription) -> date:
    """BR-13, V-08: abonelik başlangıç gününden 7 takvim günü öncesi."""
    return subscription_start_day(subscription) - CLIENT_LOG_WINDOW


def client_logs_access(session: Session, user: User, room_id: int) -> RoomAccess:
    """BR-13, RR-06, AC-09.5: yalnızca odanın uzmanı ve yalnızca ACTIVE abonelikte; aksi 403."""
    access = room_access(session, user, room_id)
    ensure_expert(access)
    if access.read_only:
        raise ForbiddenError(CLIENT_LOGS_CLOSED, code="CLIENT_LOGS_CLOSED")
    return access


def in_client_window(subscription: Subscription, day: date) -> bool:
    """BR-13: pencere başlangıcı ve sonrası; pencere dışı tarih kayıt döndürmez (UC-05 6b)."""
    return day >= client_window_start(subscription)


# --- FR-15 günlük özet (V-40) ----------------------------------------------------------------
def send_daily_summary(
    session: Session, user: User, room_id: int, note: str | None, *, today: date, now: datetime
) -> DailySummaryCard:
    """AC-09.3, V-40: bugünün alınan/yakılan kalori ve su değerleriyle tek kart."""

    def action() -> DailySummaryCard:
        access = writable_access(session, user, room_id)
        ensure_client(access)
        exists = session.scalar(
            select(DailySummaryCard.id).where(
                DailySummaryCard.room_id == access.room.id,
                DailySummaryCard.summary_date == today,
            )
        )
        if exists is not None:
            raise ConflictError(SUMMARY_EXISTS, code="DAILY_SUMMARY_EXISTS")
        balance = day_balance(session, user, today)
        card = DailySummaryCard(
            room_id=access.room.id,
            sender_id=user.id,
            summary_date=today,
            kcal_in=balance.intake_kcal,
            kcal_burned=balance.burned_kcal,
            water_ml=water_day(session, user, today).consumed_ml,
            note=note,
            created_at=now,
        )
        session.add(card)
        session.flush()
        return card

    return write(session, now, action)
