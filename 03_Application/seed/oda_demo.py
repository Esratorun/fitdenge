"""M6 demo özel oda verisi – FR-13, FR-14, FR-15, FR-16, BR-05, BR-08, V-38, V-40, V-41.

``python -m seed --demo`` ile M5 aboneliklerinden sonra yüklenir:

* demo.kullanici1 ↔ demo.diyetisyen1 (ACTIVE, dün başladı): dünden itibaren 7 günlük, günde 3
  maddelik program; dünün maddeleri işaretli (2 Tamamlandı, 1 Atlandı → %67), bugünün ilk
  maddesi Tamamlandı; dört mesaj, dünün günlük özet kartı ve uzmanın karta yanıtı.
* demo.kullanici2 ↔ demo.koc1 (EXPIRED, 40 gün önce başladı): iki mesajlı salt okunur oda
  (AC-09.4, V-41).

Tekrar çalıştırıldığında çoğaltmaz: odasında program / mesaj / kart varsa o kısım atlanır. Tüm
metinler uydurmadır.
"""

from datetime import datetime, time, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.clock import ISTANBUL, local_date
from fitdenge.models import (
    DailySummaryCard,
    Message,
    Program,
    ProgramItem,
    ProgramItemStatus,
    Room,
    Subscription,
    User,
    UserRole,
)
from fitdenge.services.rooms import PROGRAM_TYPES

ACTIVE_ROOM = ("demo.kullanici1@ornek.com", "demo.diyetisyen1@ornek.com")
EXPIRED_ROOM = ("demo.kullanici2@ornek.com", "demo.koc1@ornek.com")

PROGRAM_DAYS = 7
PROGRAM_ITEMS = (
    "Kahvaltıda yulaf ve bir porsiyon meyve",
    "Öğlen sebze yemeği ve yoğurt",
    "Gün içinde 2 L su",
)
_C, _S = ProgramItemStatus.COMPLETED, ProgramItemStatus.SKIPPED
# Gün farkı (0 = program başlangıcı / dün) → maddelerin işaretleri (BR-08 penceresinde).
MARKS = {0: (_C, _C, _S), 1: (_C,)}

# (gönderen: "client"/"expert", metin, başlangıçtan saat farkı)
ACTIVE_MESSAGES = (
    ("client", "Merhaba, programı inceledim. Akşam öğünü için önerin var mı?", 1),
    ("expert", "Merhaba! Akşam hafif bir çorba ve salata iyi olur.", 2),
    ("client", "Teşekkürler, yarın deneyeceğim.", 3),
)
CARD_REPLY = "Dün güzel gitmiş; suyu bugün de unutmayalım."
EXPIRED_MESSAGES = (
    ("client", "Antrenman planı için teşekkürler.", 1),
    ("expert", "Rica ederim, başarılar!", 2),
)


def _room(session: Session, client_email: str, expert_email: str) -> tuple[Room, Subscription]:
    client = session.scalars(select(User).where(User.email == client_email)).one()
    expert = session.scalars(select(User).where(User.email == expert_email)).one()
    subscription = session.scalars(
        select(Subscription)
        .where(Subscription.client_id == client.id, Subscription.expert_id == expert.id)
        .order_by(Subscription.id)
    ).first()
    assert subscription is not None, "M5 demo abonelikleri önce yüklenmelidir"
    room = session.scalars(select(Room).where(Room.subscription_id == subscription.id)).one()
    return room, subscription


def _sender(subscription: Subscription, who: str) -> int:
    return subscription.client_id if who == "client" else subscription.expert_id


def _seed_messages(
    session: Session,
    room: Room,
    subscription: Subscription,
    messages: tuple[tuple[str, str, int], ...],
) -> bool:
    if session.scalar(select(Message.id).where(Message.room_id == room.id)) is not None:
        return False
    for who, body, hours in messages:
        session.add(
            Message(
                room_id=room.id,
                sender_id=_sender(subscription, who),
                body=body,
                created_at=subscription.started_at + timedelta(hours=hours),
            )
        )
    session.flush()
    return True


