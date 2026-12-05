"""Su takibi – FR-06, BR-08, NFR-05, V-08, V-12, V-22 (UC-02 adım 1-2, 2a; US-04).

* Günlük hedef 500–5000 ml (AC-04.3: "Su hedefi 500-5000 ml arasında olmalı"); bardak boyutu
  100–1000 ml, belirtilmezse 250 ml (TC-U-29..TC-U-35).
* Tek dokunuşla bir bardak (o anki bardak boyutu kadar) kaydedilir; kayıt miktarı kayıtla
  saklanır, bardak boyutu sonradan değişse de geçmiş kayıt değişmez.
* Son kayıt geri alınır (AC-04.2): ekran günün en son kaydını ``DELETE /water-logs/{id}`` ile
  siler. Kayıt yalnızca sahibine aittir (başkasının kaydı 403, olmayan 404; NFR-05).
* İlerleme = içilen / hedef × 100, tam sayıya half-up, en fazla %100 (V-12; AC-04.1).
  Hedef henüz belirlenmemişse dokunuş yine kaydedilir, yüzde hesaplanmaz (V-22).
* BR-08 (V-08): kayıt tarihi bugün..bugün−7; daha eski kayıt geri alınamaz.
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Annotated, Any

from pydantic import AfterValidator, BeforeValidator
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.errors import ForbiddenError, NotFoundError
from fitdenge.models import User, WaterLog, WaterSetting
from fitdenge.models.tracking import DEFAULT_GLASS_SIZE_ML
from fitdenge.services.calculation import water_progress
from fitdenge.services.tracking_date import check_entry_date, ensure_editable

# AC-04.3 birebir; bardak mesajı AC üslubunda (V-07).
GOAL_RANGE_MESSAGE = "Su hedefi 500-5000 ml arasında olmalı"
GLASS_RANGE_MESSAGE = "Bardak boyutu 100-1000 ml arasında olmalı"
WATER_LOG_NOT_FOUND_MESSAGE = "Su kaydı bulunamadı"

GOAL_MIN_ML, GOAL_MAX_ML = 500, 5000
GLASS_MIN_ML, GLASS_MAX_ML = 100, 1000


def _whole_ml(message: str) -> Any:
    def reject_bool(value: Any) -> Any:
        # JSON true/false tam sayıya çevrilmez (ml tam sayıdır).
        if isinstance(value, bool):
            raise ValueError(message)
        return value

    return BeforeValidator(reject_bool)


def check_goal(value: int) -> int:
    """FR-06, AC-04.3: hedef 500–5000 ml (TC-U-29..TC-U-31)."""
    if not GOAL_MIN_ML <= value <= GOAL_MAX_ML:
        raise ValueError(GOAL_RANGE_MESSAGE)
    return value


def check_glass(value: int) -> int:
    """FR-06: bardak 100–1000 ml (TC-U-32..TC-U-34)."""
    if not GLASS_MIN_ML <= value <= GLASS_MAX_ML:
        raise ValueError(GLASS_RANGE_MESSAGE)
    return value


GoalMl = Annotated[int, _whole_ml(GOAL_RANGE_MESSAGE), AfterValidator(check_goal)]
GlassMl = Annotated[int, _whole_ml(GLASS_RANGE_MESSAGE), AfterValidator(check_glass)]


@dataclass(frozen=True)
class WaterDay:
    """Seçilen günün su durumu (FR-06)."""

    day: date
    goal_ml: int | None
    glass_size_ml: int
    consumed_ml: int
    progress_percent: int | None
    logs: list[WaterLog]


def water_setting(session: Session, user: User) -> WaterSetting:
    """Kullanıcının ayarı; yoksa kaydedilmemiş varsayılan (hedef yok, bardak 250 ml)."""
    setting = session.get(WaterSetting, user.id)
    if setting is None:
        return WaterSetting(
            user_id=user.id, daily_goal_ml=None, glass_size_ml=DEFAULT_GLASS_SIZE_ML
        )
    return setting


def save_water_setting(session: Session, user: User, *, goal_ml: int, glass_size_ml: int) -> None:
    """FR-06: hedef ve bardak boyutu kaydedilir (değerler şemada doğrulanmıştır)."""
    setting = session.get(WaterSetting, user.id)
    if setting is None:
        setting = WaterSetting(user_id=user.id)
        session.add(setting)
    setting.daily_goal_ml = goal_ml
    setting.glass_size_ml = glass_size_ml
    session.flush()


def add_glass(
    session: Session, user: User, *, entry_date: date, today: date, now: datetime
) -> WaterLog:
    """FR-06, AC-04.1: tek dokunuş = bir bardak (BR-08 tarih). Commit çağırana aittir."""
    check_entry_date(entry_date, today)
    log = WaterLog(
        user_id=user.id,
        entry_date=entry_date,
        amount_ml=water_setting(session, user).glass_size_ml,
        created_at=now,
    )
    session.add(log)
    session.flush()
    return log


def owned_water_log(session: Session, user: User, log_id: int) -> WaterLog:
    """Kayıt yoksa 404; başkasına aitse 403 (NFR-05)."""
    log = session.get(WaterLog, log_id)
    if log is None:
        raise NotFoundError(WATER_LOG_NOT_FOUND_MESSAGE)
    if log.user_id != user.id:
        raise ForbiddenError()
    return log


def delete_water_log(session: Session, log: WaterLog, today: date) -> None:
    """AC-04.2: geri alma = kaydın silinmesi (BR-08: 7 günden eski kayıt silinemez)."""
    ensure_editable(log.entry_date, today)
    session.delete(log)
    session.flush()


def water_day(session: Session, user: User, day: date) -> WaterDay:
    """FR-06: günün kayıtları (eskiden yeniye), içilen toplam ve ilerleme yüzdesi."""
    logs = list(
        session.scalars(
            select(WaterLog)
            .where(WaterLog.user_id == user.id, WaterLog.entry_date == day)
            .order_by(WaterLog.created_at, WaterLog.id)
        )
    )
    setting = water_setting(session, user)
    consumed = sum(log.amount_ml for log in logs)
    goal = setting.daily_goal_ml
    progress = None if goal is None else water_progress(consumed, goal)  # V-22
    return WaterDay(day, goal, setting.glass_size_ml, consumed, progress, logs)
