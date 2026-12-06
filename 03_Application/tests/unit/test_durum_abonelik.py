"""Abonelik durum geçişleri – BR-05, FR-12, SRS 6.3, V-02, V-30 (Test_Design §4.1).

``expire_due`` zamanlayıcının ve okuma anındaki süre dolumunun ortak işlevidir (V-30): now ≥
bitiş olan ACTIVE abonelik EXPIRED olur (bitiş − 1 sn ACTIVE). Veritabanı geçici SQLite'tır;
HTTP yoktur.
"""

from datetime import datetime, timedelta

import pytest
from sqlalchemy.orm import Session, sessionmaker

from fitdenge.core.clock import ISTANBUL, FixedClock
from fitdenge.models import SubscriptionStatus, UserRole
from fitdenge.services.subscriptions import expire_due, run_expiry
from tests.factories import CLIENT_EMAIL, add_subscription, approved_expert, make_user

pytestmark = pytest.mark.unit

S = datetime(2026, 12, 1, 10, 0, tzinfo=ISTANBUL)
END = S + timedelta(days=30)


@pytest.fixture
def subscription(db_session: Session):  # type: ignore[no-untyped-def]
    expert = approved_expert(db_session)
    client = make_user(db_session, CLIENT_EMAIL)
    return add_subscription(db_session, client, expert, started_at=S)


def _status(db: Session, subscription) -> SubscriptionStatus:  # type: ignore[no-untyped-def]
    db.expire_all()
    db.refresh(subscription)
    return subscription.status


def test_tc_u_94_zamanlayici_now_s_30_gun(db_session: Session, subscription) -> None:  # type: ignore[no-untyped-def]
    """V-02: bitiş anı (S + 30 gün) → EXPIRED."""
    assert expire_due(db_session, END) == 1
    db_session.commit()
    assert _status(db_session, subscription) == SubscriptionStatus.EXPIRED


def test_tc_u_95_zamanlayici_now_s_30_gun(db_session: Session, subscription) -> None:  # type: ignore[no-untyped-def]
    """V-02: bitiş − 1 sn → ACTIVE kalır."""
    assert expire_due(db_session, END - timedelta(seconds=1)) == 0
    db_session.commit()
    assert _status(db_session, subscription) == SubscriptionStatus.ACTIVE


def test_v30_expire_due_idempotent(db_session: Session, subscription) -> None:  # type: ignore[no-untyped-def]
    """V-30: ikinci çalışma hiçbir şeyi değiştirmez; son durumlar (SRS 6.3) dokunulmaz."""
    expert = approved_expert(db_session, "koc@ornek.com", UserRole.COACH, full_name="Koç")
    cancelled = add_subscription(
        db_session, make_user(db_session, "iptal@ornek.com"), expert, "CANCELLED", started_at=S
    )
    assert expire_due(db_session, END + timedelta(days=5)) == 1
    db_session.commit()
    assert expire_due(db_session, END + timedelta(days=5)) == 0
    db_session.commit()
    assert _status(db_session, subscription) == SubscriptionStatus.EXPIRED
    assert _status(db_session, cancelled) == SubscriptionStatus.CANCELLED


def test_v30_run_expiry_kendi_oturumunu_acar_ve_kaydeder(
    db_session: Session,
    subscription,  # type: ignore[no-untyped-def]
    engine,  # type: ignore[no-untyped-def]
) -> None:
    """V-30: zamanlayıcının tek çalışması saatin anını kullanır ve sonucu kalıcı yazar."""
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    assert run_expiry(factory, FixedClock(END)) == 1
    assert run_expiry(factory, FixedClock(END)) == 0
    assert _status(db_session, subscription) == SubscriptionStatus.EXPIRED
