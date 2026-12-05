"""FR-03 miktar sınırları (BVA) – TC-U-23..28; AC-02.3, V-14, BR-12 (Test_Design §2.3).

Miktar tam sayı gram, 1–2000; dışı "Miktar 1-2000 g arasında olmalı" ile reddedilir (AC-02.3).
"""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from fitdenge.api.nutrition_schemas import MealItemCreate
from fitdenge.core.errors import field_errors_from_validation
from fitdenge.services.calculation import nutrition_for
from fitdenge.services.foods import QUANTITY_RANGE_MESSAGE, check_quantity, fold

pytestmark = pytest.mark.unit

AC_02_3 = "Miktar 1-2000 g arasında olmalı"
PILAV = {
    "kcal_per_100g": Decimal("130"),
    "protein_per_100g": Decimal("2.7"),
    "carb_per_100g": Decimal("28.0"),
    "fat_per_100g": Decimal("0.3"),
}


def _body(quantity: object) -> dict:
    return {"foodId": 1, "quantityG": quantity, "mealType": "LUNCH"}


def _rejected(quantity: object) -> dict[str, str]:
    with pytest.raises(ValidationError) as raised:
        MealItemCreate.model_validate(_body(quantity))
    return field_errors_from_validation(list(raised.value.errors()))


def test_tc_u_23_miktar_0_g() -> None:
    assert QUANTITY_RANGE_MESSAGE == AC_02_3
    with pytest.raises(ValueError, match=AC_02_3):
        check_quantity(0)
    assert _rejected(0) == {"quantityG": AC_02_3}


def test_tc_u_24_miktar_1_g() -> None:
    """Kabul; hesap yapılır (BR-12): 130 × 1 / 100 = 1.3 kcal."""
    assert check_quantity(1) == 1
    assert MealItemCreate.model_validate(_body(1)).quantity_g == 1
    assert nutrition_for(**PILAV, quantity_g=1).kcal == Decimal("1.3")


def test_tc_u_25_miktar_2_g() -> None:
    assert check_quantity(2) == 2
    assert MealItemCreate.model_validate(_body(2)).quantity_g == 2


def test_tc_u_26_miktar_1999_g() -> None:
    assert check_quantity(1999) == 1999
    assert MealItemCreate.model_validate(_body(1999)).quantity_g == 1999


def test_tc_u_27_miktar_2000_g() -> None:
    assert check_quantity(2000) == 2000
    assert MealItemCreate.model_validate(_body(2000)).quantity_g == 2000


def test_tc_u_28_miktar_2001_g() -> None:
    """AC-02.3: "Miktar 1-2000 g arasında olmalı" birebir."""
    with pytest.raises(ValueError, match=AC_02_3):
        check_quantity(2001)
    assert _rejected(2001) == {"quantityG": AC_02_3}


@pytest.mark.parametrize("quantity", [200.5, "abc", True, None])
def test_v14_miktar_tam_sayi_olmali(quantity: object) -> None:
    """V-14: ondalık, metin, mantıksal değer ve boş miktar reddedilir."""
    assert "quantityG" in _rejected(quantity)


def test_fr03_arama_anahtari_harf_ve_turkce_karakter_duyarsiz() -> None:
    assert fold("Pirinç PİLAVI") == fold("pirinc pilavi") == "pirinc pilavi"
    assert fold("CACIK") == fold("Cacık") == "cacik"
    assert fold("  mercimek   çorbası ") == "mercimek corbasi"
