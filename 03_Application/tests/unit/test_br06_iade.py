"""BR-06 iade – FR-12, V-01, AC-10.1, AC-10.2 (Test_Design §2.7).

Başlangıç S = 01.12.2026 10:00 (Europe/Istanbul), ücret 750 TL. Geçen süre 72:00 dahil ≤ 72 saatse
%100, sonra %0 iade; tutar Decimal ve ROUND_HALF_UP (BR-12 kuralı para için de).
"""

from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from fitdenge.core.clock import ISTANBUL
from fitdenge.models import ExpertProfile, Subscription
from fitdenge.services.subscriptions import refund_for

pytestmark = pytest.mark.unit

S = datetime(2026, 12, 1, 10, 0, tzinfo=ISTANBUL)
FEE = Decimal("750.00")


def test_tc_u_44_iptal_ani_s_71_59() -> None:
    """AC-10.1: ilk 72 saat içinde iptal → %100 iade."""
    assert refund_for(FEE, S, S + timedelta(hours=71, minutes=59)) == Decimal("750.00")


def test_tc_u_45_iptal_ani_s_72_00() -> None:
    """V-01: 72:00 dahildir → %100."""
    assert refund_for(FEE, S, S + timedelta(hours=72)) == Decimal("750.00")


def test_tc_u_46_iptal_ani_s_72_01() -> None:
    """V-01, AC-10.2: 72:01 ve sonrası %0; tutar 0.00 olarak kaydedilir."""
    refund = refund_for(FEE, S, S + timedelta(hours=72, minutes=1))
    assert refund == Decimal("0.00")
    assert str(refund) == "0.00"


def test_tc_u_47_uzman_ucreti_sonradan_900_tl() -> None:
    """FR-12, RR-08, V-26: abonelik başlangıç ücretini saklar; uzman ücreti 900 TL'ye çıksa da
    iade saklanan 750 TL'den hesaplanır (API düzeyi: test_v26_ucret_degisikligi_*)."""
    profile = ExpertProfile(user_id=1, specialty_description="x", bio="y", monthly_fee=FEE)
    subscription = Subscription(monthly_fee=profile.monthly_fee, started_at=S)
    profile.monthly_fee = Decimal("900.00")  # V-26: sonradan ücret değişikliği
    refund = refund_for(subscription.monthly_fee, subscription.started_at, S + timedelta(hours=10))
    assert refund == Decimal("750.00")


def test_br06_iade_kurusu_korur_ve_decimal_dondurur() -> None:
    """BR-06: iade Decimal; kuruşlu ücret (V-28) aynen iade edilir."""
    refund = refund_for(Decimal("100.55"), S, S + timedelta(hours=1))
    assert isinstance(refund, Decimal) and refund == Decimal("100.55")
