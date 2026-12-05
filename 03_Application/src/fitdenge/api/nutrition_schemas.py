"""M2 istek ve yanıt gövdeleri – FR-03, FR-04, FR-05, BR-11, BR-12, NFR-06, V-14.

Alan adları camelCase'dir (``fieldErrors`` anahtarları ve form alanlarının ``name``
nitelikleriyle aynı, UI-04). Kalori, makro ve güven skoru JSON'da metin olarak döner
("260.0", "0.82"): Decimal değer kayan noktaya çevrilmez (BR-12).
"""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, StrictInt
from pydantic.alias_generators import to_camel

from fitdenge.models import Food, MealItem, MealType
from fitdenge.services.calculation import Nutrition
from fitdenge.services.food_recognition import RecognizedCandidate
from fitdenge.services.foods import QuantityG
from fitdenge.services.meals import MEAL_LABELS, DaySummary
from fitdenge.services.registration import ApiModel


class Out(BaseModel):
    """Yanıt modeli: camelCase."""

    model_config = ConfigDict(
        alias_generator=to_camel, validate_by_name=True, serialize_by_alias=True
    )


class MealItemCreate(ApiModel):
    """FR-05 ekleme gövdesi (metinle veya onaylanan fotoğraf adayıyla aynı yol, BR-11)."""

    food_id: StrictInt
    quantity_g: QuantityG
    meal_type: MealType
    entry_date: date | None = None  # Verilmezse bugün (V-08).


class MealItemUpdate(ApiModel):
    """FR-05: yalnızca miktar düzenlenir (UC-01 6a)."""

    quantity_g: QuantityG


class FoodOut(Out):
    id: int
    name: str
    kcal_per_100g: Decimal = Field(alias="kcalPer100g")
    protein_per_100g: Decimal = Field(alias="proteinPer100g")
    carb_per_100g: Decimal = Field(alias="carbPer100g")
    fat_per_100g: Decimal = Field(alias="fatPer100g")


class FoodSearchOut(Out):
    """FR-03 arama sonucu; eşleşme yoksa ``message`` "Sonuç bulunamadı" (UC-01 2a)."""

    items: list[FoodOut]
    message: str | None = None


class NutritionOut(Out):
    kcal: Decimal
    protein_g: Decimal
    carb_g: Decimal
    fat_g: Decimal


class NutritionPreviewOut(NutritionOut):
    """FR-03: kaydetmeden önce gösterilen hesap (BR-12)."""

    food_id: int
    name: str
    quantity_g: int


class MealItemOut(NutritionOut):
    id: int
    food_id: int
    food_name: str
    meal_type: MealType
    entry_date: date
    quantity_g: int


class MealGroupOut(Out):
    meal_type: MealType
    label: str
    items: list[MealItemOut]
    totals: NutritionOut


class DaySummaryOut(Out):
    """FR-05: öğün bazlı ve toplam günlük kalori / makrolar."""

    date: date
    meals: list[MealGroupOut]
    totals: NutritionOut


class CandidateOut(Out):
    food_id: int
    name: str
    score: Decimal
    kcal_per_100g: Decimal = Field(alias="kcalPer100g")


class RecognitionOut(Out):
    """FR-04: en fazla 3 aday; aday yoksa "Besin tanınamadı" ve metinle arama önerisi."""

    candidates: list[CandidateOut]
    message: str | None = None
    text_search_suggested: bool = False


def food_out(food: Food) -> FoodOut:
    return FoodOut(
        id=food.id,
        name=food.name,
        kcal_per_100g=food.kcal_per_100g,
        protein_per_100g=food.protein_per_100g,
        carb_per_100g=food.carb_per_100g,
        fat_per_100g=food.fat_per_100g,
    )


def nutrition_out(values: Nutrition) -> NutritionOut:
    return NutritionOut(
        kcal=values.kcal, protein_g=values.protein_g, carb_g=values.carb_g, fat_g=values.fat_g
    )


def meal_item_out(item: MealItem, food_name: str) -> MealItemOut:
    return MealItemOut(
        id=item.id,
        food_id=item.food_id,
        food_name=food_name,
        meal_type=item.meal_type,
        entry_date=item.entry_date,
        quantity_g=item.quantity_g,
        kcal=item.kcal,
        protein_g=item.protein_g,
        carb_g=item.carb_g,
        fat_g=item.fat_g,
    )


def day_summary_out(summary: DaySummary, food_names: dict[int, str]) -> DaySummaryOut:
    return DaySummaryOut(
        date=summary.day,
        meals=[
            MealGroupOut(
                meal_type=group.meal_type,
                label=MEAL_LABELS[group.meal_type],
                items=[meal_item_out(item, food_names[item.food_id]) for item in group.items],
                totals=nutrition_out(group.totals),
            )
            for group in summary.meals
        ],
        totals=nutrition_out(summary.totals),
    )


def candidate_out(candidate: RecognizedCandidate) -> CandidateOut:
    return CandidateOut(
        food_id=candidate.food.id,
        name=candidate.food.name,
        score=candidate.score,
        kcal_per_100g=candidate.food.kcal_per_100g,
    )
