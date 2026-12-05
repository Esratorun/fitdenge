"""Hata tahmini: yuvarlama – TC-U-105, TC-U-106; BR-12 (Test_Design §6)."""

from decimal import Decimal

import pytest

from fitdenge.services.calculation import portion_value

pytestmark = pytest.mark.unit


def test_tc_u_105_100_g_degeri_8_1() -> None:
    """8.1 × 50 / 100 = 4.05 → 4.1 (half-up); float ile 4.0 çıkardı."""
    assert portion_value(Decimal("8.1"), 50) == Decimal("4.1")
    assert round(8.1 * 50 / 100, 1) == 4.0  # float + banker's rounding hatası (karşılaştırma)


def test_tc_u_106_100_g_degeri_0_3() -> None:
    """0.3 × 150 / 100 = 0.45 → 0.5 (half-up)."""
    assert portion_value(Decimal("0.3"), 150) == Decimal("0.5")
    assert str(portion_value("0.3", 150)) == "0.5"
