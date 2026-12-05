"""Enerji dengesi – FR-08, BR-12, V-23 (UC-02 adım 6, 6a; US-05, AC-05.2).

* Seçilen gün: alınan = günün öğün toplamı (FR-05; M2 ``day_summary``), yakılan = günün
  egzersizlerinde kaydedilen kalorilerin toplamı (FR-07), net = alınan − yakılan (BR-12).
  AC-05.2: alınan 1800, yakılan 280 → net 1520.
* "Son 7 gün": seçilen günden bağımsız olarak her zaman bugün−6 … bugün (V-23); her gün için
  alınan, yakılan ve net; en yeni gün önce.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from fitdenge.models import User
from fitdenge.services.calculation import net_kcal
from fitdenge.services.meals import day_summary
from fitdenge.services.workouts import workouts_on

LAST_DAYS = 7  # FR-08: "son 7 gün"


@dataclass(frozen=True)
class DayBalance:
    """Bir günün enerji dengesi (kcal)."""

    day: date
    intake_kcal: Decimal
    burned_kcal: int
    net_kcal: Decimal


def day_balance(session: Session, user: User, day: date) -> DayBalance:
    """FR-08: alınan (FR-05 toplamı), yakılan (FR-07 toplamı) ve net (BR-12)."""
    intake = day_summary(session, user, day).totals.kcal
    burned = sum(workout.burned_kcal for workout in workouts_on(session, user, day))
    return DayBalance(day, intake, burned, net_kcal(intake, burned))


def last_days(session: Session, user: User, today: date) -> list[DayBalance]:
    """FR-08, V-23: bugün−6 … bugün; en yeni gün önce."""
    return [day_balance(session, user, today - timedelta(days=i)) for i in range(LAST_DAYS)]
