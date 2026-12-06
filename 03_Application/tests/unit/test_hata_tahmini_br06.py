"""Hata tahmini – BR-06, AS-05, V-01 (Test_Design §6)."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from fitdenge.core.clock import ISTANBUL
from fitdenge.services.subscriptions import refund_for

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("cancel_offset", "expected"),
    [(timedelta(hours=72), "750.00"), (timedelta(hours=72, seconds=1), "0.00")],
)
def test_tc_u_109_br_06_hesabi_baslangic_ve(cancel_offset: timedelta, expected: str) -> None:
    """Başlangıç UTC, iptal +03:00 gösterimiyle gelir; süre mutlak zamandan hesaplanır ve
    72:00 sınırı 3 saat kaymaz."""
    started_utc = datetime(2026, 12, 1, 7, 0, tzinfo=UTC)  # = 10:00 İstanbul
    cancelled_local = (started_utc + cancel_offset).astimezone(ISTANBUL)
    assert refund_for(Decimal("750.00"), started_utc, cancelled_local) == Decimal(expected)
    # Aynı anların ters gösterimi de aynı sonucu verir.
    assert refund_for(
        Decimal("750.00"), started_utc.astimezone(ISTANBUL), cancelled_local.astimezone(UTC)
    ) == Decimal(expected)


def test_br06_saat_dilimsiz_zaman_reddedilir() -> None:
    """AS-05: saat dilimi bilinmeyen an hesaba girmez (sınır sessizce kaymasın)."""
    with pytest.raises(ValueError):
        refund_for(Decimal("750.00"), datetime(2026, 12, 1, 10, 0), datetime.now(UTC))
