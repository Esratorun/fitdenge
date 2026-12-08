"""Özel oda uç noktaları – FR-13, FR-14, FR-15, FR-16, BR-02, BR-05, BR-08, BR-13, NFR-05,
NFR-06, UC-05, AC-09.1..AC-09.5, V-30, V-31, V-35..V-41 (SRS 5.2).

* ``GET /rooms/{id}/messages?after=``: mesajlar zaman sırasıyla ve günlük özet kartları (V-35).
* ``POST /rooms/{id}/messages``: mesaj veya karta yanıt (FR-13, FR-15).
* ``GET /rooms/{id}/program``: program gün gün, uyum yüzdesiyle (AC-09.1, FR-16).
* ``PUT /rooms/{id}/program``: program atama / güncelleme; yalnızca odanın uzmanı (FR-14, BR-02).
* ``PUT /program-items/{id}/status``: Tamamlandı / Atlandı; yalnızca danışan (FR-16, BR-08).
* ``GET /rooms/{id}/client-logs?date=``: danışan kayıtları, yalnızca odanın uzmanı, ACTIVE ve
  BR-13 penceresi (FR-15, AC-09.2, AC-09.5).
* ``POST /rooms/{id}/daily-summary``: "Bugünü uzmanıma gönder" (AC-09.3, V-40).

Erişim: odanın iki tarafı (diğerleri 403, olmayan oda 404). ACTIVE olmayan odaya yazma 409
(V-41). Okumadan önce süresi dolan abonelikler EXPIRED yapılır (V-30).
"""

from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.api.deps import current_user
from fitdenge.api.nutrition_schemas import day_summary_out
from fitdenge.api.room_schemas import (
    CardOut,
    ClientLogsOut,
    DailySummaryCreate,
    ItemStatusOut,
    ItemStatusUpdate,
    MessageCreate,
    MessageOut,
    MessagesOut,
    ProgramDayOut,
    ProgramItemOut,
    ProgramOut,
    ProgramUpdate,
    RoomProgramOut,
)
from fitdenge.api.subscription_schemas import PartyOut
from fitdenge.api.tracking_schemas import day_balance_out, water_day_out, workout_day_out
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.db import get_db
from fitdenge.models import DailySummaryCard, Food, Message, Program, ProgramItem, User
from fitdenge.services.energy import day_balance
from fitdenge.services.meals import day_summary
from fitdenge.services.rooms import (
    DayPlan,
    adherence,
    cards_of,
    client_logs_access,
    client_window_start,
    day_items,
    in_client_window,
    items_of,
    mark_item,
    messages_of,
    post_message,
    program_of,
    room_access,
    save_program,
    send_daily_summary,
)
from fitdenge.services.subscriptions import expire_and_commit
from fitdenge.services.tracking_date import is_editable
from fitdenge.services.water import water_day
from fitdenge.services.workouts import workouts_on

router = APIRouter(tags=["özel oda"])


def _party(db: Session, user_id: int) -> PartyOut:
    return PartyOut.model_validate(db.get_one(User, user_id), from_attributes=True)


def message_out(db: Session, message: Message) -> MessageOut:
    return MessageOut(
        id=message.id,
        sender=_party(db, message.sender_id),
        body=message.body,
        reply_to_card_id=message.reply_to_card_id,
        created_at=message.created_at,
    )


def card_out(db: Session, card: DailySummaryCard) -> CardOut:
    return CardOut(
        id=card.id,
        sender=_party(db, card.sender_id),
        summary_date=card.summary_date,
        kcal_in=card.kcal_in,
        kcal_burned=card.kcal_burned,
        water_ml=card.water_ml,
        note=card.note,
        created_at=card.created_at,
    )


def item_out(item: ProgramItem) -> ProgramItemOut:
    return ProgramItemOut.model_validate(item, from_attributes=True)


def program_out(db: Session, program: Program, current_day: date) -> ProgramOut:
    by_day: dict[date, list[ProgramItem]] = {}
    for item in items_of(db, program):
        by_day.setdefault(item.item_date, []).append(item)
    days = [
        ProgramDayOut(
            date=day,
            items=[item_out(i) for i in items],
            adherence_percent=adherence(items),
            markable=is_editable(day, current_day),
        )
        for day, items in sorted(by_day.items())
    ]
    return ProgramOut(
        program_type=program.program_type,
        start_date=program.start_date,
        end_date=program.end_date,
        updated_at=program.updated_at,
        days=days,
    )


