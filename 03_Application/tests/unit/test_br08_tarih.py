"""BR-08 takip kaydı tarihi (BVA, bugün = 08.12.2026) – TC-U-48..51; AC-05.4, V-08, UC-01 5a/5b
(Test_Design §2.8). Öğün (FR-05) bu kuralı kullanır; su ve egzersiz (M3) aynı fonksiyonu kullanacak.
"""

from datetime import date

import pytest

from fitdenge.core.clock import FixedClock, today
from fitdenge.services.tracking_date import (
    FUTURE_DATE_MESSAGE,
    TOO_OLD_MESSAGE,
    check_tracking_date,
    is_editable,
)
from tests.conftest import T0

pytestmark = pytest.mark.unit

BUGUN = today(FixedClock(T0))


def test_tc_u_48_kayit_tarihi_09_12_2026() -> None:
    """bugün+1 → ret; AC-05.4 "Gelecek tarihe kayıt girilemez" birebir."""
    assert FUTURE_DATE_MESSAGE == "Gelecek tarihe kayıt girilemez"
    with pytest.raises(ValueError, match="^Gelecek tarihe kayıt girilemez$"):
        check_tracking_date(date(2026, 12, 9), BUGUN)
    assert not is_editable(date(2026, 12, 9), BUGUN)


def test_tc_u_49_kayit_tarihi_08_12_2026() -> None:
    assert date(2026, 12, 8) == BUGUN
    assert check_tracking_date(date(2026, 12, 8), BUGUN) == date(2026, 12, 8)
    assert is_editable(date(2026, 12, 8), BUGUN)


def test_tc_u_50_kayit_tarihi_01_12_2026() -> None:
    """bugün−7 → kabul (UC-01 5a)."""
    assert check_tracking_date(date(2026, 12, 1), BUGUN) == date(2026, 12, 1)
    assert is_editable(date(2026, 12, 1), BUGUN)


def test_tc_u_51_kayit_tarihi_30_11_2026() -> None:
    """bugün−8 → ret (UC-01 5b); API'de 400, alan: entryDate (TC-I-22)."""
    with pytest.raises(ValueError, match=TOO_OLD_MESSAGE):
        check_tracking_date(date(2026, 11, 30), BUGUN)
    assert not is_editable(date(2026, 11, 30), BUGUN)
