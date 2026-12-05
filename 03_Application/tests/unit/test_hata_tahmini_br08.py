"""Hata tahmini: gün değişimi – TC-U-107; BR-08, AS-05, V-08 (Test_Design §6).

"Bugün" Europe/Istanbul takvim günüdür, UTC tarihi değil. (FR-08 enerji dengesinin gün seçimi
M3'te aynı ``today`` fonksiyonunu kullanacak.)
"""

from datetime import UTC, date, datetime

import pytest

from fitdenge.core.clock import ISTANBUL, FixedClock, today
from fitdenge.services.tracking_date import check_tracking_date

pytestmark = pytest.mark.unit


def test_tc_u_107_saat_23_59_59_00() -> None:
    clock = FixedClock(datetime(2026, 12, 7, 23, 59, 59, tzinfo=ISTANBUL))
    assert today(clock) == date(2026, 12, 7)
    with pytest.raises(ValueError, match="Gelecek tarihe kayıt girilemez"):
        check_tracking_date(date(2026, 12, 8), today(clock))
    clock.set(datetime(2026, 12, 8, 0, 0, 0, tzinfo=ISTANBUL))
    assert today(clock) == date(2026, 12, 8)
    assert check_tracking_date(date(2026, 12, 8), today(clock)) == date(2026, 12, 8)
    # 08.12 00:30 TR = 07.12 21:30 UTC → bugün 08.12 (UTC tarihine göre değil).
    utc_moment = datetime(2026, 12, 7, 21, 30, tzinfo=UTC)
    clock.set(utc_moment)
    assert utc_moment.date() == date(2026, 12, 7)
    assert today(clock) == date(2026, 12, 8)
    # BR-08 alt sınırı da İstanbul gününe göre: bugün−7 = 01.12 kabul, 30.11 ret.
    assert check_tracking_date(date(2026, 12, 1), today(clock)) == date(2026, 12, 1)
    with pytest.raises(ValueError):
        check_tracking_date(date(2026, 11, 30), today(clock))