# --- FR-13 ---------------------------------------------------------------------------------
@router.get("/rooms/{room_id}/messages")
def list_messages(
    room_id: int,
    after: int | None = Query(default=None, ge=0),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> MessagesOut:
    """FR-13: iki taraf da okur (salt okunur odada da, V-41); ``after`` ile yeni mesajlar (V-35)."""
    expire_and_commit(db, clock.now())
    access = room_access(db, user, room_id)
    return MessagesOut(
        messages=[message_out(db, m) for m in messages_of(db, access.room, after)],
        cards=[card_out(db, c) for c in cards_of(db, access.room)],
    )


@router.post("/rooms/{room_id}/messages", status_code=status.HTTP_201_CREATED)
def create_message(
    room_id: int,
    data: MessageCreate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> MessageOut:
    """FR-13, UC-05 5a / 7: 1-1000 karakter; salt okunur odada 409 (V-41)."""
    message = post_message(db, user, room_id, data.body, clock.now(), data.reply_to_card_id)
    return message_out(db, message)


# --- FR-14 / FR-16 -------------------------------------------------------------------------
@router.get("/rooms/{room_id}/program")
def get_program(
    room_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> RoomProgramOut:
    """AC-09.1: program gün gün; her günün uyum yüzdesi (FR-16)."""
    expire_and_commit(db, clock.now())
    access = room_access(db, user, room_id)
    program = program_of(db, access.room)
    return RoomProgramOut(program=program_out(db, program, today(clock)) if program else None)


@router.put("/rooms/{room_id}/program")
def put_program(
    room_id: int,
    data: ProgramUpdate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> RoomProgramOut:
    """FR-14, UC-05 1 / 1a, V-36..V-39; danışan 403 (TC-N-15), salt okunur oda 409 (V-41)."""
    current_day = today(clock)
    program = save_program(
        db,
        user,
        room_id,
        start=data.start_date,
        end=data.end_date,
        days=[DayPlan(d.date, d.items) for d in data.days],
        today=current_day,
        now=clock.now(),
    )
    return RoomProgramOut(program=program_out(db, program, current_day))


@router.put("/program-items/{item_id}/status")
def put_item_status(
    item_id: int,
    data: ItemStatusUpdate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ItemStatusOut:
    """FR-16, SRS 6.3, BR-08: danışan işaretler; günün uyum yüzdesi döner."""
    item = mark_item(db, user, item_id, data.status, today=today(clock), now=clock.now())
    program = db.get_one(Program, item.program_id)
    return ItemStatusOut(
        item=item_out(item),
        date=item.item_date,
        adherence_percent=adherence(day_items(db, program, item.item_date)),
    )


# --- FR-15 ---------------------------------------------------------------------------------
@router.get("/rooms/{room_id}/client-logs")
def get_client_logs(
    room_id: int,
    day: date | None = Query(default=None, alias="date"),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ClientLogsOut:
    """AC-09.2: salt okunur kayıtlar; BR-13 penceresi dışı tarih kayıt döndürmez (UC-05 6b);
    ACTIVE değilse veya istek yapan odanın uzmanı değilse 403 (AC-09.4, AC-09.5, RR-06)."""
    expire_and_commit(db, clock.now())
    access = client_logs_access(db, user, room_id)
    selected = day or today(clock)
    start = client_window_start(access.subscription)
    if not in_client_window(access.subscription, selected):
        return ClientLogsOut(
            date=selected,
            in_window=False,
            window_start=start,
            meals=None,
            water=None,
            workouts=None,
            energy=None,
            adherence_percent=None,
        )
    client = db.get_one(User, access.subscription.client_id)
    summary = day_summary(db, client, selected)
    food_ids = {item.food_id for group in summary.meals for item in group.items}
    rows = db.execute(select(Food.id, Food.name).where(Food.id.in_(food_ids)))
    names = {row.id: row.name for row in rows}
    program = program_of(db, access.room)
    return ClientLogsOut(
        date=selected,
        in_window=True,
        window_start=start,
        meals=day_summary_out(summary, names),
        water=water_day_out(water_day(db, client, selected)),
        workouts=workout_day_out(selected, workouts_on(db, client, selected)),
        energy=day_balance_out(day_balance(db, client, selected)),
        adherence_percent=adherence(day_items(db, program, selected)) if program else None,
    )


@router.post("/rooms/{room_id}/daily-summary", status_code=status.HTTP_201_CREATED)
def create_daily_summary(
    room_id: int,
    data: DailySummaryCreate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> CardOut:
    """AC-09.3, V-40: bugünün özeti; günde tek kart; salt okunur odada 409 (V-41)."""
    card = send_daily_summary(db, user, room_id, data.note, today=today(clock), now=clock.now())
    return card_out(db, card)
