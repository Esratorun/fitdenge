"""BR-12 hesaplama (besin kısmı) – TC-U-09, TC-U-16; FR-03, AC-02.1, NFR-10 (Test_Design §1.4).

TC-U-10..TC-U-15 (yakılan kalori, net kalori; FR-07, FR-08) M3'te bu dosyaya eklenecek.
"""

import ast
import inspect
from decimal import Decimal

import pytest

from fitdenge.services import calculation
from fitdenge.services.calculation import EMPTY, Nutrition, nutrition_for, portion_value, total

pytestmark = pytest.mark.unit

PIRINC_PILAVI = {
    "kcal_per_100g": Decimal("130"),
    "protein_per_100g": Decimal("2.7"),
    "carb_per_100g": Decimal("28.0"),
    "fat_per_100g": Decimal("0.3"),
}


def test_tc_u_09_pirinc_pilavi_100_g_130() -> None:
    """AC-02.1: 200 g → 260.0 kcal, P 5.4 g, K 56.0 g, Y 0.6 g (Decimal, bir ondalık)."""
    result = nutrition_for(**PIRINC_PILAVI, quantity_g=200)
    assert result == Nutrition(
        kcal=Decimal("260.0"),
        protein_g=Decimal("5.4"),
        carb_g=Decimal("56.0"),
        fat_g=Decimal("0.6"),
    )
    assert [str(v) for v in (result.kcal, result.protein_g, result.carb_g, result.fat_g)] == [
        "260.0",
        "5.4",
        "56.0",
        "0.6",
    ]
    assert all(
        isinstance(v, Decimal) for v in (result.kcal, result.protein_g, result.carb_g, result.fat_g)
    )


def _float_usages(source: str) -> list[str]:
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            found.append(f"float sabiti {node.value!r} (satır {node.lineno})")
        if isinstance(node, ast.Name) and node.id == "float":
            found.append(f"float adı (satır {node.lineno})")
    return found


def test_tc_u_16_hesap_modulu_kaynak_kodunda_float() -> None:
    """BR-12, NFR-10: hesap modülünde float sabiti veya float() çağrısı yok; Decimal kullanılır."""
    source = inspect.getsource(calculation)
    assert _float_usages(source) == []
    assert "Decimal" in source
    # Denetimin kendisi çalışıyor: float içeren örnek yakalanır.
    assert sorted(_float_usages("x = float(1)\ny = 0.5\n")) == [
        "float adı (satır 1)",
        "float sabiti 0.5 (satır 2)",
    ]


def test_br12_toplam_saklanan_degerlerin_toplamidir() -> None:
    """FR-05: günlük toplam, kayıtlardaki yuvarlanmış değerlerin toplamıdır."""
    one = nutrition_for(**PIRINC_PILAVI, quantity_g=200)
    two = nutrition_for(**PIRINC_PILAVI, quantity_g=100)
    assert total([one, two]) == Nutrition(
        Decimal("390.0"), Decimal("8.1"), Decimal("84.0"), Decimal("0.9")
    )
    assert total([]) == EMPTY


def test_br12_float_girdi_reddedilir() -> None:
    with pytest.raises(TypeError):
        portion_value(0.3, 150)  # type: ignore[arg-type]
