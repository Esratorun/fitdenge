"""Hesaplama kuralları – BR-12 (besin kısmı; FR-03, FR-05, AC-02.1).

Besin kalorisi ve her makro = 100 g değeri × miktar (g) / 100; sonuç bir ondalığa yarım
yukarı (ROUND_HALF_UP) yuvarlanır. Tüm ara hesaplar ``Decimal`` ile yapılır; kayan nokta
(float) kullanılmaz (BR-12, R-09; TC-U-16 bu modülü statik olarak denetler).

Örnek (AC-02.1, TC-U-09): Pirinç pilavı 100 g → 130 kcal, P 2.7, K 28.0, Y 0.3;
200 g → 260.0 kcal, P 5.4, K 56.0, Y 0.6.

Yakılan kalori ve net kalori (BR-12'nin egzersiz kısmı, FR-07, FR-08) M3'te bu modüle eklenir.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal

from fitdenge.core.decimal_type import round_one_decimal, to_decimal

HUNDRED_GRAMS = Decimal(100)
ZERO = Decimal("0.0")


@dataclass(frozen=True)
class Nutrition:
    """Kalori (kcal) ve makrolar (g); her biri bir ondalık basamaklı Decimal."""

    kcal: Decimal
    protein_g: Decimal
    carb_g: Decimal
    fat_g: Decimal

    def __add__(self, other: "Nutrition") -> "Nutrition":
        return Nutrition(
            kcal=self.kcal + other.kcal,
            protein_g=self.protein_g + other.protein_g,
            carb_g=self.carb_g + other.carb_g,
            fat_g=self.fat_g + other.fat_g,
        )


EMPTY = Nutrition(kcal=ZERO, protein_g=ZERO, carb_g=ZERO, fat_g=ZERO)


def portion_value(value_per_100g: Decimal | int | str, quantity_g: int) -> Decimal:
    """BR-12: 100 g değeri × miktar / 100, bir ondalığa half-up (TC-U-105: 8.1 × 50 → 4.1)."""
    return round_one_decimal(to_decimal(value_per_100g) * to_decimal(quantity_g) / HUNDRED_GRAMS)


def nutrition_for(
    *,
    kcal_per_100g: Decimal,
    protein_per_100g: Decimal,
    carb_per_100g: Decimal,
    fat_per_100g: Decimal,
    quantity_g: int,
) -> Nutrition:
    """Bir besinin verilen miktardaki kalori ve makroları (BR-12, FR-03)."""
    return Nutrition(
        kcal=portion_value(kcal_per_100g, quantity_g),
        protein_g=portion_value(protein_per_100g, quantity_g),
        carb_g=portion_value(carb_per_100g, quantity_g),
        fat_g=portion_value(fat_per_100g, quantity_g),
    )


def total(items: Iterable[Nutrition]) -> Nutrition:
    """Günlük / öğün toplamı (FR-05): saklanan (yuvarlanmış) değerlerin toplamı."""
    result = EMPTY
    for item in items:
        result = result + item
    return result
