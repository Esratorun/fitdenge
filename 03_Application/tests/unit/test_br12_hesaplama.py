"""BR-12 hesaplama – TC-U-09..TC-U-16; FR-03, FR-07, FR-08, AC-02.1, AC-05.1, AC-05.2, NFR-10
(Test_Design §1.4).
"""

import ast
import inspect
from decimal import Decimal

import pytest

from fitdenge.services import calculation
from fitdenge.services.calculation import (
    EMPTY,
    Nutrition,
    burned_kcal,
    net_kcal,
    nutrition_for,
    portion_value,
    total,
)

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


# --- FR-07 yakılan kalori, FR-08 net kalori (M3) ----------------------------------------------


def test_tc_u_10_kosu_met_8_0_kilo() -> None:
    """AC-05.1: koşu MET 8.0, 70 kg, 30 dk → 8.0 × 70 × 0.5 = 280 kcal."""
    assert burned_kcal(Decimal("8.0"), Decimal("70.0"), 30) == 280


def test_tc_u_11_fitness_met_5_0_kilo() -> None:
    """5.0 × 45 × 0.5 = 112.5 → 113 (half-up; banker's rounding 112 verirdi)."""
    assert burned_kcal(Decimal("5.0"), Decimal("45"), 30) == 113
    assert round(Decimal("112.5")) == 112  # Bankacı yuvarlaması farklı sonuç verir.


def test_tc_u_12_bisiklet_met_6_8_65() -> None:
    """6.8 × 65 × 10/60 = 73.666… → 74; saat = dk/60 Decimal ile hesaplanır."""
    assert burned_kcal(Decimal("6.8"), Decimal("65"), 10) == 74
    # Ara hesap dakika/60 Decimal'dir; 10/60 kayan noktaya çevrilmez.
    assert burned_kcal("6.8", "65", 10) == 74


def test_tc_u_13_ek_a_met_tablosu_yuruyus() -> None:
    """SRS Ek A: yürüyüş 3.5, koşu 8.0, bisiklet 6.8, fitness 5.0, yüzme 6.0, diğer 4.0;
    60 kg × 60 dk → MET × 60."""
    from seed.met import MET_VALUES

    assert {kind.value: met for kind, _, met in MET_VALUES} == {
        "WALKING": "3.5",
        "RUNNING": "8.0",
        "CYCLING": "6.8",
        "FITNESS": "5.0",
        "SWIMMING": "6.0",
        "OTHER": "4.0",
    }
    results = {
        kind.value: burned_kcal(Decimal(met), Decimal("60"), 60) for kind, _, met in MET_VALUES
    }
    assert results == {
        "WALKING": 210,
        "RUNNING": 480,
        "CYCLING": 408,
        "FITNESS": 300,
        "SWIMMING": 360,
        "OTHER": 240,
    }


def test_tc_u_14_alinan_1800_yakilan_280() -> None:
    """AC-05.2: alınan 1800, yakılan 280 → net 1520."""
    assert net_kcal(Decimal("1800.0"), 280) == Decimal("1520.0")
    assert str(net_kcal(Decimal("1800.0"), 280)) == "1520.0"


def test_tc_u_15_alinan_0_yakilan_300() -> None:
    """Alınan 0, yakılan 300 → net −300 (negatif net geçerlidir)."""
    assert net_kcal(Decimal("0.0"), 300) == Decimal("-300")