def _seed_program(session: Session, room: Room, subscription: Subscription) -> bool:
    """FR-14 + FR-16: abonelik başlangıç gününden 7 gün; dün ve bugün işaretli (V-12)."""
    if session.scalar(select(Program.id).where(Program.room_id == room.id)) is not None:
        return False
    start = local_date(subscription.started_at)
    program = Program(
        room_id=room.id,
        program_type=PROGRAM_TYPES[UserRole(subscription.expert_role)],
        start_date=start,
        end_date=start + timedelta(days=PROGRAM_DAYS - 1),
        created_at=subscription.started_at,
    )
    session.add(program)
    session.flush()
    for offset in range(PROGRAM_DAYS):
        marks = MARKS.get(offset, ())
        for index, text in enumerate(PROGRAM_ITEMS):
            status = marks[index] if index < len(marks) else ProgramItemStatus.PENDING
            marked_at = subscription.started_at + timedelta(days=offset)
            session.add(
                ProgramItem(
                    program_id=program.id,
                    item_date=start + timedelta(days=offset),
                    position=index,
                    description=text,
                    status=status,
                    status_updated_at=None if status == ProgramItemStatus.PENDING else marked_at,
                )
            )
    session.flush()
    return True


def _card_sent_at(started_at: datetime) -> datetime:
    """V-40 (PR #13 notu 6): kart, başlığındaki gün (başlangıç günü) içinde gönderilmiş olmalı;
    API yalnızca bugünün özetini kabul ettiği için başka gün oluşamaz. Başlangıçtan 11 saat sonra,
    en geç o günün 23:59:59'u (Europe/Istanbul)."""
    next_day = local_date(started_at) + timedelta(days=1)
    day_end = datetime.combine(next_day, time(0), tzinfo=ISTANBUL) - timedelta(seconds=1)
    return min(started_at + timedelta(hours=11), day_end)


def _seed_card(session: Session, room: Room, subscription: Subscription) -> bool:
    """FR-15, AC-09.3: başlangıç gününün özeti (uydurma değerler) ve uzmanın yanıtı."""
    if session.scalar(select(DailySummaryCard.id).where(DailySummaryCard.room_id == room.id)):
        return False
    sent_at = _card_sent_at(subscription.started_at)
    card = DailySummaryCard(
        room_id=room.id,
        sender_id=subscription.client_id,
        summary_date=local_date(subscription.started_at),
        kcal_in=Decimal("1850.0"),
        kcal_burned=320,
        water_ml=1750,
        note="Akşam yürüyüşünü yaptım.",
        created_at=sent_at,
    )
    session.add(card)
    session.flush()
    session.add(
        Message(
            room_id=room.id,
            sender_id=subscription.expert_id,
            body=CARD_REPLY,
            reply_to_card_id=card.id,
            # yanıt karttan sonra ve şimdiden (= başlangıç + 1 gün) önce
            created_at=min(
                sent_at + timedelta(hours=1), subscription.started_at + timedelta(days=1)
            ),
        )
    )
    session.flush()
    return True


def seed_demo_rooms(session: Session) -> dict[str, int]:
    """M6 demo verisini yükler; eklenen program / mesaj grubu / kart sayısını döndürür. Zamanlar
    abonelik başlangıcından türetilir (tekrar çalıştırmada aynı kalır)."""
    created = {"program": 0, "mesaj": 0, "özet kartı": 0}
    room, subscription = _room(session, *ACTIVE_ROOM)
    created["program"] += _seed_program(session, room, subscription)
    created["mesaj"] += _seed_messages(session, room, subscription, ACTIVE_MESSAGES)
    created["özet kartı"] += _seed_card(session, room, subscription)
    room, subscription = _room(session, *EXPIRED_ROOM)
    created["mesaj"] += _seed_messages(session, room, subscription, EXPIRED_MESSAGES)
    return created
