"""Enerji dengesi – FR-08, BR-12, NFR-05, V-23 (SRS 5.2 ``GET /energy-balance?date=``).

Seçilen gün (varsayılan bugün) için alınan, yakılan ve net kalori; ayrıca son 7 günün listesi
(V-23: seçilen günden bağımsız olarak bugün−6 … bugün). Yalnızca oturumdaki kullanıcının kendi
kayıtları (Kullanıcı rolü; diğer roller 403).
"""

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from fitdenge.api.deps import require_role
from fitdenge.api.tracking_schemas import EnergyBalanceOut, energy_balance_out
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.db import get_db
from fitdenge.models import User, UserRole
from fitdenge.services.energy import day_balance, last_days

router = APIRouter(tags=["enerji dengesi"])


@router.get("/energy-balance")
def get_balance(
    day: date | None = Query(default=None, alias="date"),
    user: User = Depends(require_role(UserRole.USER)),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> EnergyBalanceOut:
    """FR-08: AC-05.2 alınan 1800, yakılan 280 → net 1520."""
    current_day = today(clock)
    selected = day_balance(db, user, day or current_day)
    return energy_balance_out(selected, last_days(db, user, current_day))
