"""Egzersiz günlüğü – FR-07, BR-08, BR-12, NFR-05, V-08, V-14, V-24 (UC-02 adım 3-5, 3a;
US-05, RR-07).

* Alanlar: tarih, tür (Yürüyüş, Koşu, Bisiklet, Fitness, Yüzme, Diğer), süre 1–600 dk
  (AC-05.3: "Süre 1-600 dakika arasında olmalı").
* Önerilen (tahmini) kalori = MET × kilo × (süre / 60), tam sayıya half-up (BR-12; AC-05.1:
  70 kg, 30 dk koşu → 280). MET, seed ile yüklenen SRS Ek A tablosundan okunur.
* Kullanıcı yakılan kaloriyi 0–3000 tam sayı kcal arasında değiştirebilir (V-14); verilmezse
  önerilen değer kaydedilir.
* Kayıt anındaki kilo ve MET kayıtla saklanır; profildeki kilo sonradan değişse de geçmiş kayıt
  yeniden hesaplanmaz (FR-07, RR-07). Düzenlemede öneri kaydın saklanan kilosuyla hesaplanır; tür
  değişirse MET yeni türün Ek A değeri olur ve saklanır (V-24).
* BR-08 (V-08): tarih bugün..bugün−7; 7 günden eski kayıt düzenlenemez, silinemez.
* Kayıt yalnızca sahibine aittir: başkasının kaydı 403, olmayan kayıt 404 (NFR-05).
"""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Any

from pydantic import AfterValidator, BeforeValidator
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.errors import ForbiddenError, NotFoundError
from fitdenge.models import MetValue, User, Workout, WorkoutType
from fitdenge.services.calculation import burned_kcal
from fitdenge.services.tracking_date import check_entry_date, ensure_editable

# AC-05.3 birebir; kalori mesajı AC üslubunda (V-07).
DURATION_RANGE_MESSAGE = "Süre 1-600 dakika arasında olmalı"
KCAL_RANGE_MESSAGE = "Kalori 0-3000 kcal arasında olmalı"
WORKOUT_NOT_FOUND_MESSAGE = "Egzersiz kaydı bulunamadı"

DURATION_MIN, DURATION_MAX = 1, 600
KCAL_MIN, KCAL_MAX = 0, 3000

WORKOUT_LABELS = {
    WorkoutType.WALKING: "Yürüyüş",
    WorkoutType.RUNNING: "Koşu",
    WorkoutType.CYCLING: "Bisiklet",
    WorkoutType.FITNESS: "Fitness",
    WorkoutType.SWIMMING: "Yüzme",
    WorkoutType.OTHER: "Diğer",
}


def _reject_bool(message: str) -> Any:
    def check(value: Any) -> Any:
        # JSON true/false tam sayıya çevrilmez (V-14).
        if isinstance(value, bool):
            raise ValueError(message)
        return value

    return BeforeValidator(check)


def check_duration(value: int) -> int:
    """FR-07, AC-05.3: süre 1–600 dakika (TC-U-38..TC-U-40)."""
    if not DURATION_MIN <= value <= DURATION_MAX:
        raise ValueError(DURATION_RANGE_MESSAGE)
    return value


def check_burned(value: int) -> int:
    """FR-07, V-14: yakılan kalori tam sayı 0–3000 kcal (TC-U-41..TC-U-43)."""
    if not KCAL_MIN <= value <= KCAL_MAX:
        raise ValueError(KCAL_RANGE_MESSAGE)
    return value


DurationMin = Annotated[int, _reject_bool(DURATION_RANGE_MESSAGE), AfterValidator(check_duration)]
BurnedKcal = Annotated[int, _reject_bool(KCAL_RANGE_MESSAGE), AfterValidator(check_burned)]


@dataclass(frozen=True)
class Estimate:
    """Önerilen kalori ve hesabın girdileri (BR-12)."""

    met: Decimal
    weight_kg: Decimal
    kcal: int


def met_for(session: Session, workout_type: WorkoutType) -> Decimal:
    """SRS Ek A MET değeri (seed: ``met_values``)."""
    return session.get_one(MetValue, workout_type).met


def estimate(
    session: Session, workout_type: WorkoutType, duration_min: int, weight_kg: Decimal
) -> Estimate:
    """BR-12: MET × kilo × (süre / 60), tam sayıya half-up."""
    met = met_for(session, workout_type)
    return Estimate(met, weight_kg, burned_kcal(met, weight_kg, duration_min))


def estimate_weight(user: User, workout: Workout | None) -> Decimal:
    """Öneride kullanılan kilo: yeni kayıtta profil kilosu, mevcut kayıtta saklanan (V-24)."""
    if workout is not None:
        return workout.weight_kg_at_entry
    assert user.weight_kg is not None  # Kullanıcı rolünde kilo zorunlu (FR-01, UC-02 ön koşul).
    return user.weight_kg


def add_workout(
    session: Session,
    user: User,
    *,
    entry_date: date,
    workout_type: WorkoutType,
    duration_min: int,
    burned: int | None,
    today: date,
    now: datetime,
) -> Workout:
    """FR-07: kayıt eklenir; kilo ve MET kayıt anındaki değerleriyle saklanır. Commit çağırana."""
    check_entry_date(entry_date, today)
    suggested = estimate(session, workout_type, duration_min, estimate_weight(user, None))
    workout = Workout(
        user_id=user.id,
        entry_date=entry_date,
        workout_type=workout_type,
        duration_min=duration_min,
        weight_kg_at_entry=suggested.weight_kg,
        met_at_entry=suggested.met,
        estimated_kcal=suggested.kcal,
        burned_kcal=suggested.kcal if burned is None else burned,
        created_at=now,
    )
    session.add(workout)
    session.flush()
    return workout


def owned_workout(session: Session, user: User, workout_id: int) -> Workout:
    """Kayıt yoksa 404; başkasına aitse 403 (NFR-05)."""
    workout = session.get(Workout, workout_id)
    if workout is None:
        raise NotFoundError(WORKOUT_NOT_FOUND_MESSAGE)
    if workout.user_id != user.id:
        raise ForbiddenError()
    return workout


def update_workout(
    session: Session,
    workout: Workout,
    *,
    entry_date: date,
    workout_type: WorkoutType,
    duration_min: int,
    burned: int | None,
    today: date,
) -> Workout:
    """FR-07 düzenleme (BR-08: eski ve yeni tarih bugün..bugün−7). V-24: öneri saklanan kiloyla,
    MET yeni türün Ek A değeriyle hesaplanır ve saklanır; profil kilosu kullanılmaz."""
    ensure_editable(workout.entry_date, today)
    check_entry_date(entry_date, today)
    suggested = estimate(session, workout_type, duration_min, workout.weight_kg_at_entry)
    workout.entry_date = entry_date
    workout.workout_type = workout_type
    workout.duration_min = duration_min
    workout.met_at_entry = suggested.met
    workout.estimated_kcal = suggested.kcal
    workout.burned_kcal = suggested.kcal if burned is None else burned
    session.flush()
    return workout


def delete_workout(session: Session, workout: Workout, today: date) -> None:
    """FR-07: kayıt silinir (BR-08)."""
    ensure_editable(workout.entry_date, today)
    session.delete(workout)
    session.flush()


def workouts_on(session: Session, user: User, day: date) -> list[Workout]:
    """Seçilen günün egzersizleri (eklenme sırasıyla)."""
    return list(
        session.scalars(
            select(Workout)
            .where(Workout.user_id == user.id, Workout.entry_date == day)
            .order_by(Workout.created_at, Workout.id)
        )
    )
