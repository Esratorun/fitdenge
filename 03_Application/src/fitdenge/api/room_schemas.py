"""M6 istek ve yanıt gövdeleri – FR-13, FR-14, FR-15, FR-16, NFR-06, UC-05 7a, V-12, V-35..V-41.

Alan adları camelCase'dir; fazladan alan 400 ile reddedilir (NFR-06; V-39: ``programType``
gönderilirse "Bu alan kabul edilmiyor."). Kalori JSON'da metindir (Decimal, BR-12). Zamanlar
Europe/Istanbul ofsetiyle döner (V-08). Kullanıcı metinleri olduğu gibi döner; arayüz HTML olarak
işlemez (NFR-06).
"""

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator

from fitdenge.api.expert_schemas import IstanbulDateTime
from fitdenge.api.nutrition_schemas import DaySummaryOut, Out
from fitdenge.api.subscription_schemas import PartyOut
from fitdenge.api.tracking_schemas import DayBalanceOut, WaterDayOut, WorkoutDayOut
from fitdenge.models import ProgramItemStatus, ProgramType
from fitdenge.services.registration import ApiModel

MESSAGE_MAX = 1000  # FR-13
ITEM_TEXT_MAX = 200  # V-37
ITEMS_MIN, ITEMS_MAX = 1, 10  # V-37
NOTE_MAX = 500  # V-40

MESSAGE_LENGTH = "Mesaj 1-1000 karakter olmalı"  # FR-13, UC-05 7a (V-07 üslubu)
ITEM_LENGTH = "Madde 1-200 karakter olmalı"  # V-37
ITEM_COUNT = "Her günde 1-10 madde olmalı"  # V-37
NOTE_LENGTH = "Not en fazla 500 karakter olabilir"  # V-40


def check_message(value: str) -> str:
    """FR-13, UC-05 7a: kırpılarak 1-1000 karakter (yalnız boşluk boş sayılır)."""
    text = value.strip()
    if not 1 <= len(text) <= MESSAGE_MAX:
        raise ValueError(MESSAGE_LENGTH)
    return text


def check_item_text(value: str) -> str:
    """V-37: madde metni kırpılarak 1-200 karakter."""
    text = value.strip()
    if not 1 <= len(text) <= ITEM_TEXT_MAX:
        raise ValueError(ITEM_LENGTH)
    return text


def check_item_count(items: list[str]) -> list[str]:
    """V-37: her günde 1-10 madde."""
    if not ITEMS_MIN <= len(items) <= ITEMS_MAX:
        raise ValueError(ITEM_COUNT)
    return items


def check_note(value: str | None) -> str | None:
    """V-40: not isteğe bağlı, kırpılarak 0-500; boş not saklanmaz (None)."""
    if value is None:
        return None
    text = value.strip()
    if len(text) > NOTE_MAX:
        raise ValueError(NOTE_LENGTH)
    return text or None


# --- FR-13 mesajlar ----------------------------------------------------------------------------
class MessageCreate(ApiModel):
    """FR-13 mesaj; ``replyToCardId`` verilirse günlük özet kartına yanıttır (FR-15, AC-09.3)."""

    body: Annotated[str, AfterValidator(check_message)]
    reply_to_card_id: int | None = None


class MessageOut(Out):
    id: int
    sender: PartyOut
    body: str
    reply_to_card_id: int | None
    created_at: IstanbulDateTime


class CardOut(Out):
    """FR-15 "Günlük özet" kartı: gönderim anındaki değerler (V-40)."""

    id: int
    sender: PartyOut
    summary_date: date
    kcal_in: Decimal
    kcal_burned: int
    water_ml: int
    note: str | None
    created_at: IstanbulDateTime


class MessagesOut(Out):
    """V-35: ``messages`` ``after``'dan yeni olanlar; ``cards`` odanın tüm kartları (günde en
    fazla bir kart, V-40)."""

    messages: list[MessageOut]
    cards: list[CardOut]


class DailySummaryCreate(ApiModel):
    note: Annotated[str | None, AfterValidator(check_note)] = None


# --- FR-14 program ve FR-16 işaret -------------------------------------------------------------
class ProgramDayIn(ApiModel):
    date: date
    items: Annotated[
        list[Annotated[str, AfterValidator(check_item_text)]], AfterValidator(check_item_count)
    ]


class ProgramUpdate(ApiModel):
    """FR-14 (UC-05 1, 1a): tarih aralığı ve her günün maddeleri; tür gönderilmez (V-39)."""

    start_date: date
    end_date: date
    days: list[ProgramDayIn]


class ProgramItemOut(Out):
    id: int
    description: str
    status: ProgramItemStatus
    status_updated_at: IstanbulDateTime | None


class ProgramDayOut(Out):
    """Bir günün maddeleri ve uyum yüzdesi (FR-16, V-12); ``markable``: BR-08 penceresinde mi."""

    date: date
    items: list[ProgramItemOut]
    adherence_percent: int | None
    markable: bool


class ProgramOut(Out):
    program_type: ProgramType
    start_date: date
    end_date: date
    updated_at: IstanbulDateTime | None
    days: list[ProgramDayOut]


class RoomProgramOut(Out):
    program: ProgramOut | None


class ItemStatusUpdate(ApiModel):
    status: ProgramItemStatus


class ItemStatusOut(Out):
    item: ProgramItemOut
    date: date
    adherence_percent: int | None


# --- FR-15 danışan kayıtları (BR-13) -----------------------------------------------------------
class ClientLogsOut(Out):
    """AC-09.2: seçilen günün öğün, su, egzersiz ve enerji dengesi (salt okunur) ve uyum yüzdesi.
    ``inWindow`` yanlışsa tarih BR-13 penceresi dışındadır ve kayıt dönmez (UC-05 6b)."""

    date: date
    in_window: bool
    window_start: date
    meals: DaySummaryOut | None
    water: WaterDayOut | None
    workouts: WorkoutDayOut | None
    energy: DayBalanceOut | None
    adherence_percent: int | None
