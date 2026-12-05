"""Öğün kayıtları – FR-05, BR-08, BR-12, NFR-05, NFR-06, V-08, V-14 (SRS 5.2 /meal-items).

* ``GET /meal-items?date=``: günün öğünleri ve öğün bazlı / toplam kalori-makro (FR-05).
* ``POST /meal-items``: besin öğüne eklenir (FR-03 hesabı; fotoğraf adayı onayı da bu yoldan,
  BR-11). Tarih bugün..bugün−7 (BR-08).
* ``GET/PUT/DELETE /meal-items/{id}``: yalnızca kaydın sahibi (başkası 403, yok 404; NFR-05);
  miktar düzenlenir veya kayıt silinir, 7 günden eski kayıt değişmez (BR-08).

Yalnızca Kullanıcı rolü (FR-03..FR-05 aktörü "Kullanıcı"); diğer roller 403.
"""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.api.deps import require_role
from fitdenge.api.nutrition_schemas import (
    DaySummaryOut,
    MealItemCreate,
    MealItemOut,
    MealItemUpdate,
    day_summary_out,
    meal_item_out,
)
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.db import get_db
from fitdenge.models import Food, MealItem, User, UserRole
from fitdenge.services.meals import (
    add_meal_item,
    day_summary,
    delete_meal_item,
    owned_meal_item,
    update_quantity,
)

router = APIRouter(prefix="/meal-items", tags=["öğün"])
meal_user = require_role(UserRole.USER)


def _food_name(db: Session, item: MealItem) -> str:
    return db.get_one(Food, item.food_id).name


@router.get("")
def get_day(
    day: date | None = Query(default=None, alias="date"),
    user: User = Depends(meal_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> DaySummaryOut:
    """FR-05: seçilen gün (varsayılan bugün) için öğün listeleri ve toplamlar."""
    summary = day_summary(db, user, day or today(clock))
    food_ids = {item.food_id for group in summary.meals for item in group.items}
    rows = db.execute(select(Food.id, Food.name).where(Food.id.in_(food_ids)))
    names = {row.id: row.name for row in rows}
    return day_summary_out(summary, names)


@router.post("", status_code=status.HTTP_201_CREATED)
def create(
    data: MealItemCreate,
    user: User = Depends(meal_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> MealItemOut:
    """FR-05: kayıt oluşur ve hesaplanan değerlerle döner."""
    current_day = today(clock)
    item = add_meal_item(
        db,
        user,
        food_id=data.food_id,
        quantity_g=data.quantity_g,
        meal_type=data.meal_type,
        entry_date=data.entry_date or current_day,
        today=current_day,
        now=clock.now(),
    )
    db.commit()
    return meal_item_out(item, _food_name(db, item))


@router.get("/{item_id}")
def read(
    item_id: int, user: User = Depends(meal_user), db: Session = Depends(get_db)
) -> MealItemOut:
    """Kaydın kendisi (yalnızca sahibi, NFR-05)."""
    item = owned_meal_item(db, user, item_id)
    return meal_item_out(item, _food_name(db, item))


@router.put("/{item_id}")
def update(
    item_id: int,
    data: MealItemUpdate,
    user: User = Depends(meal_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> MealItemOut:
    """FR-05, UC-01 6a: miktar düzenlenir, toplamlar yeniden hesaplanır."""
    item = update_quantity(db, owned_meal_item(db, user, item_id), data.quantity_g, today(clock))
    db.commit()
    return meal_item_out(item, _food_name(db, item))


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    item_id: int,
    user: User = Depends(meal_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> Response:
    """FR-05, UC-01 6a: kayıt silinir."""
    delete_meal_item(db, owned_meal_item(db, user, item_id), today(clock))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
