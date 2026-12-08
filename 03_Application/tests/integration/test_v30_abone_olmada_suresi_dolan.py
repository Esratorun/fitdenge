"""V-30 / BR-05 / SRS 6.1 K2-K4: abone olma isteği süresi dolmuş aboneliği kendisi EXPIRED yapar.

PR #12 onay notu 1 (Hülya Cerit): ``subscribe()`` içindeki ``expire_due`` satırı silinince eski
testler geçiyordu, çünkü her test önce bir okuma uç noktası (GET) çağırıyor ve aboneliği o
EXPIRED yapıyordu. Buradaki testler arada HİÇBİR okuma yapmadan doğrudan ``POST /subscriptions``
gönderir: bitişi geçmiş ama veritabanında hâlâ ACTIVE görünen abonelik kontenjan (BR-04, K2),
aynı uzman (K3) ve aynı uzman türü (K4) kararlarını etkilememelidir (V-02, V-30).

Giriş (``/auth/login``) abonelik verisi okumaz; ön koşul ``add_subscription`` ile doğrudan
veritabanına yazılır.
"""

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import SubscriptionStatus
from tests.conftest import T0
from tests.factories import (
    add_subscription,
    approved_expert,
    fill_clients,
    login_client,
    make_user,
    subscribe,
    subscription_rows,
)

pytestmark = pytest.mark.integration

EXPIRED_START = T0 - timedelta(days=30)  # bitiş = T0 → now ≥ bitiş (V-02), ama satır ACTIVE


def _status_of(db: Session, subscription_id: int) -> SubscriptionStatus:
    return next(s.status for s in subscription_rows(db) if s.id == subscription_id)


def test_v30_k2_dolu_gorunen_kontenjanda_suresi_dolan_sayilmaz_dogrudan_post_201(
    client: TestClient, db_session: Session
) -> None:
    """(a) 19 ACTIVE + 1 bitişi geçmiş ACTIVE = 20 görünür; doğrudan POST 201 (BR-04, K2)."""
    expert = approved_expert(db_session)
    fill_clients(db_session, expert, 19)
    old_client = make_user(db_session, "eski@ornek.com")
    stale = add_subscription(db_session, old_client, expert, started_at=EXPIRED_START)
    login_client(client, db_session)
    response = subscribe(client, expert.id)
    assert response.status_code == 201, response.json()
    assert _status_of(db_session, stale.id) == SubscriptionStatus.EXPIRED


def test_v30_k3_ayni_uzmana_suresi_dolan_abonelik_yeniden_abone_olmayi_engellemez(
    client: TestClient, db_session: Session
) -> None:
    """(b) Aynı diyetisyene bitişi geçmiş ACTIVE abonelik; doğrudan POST 201, yeni kayıt (K3,
    SRS 6.3 "yeni kayıt")."""
    expert = approved_expert(db_session)
    user = login_client(client, db_session)
    stale = add_subscription(db_session, user, expert, started_at=EXPIRED_START)
    response = subscribe(client, expert.id)
    assert response.status_code == 201, response.json()
    assert response.json()["id"] != stale.id
    assert _status_of(db_session, stale.id) == SubscriptionStatus.EXPIRED


def test_v30_k4_ayni_turde_suresi_dolan_abonelik_baska_diyetisyeni_engellemez(
    client: TestClient, db_session: Session
) -> None:
    """Başka diyetisyene bitişi geçmiş ACTIVE abonelik; yeni diyetisyene doğrudan POST 201 (K4)."""
    old = approved_expert(db_session, "eski-uzman@ornek.com")
    new = approved_expert(db_session, "yeni-uzman@ornek.com", full_name="Ece Uzman")
    user = login_client(client, db_session)
    stale = add_subscription(db_session, user, old, started_at=EXPIRED_START)
    response = subscribe(client, new.id)
    assert response.status_code == 201, response.json()
    assert _status_of(db_session, stale.id) == SubscriptionStatus.EXPIRED


def test_srs61_k2_kontenjan_dolu_ve_zaten_abone_ise_once_kontenjan_dolu(
    client: TestClient, db_session: Session
) -> None:
    """PR #12 onay notu 2: K2 sütununda K3/K4 önemsiz; danışan 20 aktif danışandan biri olsa da
    sonuç 409 CAPACITY_FULL "Kontenjan dolu" (AC-08.2). Kontrol sırası değişirse kırmızı olur."""
    expert = approved_expert(db_session)
    user = login_client(client, db_session)
    add_subscription(db_session, user, expert)
    fill_clients(db_session, expert, 19)
    response = subscribe(client, expert.id)
    assert response.status_code == 409
    assert (response.json()["code"], response.json()["message"]) == (
        "CAPACITY_FULL",
        "Kontenjan dolu",
    )
