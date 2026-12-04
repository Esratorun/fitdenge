"""Hata tahmini: BR-01 gece yarısı / saat dilimi – TC-U-108; AS-05 (Test_Design §6)."""

from datetime import UTC, date, datetime

import pytest

from fitdenge.core.clock import ISTANBUL, FixedClock, today
from fitdenge.services.registration import is_adult, validate_registration
from tests.factories import registration

pytestmark = pytest.mark.unit


def test_tc_u_108_br_01_yas_hesabi_08() -> None:
    """08.12 00:30 İstanbul'da UTC tarihi hâlâ 07.12; doğum 08.12.2008 kabul (İstanbul esas)."""
    clock = FixedClock(datetime(2026, 12, 8, 0, 30, tzinfo=ISTANBUL))
    assert clock.now().astimezone(UTC).date() == date(2026, 12, 7)
    bugun = today(clock)
    assert bugun == date(2026, 12, 8)
    assert is_adult(date(2008, 12, 8), bugun)
    data = validate_registration(registration(birthDate="2008-12-08"), today=bugun)
    assert data.birth_date == date(2008, 12, 8)
    # UTC tarihi esas alınsaydı kişi bir gün erken reddedilirdi.
    assert not is_adult(date(2008, 12, 8), clock.now().astimezone(UTC).date())
