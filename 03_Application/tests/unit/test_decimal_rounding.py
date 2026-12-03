"""Decimal ve half-up yuvarlama yardımcıları – BR-12, R-09, CLAUDE.md kural 4."""

from decimal import Decimal

import pytest

from fitdenge.core.decimal_type import (
    DecimalText,
    round_half_up,
    round_one_decimal,
    round_whole,
    to_decimal,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("4.05", "4.1"),  # TC-U-105: float ile 4.0 çıkardı
        ("2.25", "2.3"),
        ("0.45", "0.5"),  # TC-U-106
        ("0.15", "0.2"),
        ("260.0", "260.0"),
        ("5.44", "5.4"),
        ("-4.05", "-4.1"),
    ],
)
def test_br12_bir_ondaliga_half_up(value: str, expected: str) -> None:
    result = round_one_decimal(Decimal(value))
    assert result == Decimal(expected)
    assert str(result) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("112.5", 113),  # TC-U-11: banker's rounding 112 verirdi
        ("0.5", 1),
        ("2.5", 3),
        ("3.5", 4),
        ("280", 280),  # TC-U-10
        ("279.49", 279),
    ],
)
def test_br12_tam_sayiya_half_up(value: str, expected: int) -> None:
    result = round_whole(Decimal(value))
    assert result == expected
    assert isinstance(result, int)


def test_br12_besin_hesabi_decimal_ile_4_05_yukari_yuvarlanir() -> None:
    """TC-U-105: 100 g değeri 8.1, miktar 50 g → 4.05 → 4.1 (half-up)."""
    exact = Decimal("8.1") * Decimal(50) / Decimal(100)
    assert exact == Decimal("4.05")
    assert round_one_decimal(exact) == Decimal("4.1")
    # Aynı hesap float ile yapılsaydı 4.0 çıkardı (R-09'un nedeni).
    assert round(8.1 * 50 / 100, 1) == 4.0


def test_br12_yakilan_kalori_ara_hesabi_decimal() -> None:
    """TC-U-12 (altyapı): 6.8 × 65 × (10/60) = 73.666… → 74."""
    hours = Decimal(10) / Decimal(60)
    assert round_whole(Decimal("6.8") * Decimal(65) * hours) == 74


def test_br12_round_half_up_istenen_basamaga() -> None:
    assert round_half_up("12.345", Decimal("0.01")) == Decimal("12.35")


@pytest.mark.parametrize("value", [Decimal("1.5"), 7, "70.5", "-3"])
def test_br12_to_decimal_gecerli_degerleri_kabul_eder(value) -> None:
    assert to_decimal(value) == Decimal(str(value))


@pytest.mark.parametrize("value", [4.05, True, None, [1]])
def test_br12_to_decimal_float_ve_desteklenmeyen_turu_reddeder(value) -> None:
    with pytest.raises(TypeError):
        to_decimal(value)


@pytest.mark.parametrize("value", ["abc", "", "NaN", "Infinity", Decimal("NaN")])
def test_br12_to_decimal_gecersiz_sayiyi_reddeder(value) -> None:
    with pytest.raises(ValueError):
        to_decimal(value)


def test_r09_decimal_text_bind_basamak_sayisini_sabitler() -> None:
    column_type = DecimalText(scale=1)
    assert column_type.process_bind_param(Decimal("70"), None) == "70.0"
    assert column_type.process_bind_param("2.7", None) == "2.7"
    assert column_type.process_bind_param(130, None) == "130.0"
    assert column_type.process_bind_param(None, None) is None
    assert DecimalText(scale=2).process_bind_param(Decimal("750"), None) == "750.00"


def test_r09_decimal_text_fazla_basamagi_sessizce_yuvarlamaz() -> None:
    with pytest.raises(ValueError):
        DecimalText(scale=1).process_bind_param(Decimal("70.25"), None)


def test_r09_decimal_text_float_kabul_etmez() -> None:
    with pytest.raises(TypeError):
        DecimalText(scale=1).process_bind_param(70.5, None)


def test_r09_decimal_text_result_decimal_doner() -> None:
    column_type = DecimalText(scale=1)
    assert column_type.process_result_value("4.1", None) == Decimal("4.1")
    assert isinstance(column_type.process_result_value("4.1", None), Decimal)
    assert column_type.process_result_value(None, None) is None
    assert repr(column_type) == "DecimalText(scale=1)"


def test_r09_decimal_text_negatif_olcek_reddedilir() -> None:
    with pytest.raises(ValueError):
        DecimalText(scale=-1)
