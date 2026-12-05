"""Öğün kayıtları – FR-05, BR-08, BR-12, NFR-05, V-08, V-14 (UC-01 adım 5-6, 5a, 5b, 6a).

* Öğünler: kahvaltı / öğle / akşam / ara öğün. Kayıt eklenir, miktarı düzenlenir, silinir;
  kalori ve makrolar kayıt anında BR-12 ile hesaplanıp saklanır.
* Günlük toplamlar öğün bazında ve toplam olarak saklanan değerlerden hesaplanır (FR-05).
* BR-08 (V-08): tarih bugün..bugün−7; daha eski kayıt düzenlenemez ve silinemez.
* Kayıt yalnızca sahibine aittir: başkasının kaydı 403, olmayan kayıt 404 (NFR-05, SRS 6.1 K1).
* Fotoğraftan tanıma (FR-04) onaylanınca kayıt bu modülün ``add_meal_item`` yoluyla oluşur.
"""

from dataclasses import dataclass
from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.errors import ForbiddenError, NotFoundError, ValidationAppError
from fitdenge.models import Food, MealItem, MealType, User
from fitdenge.services.calculation import Nutrition, total
from fitdenge.services.foods import FOOD_NOT_FOUND_MESSAGE, food_nutrition
from fitdenge.services.tracking_date import LOCKED_MESSAGE, check_tracking_date, is_editable

MEAL_LABELS = {
    MealType.BREAKFAST: "Kahvaltı",
    MealType.LUNCH: "Öğle",
    MealType.DINNER: "Akşam",
    MealType.SNACK: "Ara öğün",
}
MEAL_NOT_FOUND_MESSAGE = "Öğün kaydı bulunamadı"


@dataclass(frozen=True)
class MealGroup:
    """Bir öğünün kayıtları ve toplamı."""

    meal_type: MealType
    items: list[MealItem]
    totals: Nutrition


@dataclass(frozen=True)
class DaySummary:
    """FR-05: günün öğün bazlı ve toplam kalori / makroları."""

    day: date
    meals: list[MealGroup]
    totals: Nutrition


def item_nutrition(item: MealItem) -> Nutrition:
    return Nutrition(kcal=item.kcal, protein_g=item.protein_g, carb_g=item.carb_g, fat_g=item.fat_g)


def _apply(item: MealItem, food: Food, quantity_g: int) -> None:
    values = food_nutrition(food, quantity_g)
    item.quantity_g = quantity_g
    item.kcal = values.kcal
    item.protein_g = values.protein_g
    item.carb_g = values.carb_g
    item.fat_g = values.fat_g


def _check_date(entry_date: date, today: date) -> None:
    try:
        check_tracking_date(entry_date, today)
    except ValueError as exc:
        raise ValidationAppError(str(exc), field_errors={"entryDate": str(exc)}) from None


def add_meal_item(
    session: Session,
    user: User,
    *,
    food_id: int,
    quantity_g: int,
    meal_type: MealType,
    entry_date: date,
    today: date,
    now: datetime,
) -> MealItem:
    """FR-05: besin öğüne eklenir (BR-08 tarih, BR-12 hesap). Commit çağırana aittir."""
    _check_date(entry_date, today)
    food = session.get(Food, food_id)
    if food is None:
        raise ValidationAppError(
            FOOD_NOT_FOUND_MESSAGE, field_errors={"foodId": FOOD_NOT_FOUND_MESSAGE}
        )
    item = MealItem(
        user_id=user.id, food_id=food.id, meal_type=meal_type, entry_date=entry_date, created_at=now
    )
    _apply(item, food, quantity_g)
    session.add(item)
    session.flush()
    return item


def owned_meal_item(session: Session, user: User, item_id: int) -> MealItem:
    """Kayıt yoksa 404; başkasına aitse 403 (NFR-05)."""
    item = session.get(MealItem, item_id)
    if item is None:
        raise NotFoundError(MEAL_NOT_FOUND_MESSAGE)
    if item.user_id != user.id:
        raise ForbiddenError()
    return item


def _ensure_editable(item: MealItem, today: date) -> None:
    if not is_editable(item.entry_date, today):
        raise ValidationAppError(LOCKED_MESSAGE, field_errors={"entryDate": LOCKED_MESSAGE})


def update_quantity(session: Session, item: MealItem, quantity_g: int, today: date) -> MealItem:
    """FR-05, UC-01 6a: miktar düzenlenir, kalori ve makrolar yeniden hesaplanır (BR-08)."""
    _ensure_editable(item, today)
    _apply(item, session.get_one(Food, item.food_id), quantity_g)
    session.flush()
    return item


def delete_meal_item(session: Session, item: MealItem, today: date) -> None:
    """FR-05, UC-01 6a: kayıt silinir (BR-08)."""
    _ensure_editable(item, today)
    session.delete(item)
    session.flush()


def day_summary(session: Session, user: User, day: date) -> DaySummary:
    """FR-05: seçilen günün öğünleri (kahvaltı, öğle, akşam, ara öğün sırasıyla) ve toplamlar."""
    items = list(
        session.scalars(
            select(MealItem)
            .where(MealItem.user_id == user.id, MealItem.entry_date == day)
            .order_by(MealItem.created_at, MealItem.id)
        )
    )
    meals = []
    for meal_type in MealType:
        group = [item for item in items if item.meal_type == meal_type]
        meals.append(MealGroup(meal_type, group, total(item_nutrition(i) for i in group)))
    return DaySummary(day, meals, total(group.totals for group in meals))
