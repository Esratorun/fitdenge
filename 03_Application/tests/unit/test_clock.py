"""Saat (clock) bağımlılığı – AS-05, BR-08, V-08, R-10, STP §5.3."""

import os
import time
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta

import pytest

from fitdenge.core.clock import (
    ISTANBUL,
    Clock,
    FixedClock,
    SystemClock,
    local_date,
    to_istanbul,
    to_utc,
    today,
)
from tests.conftest import T0

pytestmark = pytest.mark.unit


def test_as05_fixed_clock_t0_istanbul_saatini_dondurur(fixed_clock: FixedClock) -> None:
    """T0 = 08.12.2026 10:00 Europe/Istanbul (Test_Design §0.3)."""
    now = fixed_clock.now()
    assert now == T0
    assert now.tzinfo == ISTANBUL
    assert now.utcoffset() == timedelta(hours=3)
    assert today(fixed_clock) == date(2026, 12, 8)


def test_as05_fixed_clock_saat_dilimsiz_zamani_istanbul_kabul_eder() -> None:
    clock = FixedClock(datetime(2026, 12, 8, 10, 0))
    assert clock.now() == T0


def test_as05_fixed_clock_utc_zamani_istanbula_cevirir() -> None:
    clock = FixedClock(datetime(2026, 12, 8, 7, 0, tzinfo=UTC))
    assert clock.now() == T0
    assert clock.now().tzinfo == ISTANBUL


def test_as05_fixed_clock_set_ve_advance(fixed_clock: FixedClock) -> None:
    fixed_clock.advance(timedelta(hours=72))
    assert fixed_clock.now() == datetime(2026, 12, 11, 10, 0, tzinfo=ISTANBUL)
    fixed_clock.set(datetime(2026, 12, 1, 9, 30))
    assert fixed_clock.now() == datetime(2026, 12, 1, 9, 30, tzinfo=ISTANBUL)


def test_br08_gece_yarisi_gecisinde_bugun_istanbula_gore_degisir() -> None:
    """TC-U-107 (altyapı): 23:59:59 → 00:00:00 geçişinde gün İstanbul saatine göre değişir."""
    clock = FixedClock(datetime(2026, 12, 7, 23, 59, 59))
    assert today(clock) == date(2026, 12, 7)
    clock.advance(timedelta(seconds=1))
    assert clock.now() == datetime(2026, 12, 8, 0, 0, tzinfo=ISTANBUL)
    assert today(clock) == date(2026, 12, 8)


def test_br08_istanbul_0030_utc_onceki_gun_ama_bugun_8_aralik() -> None:
    """TC-U-107 (altyapı): 08.12 00:30 TR = 07.12 21:30 UTC → bugün 08.12."""
    moment_utc = datetime(2026, 12, 7, 21, 30, tzinfo=UTC)
    assert moment_utc.date() == date(2026, 12, 7)
    assert local_date(moment_utc) == date(2026, 12, 8)
    assert today(FixedClock(moment_utc)) == date(2026, 12, 8)


def test_as05_utc_istanbul_donusumu_mutlak_zamani_korur() -> None:
    utc = to_utc(T0)
    assert utc == datetime(2026, 12, 8, 7, 0, tzinfo=UTC)
    assert utc.tzinfo == UTC
    assert to_istanbul(utc) == T0
    assert to_istanbul(utc).tzinfo == ISTANBUL


@pytest.mark.parametrize("func", [to_utc, to_istanbul, local_date])
def test_as05_saat_dilimsiz_zaman_donusumde_reddedilir(func) -> None:
    with pytest.raises(ValueError):
        func(datetime(2026, 12, 8, 10, 0))


def test_as05_system_clock_istanbul_saat_dilimli_simdiki_zaman() -> None:
    clock = SystemClock()
    before = datetime.now(UTC)
    now = clock.now()
    after = datetime.now(UTC)
    assert now.tzinfo == ISTANBUL
    assert before <= now <= after
    assert isinstance(clock, Clock)
    assert isinstance(FixedClock(T0), Clock)


@pytest.fixture
def process_tz_utc() -> Iterator[None]:
    """Sürecin yerel saat dilimini UTC yapar (sunucu UTC çalışıyor; R-10)."""
    previous = os.environ.get("TZ")
    os.environ["TZ"] = "UTC"
    time.tzset()
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = previous
        time.tzset()


@pytest.mark.skipif(not hasattr(time, "tzset"), reason="time.tzset yalnızca POSIX'te (CI Linux)")
def test_r10_sunucu_utc_calisirken_saat_ve_gun_istanbula_gore(process_tz_utc: None) -> None:
    """PR#2 inceleme bulgusu 7: R-10 – sunucunun yerel saat dilimi sonucu değiştirmez.

    CI ayrıca TZ=UTC ile çalışır; böylece tüm test seti UTC sunucuda da denenir.
    """
    assert time.localtime().tm_gmtoff == 0
    now = SystemClock().now()
    assert now.utcoffset() == timedelta(hours=3)
    # 08.12.2026 22:30 UTC = 09.12.2026 01:30 Istanbul → "bugün" 9 Aralık (V-08).
    late_utc = datetime(2026, 12, 8, 22, 30, tzinfo=UTC)
    assert today(FixedClock(late_utc)) == date(2026, 12, 9)
    assert local_date(datetime.fromtimestamp(late_utc.timestamp(), UTC)) == date(2026, 12, 9)
