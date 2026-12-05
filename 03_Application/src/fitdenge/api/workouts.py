"""Egzersiz günlüğü – FR-07, BR-08, BR-12, NFR-05, NFR-06, V-08, V-14, V-24 (SRS 5.2 /workouts).

* ``GET /workouts?date=``: günün egzersizleri ve yakılan toplam.
* ``GET /workouts/estimate?workoutType=&durationMin=[&workoutId=]``: önerilen kalori (BR-12).
  ``workoutId`` verilirse kaydın saklanan kilosu kullanılır (V-24), yoksa profil kilosu.
* ``POST /workouts``: kayıt eklenir; ``burnedKcal`` verilmezse önerilen değer (UC-02 adım 5).
* ``GET/PUT/DELETE /workouts/{id}``: yalnızca sahibi (başkası 403, yok 404; NFR-05).

Yalnızca Kullanıcı rolü (FR-07 aktörü "Kullanıcı"); diğer roller 403.
"""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from fitdenge.api.deps import require_role
from fitdenge.api.tracking_schemas import (
    EstimateOut,
    WorkoutCreate,
    WorkoutDayOut,
    WorkoutOut,
    WorkoutUpdate,
    estimate_out,
    workout_day_out,
    workout_out,
)
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.db import get_db
from fitdenge.models import User, UserRole, WorkoutType
from fitdenge.services.workouts import (
    DurationMin,
    add_workout,
    delete_workout,
    estimate,
    estimate_weight,
    owned_workout,
    update_workout,
    workouts_on,
)

router = APIRouter(prefix="/workouts", tags=["egzersiz"])
workout_user = require_role(UserRole.USER)


@router.get("")
def get_day(
    day: date | None = Query(default=None, alias="date"),
    user: User = Depends(workout_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> WorkoutDayOut:
    """FR-07: seçilen günün (varsayılan bugün) egzersizleri."""
    selected = day or today(clock)
    return workout_day_out(selected, workouts_on(db, user, selected))


@router.get("/estimate")
def get_estimate(
    workout_type: Annotated[WorkoutType, Query(alias="workoutType")],
    duration_min: Annotated[DurationMin, Query(alias="durationMin")],
    workout_id: Annotated[int | None, Query(alias="workoutId")] = None,
    user: User = Depends(workout_user),
    db: Session = Depends(get_db),
) -> EstimateOut:
    """BR-12, UC-02 adım 4: kaydetmeden önce önerilen kalori."""
    workout = None if workout_id is None else owned_workout(db, user, workout_id)
    value = estimate(db, workout_type, duration_min, estimate_weight(user, workout))
    return estimate_out(workout_type, duration_min, value)


@router.post("", status_code=status.HTTP_201_CREATED)
def create(
    data: WorkoutCreate,
    user: User = Depends(workout_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> WorkoutOut:
    """FR-07: kayıt oluşur (kilo ve MET kayıt anındaki değerleriyle saklanır)."""
    current_day = today(clock)
    workout = add_workout(
        db,
        user,
        entry_date=data.entry_date or current_day,
        workout_type=data.workout_type,
        duration_min=data.duration_min,
        burned=data.burned_kcal,
        today=current_day,
        now=clock.now(),
    )
    db.commit()
    return workout_out(workout)


@router.get("/{workout_id}")
def read(
    workout_id: int, user: User = Depends(workout_user), db: Session = Depends(get_db)
) -> WorkoutOut:
    """Kaydın kendisi (yalnızca sahibi, NFR-05)."""
    return workout_out(owned_workout(db, user, workout_id))


@router.put("/{workout_id}")
def update(
    workout_id: int,
    data: WorkoutUpdate,
    user: User = Depends(workout_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> WorkoutOut:
    """FR-07 düzenleme (V-24)."""
    workout = owned_workout(db, user, workout_id)
    update_workout(
        db,
        workout,
        entry_date=data.entry_date or workout.entry_date,
        workout_type=data.workout_type,
        duration_min=data.duration_min,
        burned=data.burned_kcal,
        today=today(clock),
    )
    db.commit()
    return workout_out(workout)


@router.delete("/{workout_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    workout_id: int,
    user: User = Depends(workout_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> Response:
    """FR-07: kayıt silinir."""
    delete_workout(db, owned_workout(db, user, workout_id), today(clock))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
