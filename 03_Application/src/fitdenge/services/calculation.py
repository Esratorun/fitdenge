"""Hesaplama kuralları – BR-12 (FR-03, FR-05, FR-07, FR-08; AC-02.1, AC-05.1, AC-05.2), V-12.

Besin kalorisi ve her makro = 100 g değeri × miktar (g) / 100; sonuç bir ondalığa yarım
yukarı (ROUND_HALF_UP) yuvarlanır. Tüm ara hesaplar ``Decimal`` ile yapılır; kayan nokta
(float) kullanılmaz (BR-12, R-09; TC-U-16 bu modülü statik olarak denetler).

Örnek (AC-02.1, TC-U-09): Pirinç pilavı 100 g → 130 kcal, P 2.7, K 28.0, Y 0.3;
200 g → 260.0 kcal, P 5.4, K 56.0, Y 0.6.

M3 (BR-12'nin egzersiz kısmı): tahmini yakılan kalori = MET × kilo (kg) × süre (saat), saat =
dakika / 60; sonuç tam sayıya half-up (AC-05.1: 8.0 × 70 × 0.5 = 280; TC-U-11: 112.5 → 113).
Net kalori = alınan − yakılan (AC-05.2: 1800 − 280 = 1520; negatif olabilir, TC-U-15).
Su ilerlemesi (FR-06, V-12) = içilen / hedef × 100, tam sayıya half-up, en fazla %100.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal

from fitdenge.core.decimal_type import round_one_decimal, round_whole, to_decimal

HUNDRED_GRAMS = Decimal(100)
MINUTES_PER_HOUR = Decimal(60)
HUNDRED_PERCENT = 100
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


def burned_kcal(met: Decimal | str, weight_kg: Decimal | str, duration_min: int) -> int:
    """BR-12, FR-07: MET × kilo × (süre / 60), tam sayıya half-up (TC-U-10..TC-U-13)."""
    hours = to_decimal(duration_min) / MINUTES_PER_HOUR
    return round_whole(to_decimal(met) * to_decimal(weight_kg) * hours)


def net_kcal(intake_kcal: Decimal, burned: int) -> Decimal:
    """BR-12, FR-08: net = alınan − yakılan (TC-U-14, TC-U-15); alınan bir ondalıklı kalır."""
    return to_decimal(intake_kcal) - to_decimal(burned)


def water_progress(consumed_ml: int, goal_ml: int) -> int:
    """FR-06, V-12: içilen / hedef × 100, tam sayıya half-up; en fazla %100 (TC-U-36, TC-U-37)."""
    percent = round_whole(to_decimal(consumed_ml) * HUNDRED_PERCENT / to_decimal(goal_ml))
    return min(percent, HUNDRED_PERCENT)
