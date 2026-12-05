"""Su takibi – FR-06, BR-08, NFR-05, NFR-06, V-08, V-12, V-22 (SRS 5.2 /water-goal, /water-logs).

* ``GET/PUT /water-goal``: günlük hedef (500–5000 ml) ve bardak boyutu (100–1000 ml, varsayılan
  250 ml). AC-04.3: 499 → 400 "Su hedefi 500-5000 ml arasında olmalı", kaydedilmez.
* ``GET /water-logs?date=``: günün kayıtları, içilen toplam ve ilerleme yüzdesi (V-12, V-22).
* ``POST /water-logs``: tek dokunuş, bir bardak (AC-04.1). Tarih bugün..bugün−7 (BR-08).
* ``GET/DELETE /water-logs/{id}``: yalnızca sahibi (başkası 403, yok 404; NFR-05). Geri Al
  (AC-04.2) ekranda günün son kaydını siler.

Yalnızca Kullanıcı rolü (FR-06 aktörü "Kullanıcı"); diğer roller 403.
"""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from fitdenge.api.deps import require_role
from fitdenge.api.tracking_schemas import (
    WaterDayOut,
    WaterGoalOut,
    WaterGoalUpdate,
    WaterLogCreate,
    WaterLogOut,
    water_day_out,
    water_log_out,
)
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.db import get_db
from fitdenge.models import User, UserRole
from fitdenge.services.water import (
    add_glass,
    delete_water_log,
    owned_water_log,
    save_water_setting,
    water_day,
    water_setting,
)

router = APIRouter(tags=["su"])
water_user = require_role(UserRole.USER)


def _goal_out(db: Session, user: User) -> WaterGoalOut:
    setting = water_setting(db, user)
    return WaterGoalOut(daily_goal_ml=setting.daily_goal_ml, glass_size_ml=setting.glass_size_ml)


@router.get("/water-goal")
def get_goal(user: User = Depends(water_user), db: Session = Depends(get_db)) -> WaterGoalOut:
    """FR-06: hedef (belirlenmediyse boş, V-22) ve bardak boyutu."""
    return _goal_out(db, user)


@router.put("/water-goal")
def put_goal(
    data: WaterGoalUpdate, user: User = Depends(water_user), db: Session = Depends(get_db)
) -> WaterGoalOut:
    """FR-06: hedef ve bardak boyutu kaydedilir (geçersiz değer 400, kaydedilmez)."""
    save_water_setting(db, user, goal_ml=data.daily_goal_ml, glass_size_ml=data.glass_size_ml)
    db.commit()
    return _goal_out(db, user)


@router.get("/water-logs")
def get_day(
    day: date | None = Query(default=None, alias="date"),
    user: User = Depends(water_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> WaterDayOut:
    """FR-06: seçilen gün (varsayılan bugün) için içilen su ve ilerleme."""
    return water_day_out(water_day(db, user, day or today(clock)))


@router.post("/water-logs", status_code=status.HTTP_201_CREATED)
def create(
    data: WaterLogCreate | None = None,
    user: User = Depends(water_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> WaterLogOut:
    """FR-06, AC-04.1: bir bardak su kaydedilir."""
    current_day = today(clock)
    entry_date = data.entry_date if data is not None and data.entry_date else current_day
    log = add_glass(db, user, entry_date=entry_date, today=current_day, now=clock.now())
    db.commit()
    return water_log_out(log)


@router.get("/water-logs/{log_id}")
def read(
    log_id: int, user: User = Depends(water_user), db: Session = Depends(get_db)
) -> WaterLogOut:
    """Kaydın kendisi (yalnızca sahibi, NFR-05)."""
    return water_log_out(owned_water_log(db, user, log_id))


@router.delete("/water-logs/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    log_id: int,
    user: User = Depends(water_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> Response:
    """AC-04.2: kayıt silinir (Geri Al)."""
    delete_water_log(db, owned_water_log(db, user, log_id), today(clock))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
