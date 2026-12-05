"""M3 istek ve yanıt gövdeleri – FR-06, FR-07, FR-08, BR-12, NFR-06, V-14, V-22, V-23.

Alan adları camelCase'dir (``fieldErrors`` anahtarları ve form alanlarının ``name``
nitelikleriyle aynı, UI-04); fazladan alan 400 ile reddedilir (NFR-06). Alınan ve net kalori
JSON'da metin olarak döner ("1520.0"); Decimal kayan noktaya çevrilmez (BR-12). Yakılan kalori,
su miktarı ve yüzde tam sayıdır (V-12, V-14).
"""

from datetime import date
from decimal import Decimal

from fitdenge.api.nutrition_schemas import Out
from fitdenge.models import WaterLog, Workout, WorkoutType
from fitdenge.models.tracking import DEFAULT_GLASS_SIZE_ML
from fitdenge.services.energy import DayBalance
from fitdenge.services.registration import ApiModel
from fitdenge.services.water import GlassMl, GoalMl, WaterDay
from fitdenge.services.workouts import WORKOUT_LABELS, BurnedKcal, DurationMin, Estimate

# --- Su (FR-06) ------------------------------------------------------------------------------


class WaterGoalUpdate(ApiModel):
    """FR-06: hedef 500–5000 ml; bardak 100–1000 ml, belirtilmezse 250 ml (TC-U-35)."""

    daily_goal_ml: GoalMl
    glass_size_ml: GlassMl = DEFAULT_GLASS_SIZE_ML


class WaterGoalOut(Out):
    """Hedef henüz belirlenmemişse ``dailyGoalMl`` boştur (V-22)."""

    daily_goal_ml: int | None
    glass_size_ml: int


class WaterLogCreate(ApiModel):
    """Tek dokunuş: gövde boş olabilir; tarih verilmezse bugün (BR-08, V-08)."""

    entry_date: date | None = None


class WaterLogOut(Out):
    id: int
    entry_date: date
    amount_ml: int


class WaterDayOut(Out):
    """FR-06: günün içilen toplamı ve ilerlemesi; hedef yoksa yüzde boş (V-22)."""

    date: date
    daily_goal_ml: int | None
    glass_size_ml: int
    consumed_ml: int
    progress_percent: int | None
    logs: list[WaterLogOut]


def water_log_out(log: WaterLog) -> WaterLogOut:
    return WaterLogOut(id=log.id, entry_date=log.entry_date, amount_ml=log.amount_ml)


def water_day_out(day: WaterDay) -> WaterDayOut:
    return WaterDayOut(
        date=day.day,
        daily_goal_ml=day.goal_ml,
        glass_size_ml=day.glass_size_ml,
        consumed_ml=day.consumed_ml,
        progress_percent=day.progress_percent,
        logs=[water_log_out(log) for log in day.logs],
    )


# --- Egzersiz (FR-07) ------------------------------------------------------------------------


class WorkoutCreate(ApiModel):
    """FR-07: ``burnedKcal`` verilmezse önerilen değer kaydedilir (V-14: 0–3000 tam sayı)."""

    entry_date: date | None = None
    workout_type: WorkoutType
    duration_min: DurationMin
    burned_kcal: BurnedKcal | None = None


class WorkoutUpdate(WorkoutCreate):
    """FR-07 düzenleme: tarih verilmezse değişmez (V-24: öneri saklanan kiloyla)."""


class WorkoutOut(Out):
    id: int
    entry_date: date
    workout_type: WorkoutType
    label: str
    duration_min: int
    weight_kg_at_entry: Decimal
    met_at_entry: Decimal
    estimated_kcal: int
    burned_kcal: int


class WorkoutDayOut(Out):
    date: date
    items: list[WorkoutOut]
    burned_kcal: int


class EstimateOut(Out):
    """BR-12: önerilen kalori ve hesabın girdileri (UC-02 adım 4)."""

    workout_type: WorkoutType
    duration_min: int
    met: Decimal
    weight_kg: Decimal
    estimated_kcal: int


def workout_out(workout: Workout) -> WorkoutOut:
    return WorkoutOut(
        id=workout.id,
        entry_date=workout.entry_date,
        workout_type=workout.workout_type,
        label=WORKOUT_LABELS[workout.workout_type],
        duration_min=workout.duration_min,
        weight_kg_at_entry=workout.weight_kg_at_entry,
        met_at_entry=workout.met_at_entry,
        estimated_kcal=workout.estimated_kcal,
        burned_kcal=workout.burned_kcal,
    )


def workout_day_out(day: date, workouts: list[Workout]) -> WorkoutDayOut:
    return WorkoutDayOut(
        date=day,
        items=[workout_out(w) for w in workouts],
        burned_kcal=sum(w.burned_kcal for w in workouts),
    )


def estimate_out(workout_type: WorkoutType, duration_min: int, value: Estimate) -> EstimateOut:
    return EstimateOut(
        workout_type=workout_type,
        duration_min=duration_min,
        met=value.met,
        weight_kg=value.weight_kg,
        estimated_kcal=value.kcal,
    )


# --- Enerji dengesi (FR-08) ------------------------------------------------------------------


class DayBalanceOut(Out):
    date: date
    intake_kcal: Decimal
    burned_kcal: int
    net_kcal: Decimal


class EnergyBalanceOut(DayBalanceOut):
    """Seçilen günün dengesi ve son 7 günün listesi (V-23: bugün−6 … bugün, en yeni önce)."""

    last_days: list[DayBalanceOut]


def day_balance_out(value: DayBalance) -> DayBalanceOut:
    return DayBalanceOut(
        date=value.day,
        intake_kcal=value.intake_kcal,
        burned_kcal=value.burned_kcal,
        net_kcal=value.net_kcal,
    )


def energy_balance_out(selected: DayBalance, last: list[DayBalance]) -> EnergyBalanceOut:
    return EnergyBalanceOut(
        **day_balance_out(selected).model_dump(),
        last_days=[day_balance_out(item) for item in last],
    )
