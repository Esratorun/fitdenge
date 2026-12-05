"""Besin arama ve miktar – FR-03, AC-02.1, AC-02.3, AC-02.4, UC-01 2a, V-14, BR-12.

* Arama en az 2 karakterle yapılır (AC-02.4: "En az 2 karakter girin"); eşleşme yoksa
  "Sonuç bulunamadı" (UC-01 2a).
* Karşılaştırma büyük/küçük harfe ve Türkçe karakterlere duyarsızdır ("pil" → "Pirinç
  pilavı", "cacik" → "Cacık"). Arama metni SQL'e hiç girmez; eşleşme Python'da yapılır
  (TC-I-55: ``' OR 1=1 --`` sıradan bir metindir).
* Miktar tam sayı gram, 1–2000 (V-14; AC-02.3: "Miktar 1-2000 g arasında olmalı").
* Kalori ve makrolar sunucuda BR-12 ile hesaplanır ve kaydetmeden önce gösterilir (FR-03).
"""

from typing import Annotated, Any

from pydantic import AfterValidator, BeforeValidator
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.errors import NotFoundError, ValidationAppError
from fitdenge.models import Food
from fitdenge.services.calculation import Nutrition, nutrition_for

# AC mesajları birebir (UI-04).
SEARCH_TOO_SHORT_MESSAGE = "En az 2 karakter girin"  # AC-02.4
NO_RESULTS_MESSAGE = "Sonuç bulunamadı"  # UC-01 2a
QUANTITY_RANGE_MESSAGE = "Miktar 1-2000 g arasında olmalı"  # AC-02.3
FOOD_NOT_FOUND_MESSAGE = "Besin bulunamadı"  # V-07

SEARCH_MIN_LENGTH = 2
SEARCH_MAX_LENGTH = 100
QUANTITY_MIN = 1
QUANTITY_MAX = 2000

# Türkçe karakterler ASCII karşılıklarına (arama yalnızca karşılaştırma için katlanır).
_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def fold(text: str) -> str:
    """Arama anahtarı: Türkçe büyük harfler doğru küçültülür (I → ı, İ → i), aksanlar atılır."""
    lowered = text.replace("I", "ı").replace("İ", "i").lower()
    return " ".join(lowered.translate(_FOLD).split())


def _reject_bool(value: Any) -> Any:
    # JSON true/false tam sayıya çevrilmez (V-14: miktar tam sayı gram).
    if isinstance(value, bool):
        raise ValueError(QUANTITY_RANGE_MESSAGE)
    return value


def check_quantity(value: int) -> int:
    """V-14, AC-02.3: miktar tam sayı gram, 1–2000 (TC-U-23..28)."""
    if not QUANTITY_MIN <= value <= QUANTITY_MAX:
        raise ValueError(QUANTITY_RANGE_MESSAGE)
    return value


QuantityG = Annotated[int, BeforeValidator(_reject_bool), AfterValidator(check_quantity)]


def normalize_query(query: str | None) -> str:
    """AC-02.4: kırpılmış arama metni en az 2 karakter olmalı; değilse arama yapılmaz (400)."""
    text = (query or "").strip()
    if len(text) < SEARCH_MIN_LENGTH:
        raise ValidationAppError(
            SEARCH_TOO_SHORT_MESSAGE, field_errors={"q": SEARCH_TOO_SHORT_MESSAGE}
        )
    if len(text) > SEARCH_MAX_LENGTH:
        message = f"Arama metni en fazla {SEARCH_MAX_LENGTH} karakter olabilir"
        raise ValidationAppError(message, field_errors={"q": message})
    return text


def search_foods(session: Session, query: str | None) -> list[Food]:
    """FR-03: adında arama metni geçen besinler; adı metinle başlayanlar önce, sonra alfabetik."""
    key = fold(normalize_query(query))
    matches = [food for food in session.scalars(select(Food)) if key in fold(food.name)]
    return sorted(matches, key=lambda food: (not fold(food.name).startswith(key), fold(food.name)))


def get_food(session: Session, food_id: int) -> Food:
    """Besin kaydı; yoksa 404 (SRS 6.1 K1)."""
    food = session.get(Food, food_id)
    if food is None:
        raise NotFoundError(FOOD_NOT_FOUND_MESSAGE)
    return food


def food_nutrition(food: Food, quantity_g: int) -> Nutrition:
    """BR-12: besinin verilen gramdaki kalori ve makroları."""
    return nutrition_for(
        kcal_per_100g=food.kcal_per_100g,
        protein_per_100g=food.protein_per_100g,
        carb_per_100g=food.carb_per_100g,
        fat_per_100g=food.fat_per_100g,
        quantity_g=check_quantity(quantity_g),
    )
