"""Besin arama ve hesap önizlemesi – FR-03, BR-12, AC-02.1, AC-02.3, AC-02.4, UC-01 2a, NFR-05.

* ``GET /foods?q=``: en az 2 karakter (400, "En az 2 karakter girin"); eşleşme yoksa boş liste
  ve "Sonuç bulunamadı".
* ``GET /foods/{id}/nutrition?quantityG=``: kalori ve makrolar sunucuda BR-12 ile hesaplanıp
  kaydetmeden önce gösterilir (FR-03). Miktar 1–2000 g (AC-02.3, V-14).

Oturum gerekir (401, NFR-05); besin veritabanı herkese aynıdır.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from fitdenge.api.deps import current_user
from fitdenge.api.nutrition_schemas import FoodSearchOut, NutritionPreviewOut, food_out
from fitdenge.db import get_db
from fitdenge.models import User
from fitdenge.services.foods import (
    NO_RESULTS_MESSAGE,
    QuantityG,
    food_nutrition,
    get_food,
    search_foods,
)

router = APIRouter(prefix="/foods", tags=["besin"])


@router.get("")
def search(
    q: str | None = None,
    _user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> FoodSearchOut:
    """FR-03 metinle arama (AC-02.4, UC-01 2a)."""
    foods = search_foods(db, q)
    return FoodSearchOut(
        items=[food_out(food) for food in foods],
        message=None if foods else NO_RESULTS_MESSAGE,
    )


@router.get("/{food_id}/nutrition")
def nutrition_preview(
    food_id: int,
    quantity_g: Annotated[QuantityG, Query(alias="quantityG")],
    _user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> NutritionPreviewOut:
    """FR-03, BR-12: seçilen besinin girilen gramdaki değerleri (kayıt oluşmaz)."""
    food = get_food(db, food_id)
    values = food_nutrition(food, quantity_g)
    return NutritionPreviewOut(
        food_id=food.id,
        name=food.name,
        quantity_g=quantity_g,
        kcal=values.kcal,
        protein_g=values.protein_g,
        carb_g=values.carb_g,
        fat_g=values.fat_g,
    )
