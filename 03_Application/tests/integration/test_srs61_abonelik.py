"""SRS 6.1 abonelik başlatma karar tablosu – FR-12, BR-02, BR-03, BR-04, AC-08.1, AC-08.3,
AC-08.4, V-02, V-15 (Test_Design §3.1).

K1 uzman APPROVED değil → 404; K2 kontenjan dolu → 409; K3 bu uzmana aktif abonelik → 409;
K4 aynı uzman türünde aktif abonelik → 409; K5 → ACTIVE abonelik + özel oda (tek işlem, NFR-08).
Sabit saat T0 = 08.12.2026 10:00.
"""

from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import ApplicationStatus, SubscriptionStatus, UserRole
from tests.conftest import T0
from tests.factories import (
    active_total,
    add_application,
    add_subscription,
    approved_expert,
    fill_clients,
    login_client,
    make_user,
    room_count,
    subscribe,
    subscription_rows,
)

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("status", [ApplicationStatus.PENDING, ApplicationStatus.REJECTED])
def test_tc_i_24_k1_pending_ve_ayrica_rejected(
    client: TestClient, db_session: Session, status: ApplicationStatus
) -> None:
    """K1, BR-02: onaylı olmayan uzmana abonelik 404; abonelik ve oda oluşmaz."""
    expert = make_user(db_session, "bekleyen@ornek.com", role=UserRole.DIETITIAN)
    add_application(db_session, expert, status)
    login_client(client, db_session)
    for expert_id in (expert.id, 9999):  # onaysız ve hiç olmayan uzman
        response = subscribe(client, expert_id)
        assert response.status_code == 404
        assert response.json() == {
            "code": "EXPERT_NOT_FOUND",
            "message": "Uzman bulunamadı",
            "fieldErrors": {},
        }
    assert subscription_rows(db_session) == [] and room_count(db_session) == 0


def test_tc_i_25_k2_approved_uzman_20_aktif(client: TestClient, db_session: Session) -> None:
    """K2, BR-04: 20 aktif danışan → 409 "Kontenjan dolu"; abonelik yok."""
    expert = approved_expert(db_session)
    fill_clients(db_session, expert, 20)
    login_client(client, db_session)
    response = subscribe(client, expert.id)
    assert response.status_code == 409
    assert response.json()["message"] == "Kontenjan dolu"
    assert response.json()["code"] == "CAPACITY_FULL"
    assert len(subscription_rows(db_session)) == 20 and room_count(db_session) == 20


def test_tc_i_26_k3_danisanin_bu_uzmana_active(client: TestClient, db_session: Session) -> None:
    """K3, BR-03: aynı uzmana ikinci aktif abonelik açılamaz (409)."""
    expert = approved_expert(db_session)
    user = login_client(client, db_session)
    add_subscription(db_session, user, expert, started_at=T0 - timedelta(days=2))
    response = subscribe(client, expert.id)
    assert response.status_code == 409
    assert response.json()["code"] == "ALREADY_SUBSCRIBED"
    assert response.json()["message"] == "Bu uzmana zaten aktif aboneliğiniz var"
    assert len(subscription_rows(db_session)) == 1


def test_tc_i_27_k4_danisanin_baska_bir_diyetisyene(
    client: TestClient, db_session: Session
) -> None:
    """K4, AC-08.3, V-15: başka diyetisyene aktif abonelik varken ikinci diyetisyen → 409."""
    first = approved_expert(db_session, "d1@ornek.com", full_name="Birinci Diyetisyen")
    second = approved_expert(db_session, "d2@ornek.com", full_name="İkinci Diyetisyen")
    user = login_client(client, db_session)
    add_subscription(db_session, user, first)
    response = subscribe(client, second.id)
    assert response.status_code == 409
    assert response.json() == {
        "code": "SAME_ROLE_ACTIVE",
        "message": "Aynı anda tek diyetisyen aboneliğiniz olabilir",
        "fieldErrors": {},
    }
    assert len(subscription_rows(db_session)) == 1 and room_count(db_session) == 1


def test_k4_ikinci_spor_kocu_mesaji(client: TestClient, db_session: Session) -> None:
    """K4, V-15, V-07: spor koçunda aynı kural, AC-08.3 üslubunda mesaj."""
    first = approved_expert(db_session, "k1@ornek.com", UserRole.COACH, full_name="Koç Bir")
    second = approved_expert(db_session, "k2@ornek.com", UserRole.COACH, full_name="Koç İki")
    user = login_client(client, db_session)
    add_subscription(db_session, user, first)
    response = subscribe(client, second.id)
    assert response.status_code == 409
    assert response.json()["message"] == "Aynı anda tek spor koçu aboneliğiniz olabilir"


def test_tc_i_28_k5_kosullarin_hepsi_uygun_12(client: TestClient, db_session: Session) -> None:
    """K5, AC-08.1, V-02: 12 aktif danışanlı diyetisyen; ACTIVE, bitiş = başlangıç + 30 gün,
    özel oda oluşur, aktif sayı 13; ödenen ücret başlangıç ücreti (FR-12)."""
    expert = approved_expert(db_session)
    fill_clients(db_session, expert, 12)
    login_client(client, db_session)
    response = subscribe(client, expert.id)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "ACTIVE"
    assert body["startedAt"] == "2026-12-08T10:00:00+03:00"
    assert body["endsAt"] == "2027-01-07T10:00:00+03:00"
    started = datetime.fromisoformat(body["startedAt"])
    assert datetime.fromisoformat(body["endsAt"]) - started == timedelta(days=30)
    assert body["monthlyFee"] == "750.00"
    assert body["refundAmount"] is None and body["readOnly"] is False
    assert body["roomId"] is not None
    assert body["expert"] == {"id": expert.id, "fullName": "Deniz Uzman", "role": "DIETITIAN"}
    assert active_total(db_session, expert) == 13
    assert room_count(db_session) == 13
    assert client.get(f"/rooms/{body['roomId']}").status_code == 200


def test_tc_i_29_k5_turevi_diyetisyene_active_abonelik(
    client: TestClient, db_session: Session
) -> None:
    """AC-08.4, V-15: diyetisyene aktif abonelik varken spor koçuna abonelik → ikinci ACTIVE,
    iki ayrı oda."""
    dietitian = approved_expert(db_session, "d@ornek.com", full_name="Diyetisyen")
    coach = approved_expert(db_session, "k@ornek.com", UserRole.COACH, full_name="Koç")
    login_client(client, db_session)
    first = subscribe(client, dietitian.id)
    second = subscribe(client, coach.id)
    assert (first.status_code, second.status_code) == (201, 201)
    assert first.json()["roomId"] != second.json()["roomId"]
    statuses = [s.status for s in subscription_rows(db_session)]
    assert statuses == [SubscriptionStatus.ACTIVE, SubscriptionStatus.ACTIVE]
    listed = client.get("/me/subscriptions").json()["subscriptions"]
    assert {s["expert"]["role"] for s in listed} == {"DIETITIAN", "COACH"}
    assert room_count(db_session) == 2
