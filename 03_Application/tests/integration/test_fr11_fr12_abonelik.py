"""FR-11 uzman listesi, FR-12 abonelik – BR-02, BR-04, NFR-05, UC-04, V-15, V-26, V-30, V-31,
V-32, V-33 (Test_Design §8).
"""

import asyncio
import time
from datetime import timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.config import Settings
from fitdenge.core.clock import FixedClock
from fitdenge.main import create_app
from fitdenge.models import ApplicationStatus, SubscriptionStatus, UserRole
from fitdenge.services.food_recognizer import MockFoodRecognizer
from tests.conftest import T0
from tests.factories import (
    BASE_EXPERT_FIELDS,
    EXPERT_EMAIL,
    add_application,
    add_subscription,
    approved_expert,
    fill_clients,
    login,
    login_admin,
    login_client,
    make_user,
    subscribe,
    subscription_rows,
)

pytestmark = pytest.mark.integration


# --------------------------------------------------------------------------- FR-11, V-15, V-33
@pytest.fixture
def experts(db_session: Session) -> dict[str, int]:
    """Onaylı diyetisyen (12 danışan), onaylı koç, bekleyen ve reddedilen uzman."""
    dietitian = approved_expert(db_session, "d@ornek.com", full_name="Ayla Diyetisyen")
    fill_clients(db_session, dietitian, 12)
    coach = approved_expert(
        db_session, "k@ornek.com", UserRole.COACH, fee="500.50", full_name="Berk Koç"
    )
    pending = make_user(db_session, "p@ornek.com", role=UserRole.DIETITIAN)
    add_application(db_session, pending, ApplicationStatus.PENDING)
    rejected = make_user(db_session, "r@ornek.com", role=UserRole.COACH)
    add_application(db_session, rejected, ApplicationStatus.REJECTED)
    return {"d": dietitian.id, "k": coach.id, "p": pending.id, "r": rejected.id}


def test_fr11_br02_yalnizca_onayli_uzmanlar_listelenir(
    client: TestClient, db_session: Session, experts: dict[str, int]
) -> None:
    """BR-02: PENDING ve REJECTED uzman listede ve profilde yok (404, SRS 6.1 K1)."""
    login_client(client, db_session)
    listed = client.get("/experts").json()["experts"]
    assert [e["id"] for e in listed] == [experts["d"], experts["k"]]
    for key in ("p", "r"):
        assert client.get(f"/experts/{experts[key]}").status_code == 404


def test_fr11_v33_listede_ad_alan_ozgecmis_ucret_kontenjan_ve_rozet(
    client: TestClient, db_session: Session, experts: dict[str, int]
) -> None:
    login_client(client, db_session)
    first = client.get("/experts").json()["experts"][0]
    assert first == {
        "id": experts["d"],
        "fullName": "Ayla Diyetisyen",
        "role": "DIETITIAN",
        "specialtyDescription": "Klinik beslenme",
        "bio": BASE_EXPERT_FIELDS["bio"],
        "monthlyFee": "750.00",
        "activeClients": 12,
        "capacity": 20,
        "isFull": False,
        "approvedBadge": True,
    }
    assert client.get(f"/experts/{experts['k']}").json()["monthlyFee"] == "500.50"


@pytest.mark.parametrize(("value", "key"), [("DIETITIAN", "d"), ("COACH", "k")])
def test_fr11_v15_uzman_turune_gore_filtre(
    client: TestClient, db_session: Session, experts: dict[str, int], value: str, key: str
) -> None:
    login_client(client, db_session)
    listed = client.get(f"/experts?type={value}").json()["experts"]
    assert [e["id"] for e in listed] == [experts[key]]


def test_fr11_gecersiz_filtre_400_alan_hatasi(client: TestClient, db_session: Session) -> None:
    """NFR-06: tanımsız uzman türü 400, alan hatası ``type``."""
    login_client(client, db_session)
    response = client.get("/experts?type=ADMIN")
    assert response.status_code == 400
    assert "type" in response.json()["fieldErrors"]


# --------------------------------------------------------------------------- TC-I-48/49 (M5)
def test_fr11_bekleyen_uzman_onaylaninca_listede_gorunur(
    client: TestClient, db_session: Session
) -> None:
    """TC-I-48/49 kalan kısmı uçtan uca: kayıt → listede yok; admin onayı → listede, rozetli."""
    from tests.factories import latest_application, register_expert

    assert register_expert(client).status_code == 201
    login_client(client, db_session)
    assert client.get("/experts").json()["experts"] == []
    application_id = latest_application(db_session).id
    login_admin(client, db_session)
    assert client.post(f"/admin/applications/{application_id}/approve").status_code == 200
    login(client, "danisan@ornek.com")
    listed = client.get("/experts").json()["experts"]
    assert [(e["fullName"], e["approvedBadge"]) for e in listed] == [("Ayşe Deneme", True)]


# --------------------------------------------------------------------------- V-26 / FR-12
def test_v26_ucret_degisikligi_aktif_aboneligi_etkilemez(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    """FR-12, RR-08, V-26, TC-U-47: abonelik 750 TL ile başlar; uzman ücreti 900 TL yapınca
    mevcut aboneliğin ücreti ve iadesi 750 TL kalır; yeni abonelik 900 TL ile başlar."""
    expert = approved_expert(db_session)
    first = login_client(client, db_session)
    created = subscribe(client, expert.id).json()
    client.cookies.clear()
    assert login(client, EXPERT_EMAIL).status_code == 200
    assert client.put("/me/monthly-fee", json={"monthlyFee": "900"}).status_code == 200
    login(client, first.email)
    assert client.get("/me/subscriptions").json()["subscriptions"][0]["monthlyFee"] == "750.00"
    fixed_clock.advance(timedelta(hours=10))
    cancelled = client.post(f"/subscriptions/{created['id']}/cancel").json()
    assert (cancelled["monthlyFee"], cancelled["refundAmount"]) == ("750.00", "750.00")
    login_client(client, db_session, "yeni@ornek.com")
    assert client.get(f"/experts/{expert.id}").json()["monthlyFee"] == "900.00"
    assert subscribe(client, expert.id).json()["monthlyFee"] == "900.00"


# --------------------------------------------------------------------------- V-30
def test_v30_okuma_aninda_suresi_dolan_expired_gorunur_ve_kontenjan_acilir(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    """V-30, BR-05: zamanlayıcı kapalıyken de bitiş anında Aboneliklerim EXPIRED gösterir;
    uzmanın kontenjanı ve Danışanlarım güncellenir."""
    expert = approved_expert(db_session)
    fill_clients(db_session, expert, 19)
    login_client(client, db_session)
    created = subscribe(client, expert.id).json()
    assert client.get(f"/experts/{expert.id}").json()["isFull"] is True
    fixed_clock.advance(timedelta(days=30))
    mine = client.get("/me/subscriptions").json()["subscriptions"][0]
    assert (mine["id"], mine["status"], mine["readOnly"]) == (created["id"], "EXPIRED", True)
    assert client.get(f"/experts/{expert.id}").json()["activeClients"] == 0
    room = client.get(f"/rooms/{created['roomId']}").json()
    assert room["notice"] == "Abonelik sona erdi; oda salt okunur."
    login(client, EXPERT_EMAIL)
    assert client.get("/experts/me/clients").json()["clients"] == []


def _scheduled_app(settings: Settings, clock: FixedClock, interval: float) -> FastAPI:
    tuned = settings.model_copy(update={"expiry_interval_seconds": interval})
    return create_app(tuned, clock=clock, food_recognizer=MockFoodRecognizer())


def test_v30_zamanlayici_suresi_dolani_expired_yapar_ve_kapanista_durur(
    settings: Settings, db_session: Session, fixed_clock: FixedClock
) -> None:
    """V-30: zamanlayıcı istek olmadan EXPIRED yapar; uygulama kapanınca görev iptal edilir."""
    expert = approved_expert(db_session)
    add_subscription(db_session, make_user(db_session, "z@ornek.com"), expert)
    fixed_clock.advance(timedelta(days=30))
    app = _scheduled_app(settings, fixed_clock, 0.05)
    with TestClient(app):
        task = app.state.expiry_task
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if subscription_rows(db_session)[0].status == SubscriptionStatus.EXPIRED:
                break
            time.sleep(0.05)
        assert subscription_rows(db_session)[0].status == SubscriptionStatus.EXPIRED
        assert not task.done()
    assert task.cancelled()
    app.state.engine.dispose()


def test_v30_zamanlayici_hatasi_donguyu_durdurmaz(
    settings: Settings, fixed_clock: FixedClock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """V-30, NFR-09: bir çalışmanın hatası log'a yazılır, zamanlayıcı çalışmaya devam eder."""
    import fitdenge.main as main

    calls: list[int] = []

    def failing(*args: object) -> int:
        calls.append(1)
        raise RuntimeError("benzetilmiş zamanlayıcı hatası")

    monkeypatch.setattr(main, "run_expiry", failing)
    app = _scheduled_app(settings, fixed_clock, 0.02)
    with TestClient(app):
        deadline = time.monotonic() + 5
        while len(calls) < 2 and time.monotonic() < deadline:
            time.sleep(0.02)
        assert len(calls) >= 2 and not app.state.expiry_task.done()
    app.state.engine.dispose()


def test_v30_aralik_sifirsa_zamanlayici_baslamaz(
    settings: Settings, fixed_clock: FixedClock
) -> None:
    app = _scheduled_app(settings, fixed_clock, 0)
    with TestClient(app):
        assert app.state.expiry_task is None
    app.state.engine.dispose()
    assert asyncio  # asyncio görevleri yalnızca uygulama döngüsünde oluşur


# --------------------------------------------------------------------------- V-31
@pytest.fixture
def room(client: TestClient, db_session: Session) -> dict:  # type: ignore[type-arg]
    expert = approved_expert(db_session)
    login_client(client, db_session)
    return subscribe(client, expert.id).json()


def test_v31_oda_ozeti_danisan_ve_uzman_gorur(
    client: TestClient,
    room: dict,  # type: ignore[type-arg]
) -> None:
    """V-31, V-41: ACTIVE abonelikte özet, uyarı yok; uzman da aynı odayı görür."""
    body = client.get(f"/rooms/{room['roomId']}").json()
    assert body["id"] == room["roomId"]
    assert body["subscription"]["status"] == "ACTIVE"
    assert body["subscription"]["client"]["fullName"] == "Test Kişi"
    assert body["notice"] is None  # V-41: ACTIVE odada uyarı yok (M5 notu M6 ile kalktı)
    client.cookies.clear()
    login(client, EXPERT_EMAIL)
    assert client.get(f"/rooms/{room['roomId']}").status_code == 200
    clients = client.get("/experts/me/clients").json()["clients"]
    assert [(c["fullName"], c["roomId"]) for c in clients] == [("Test Kişi", room["roomId"])]


@pytest.mark.parametrize("who", ["baska_danisan", "baska_uzman", "admin"])
def test_v31_ac095_taraf_olmayan_odayi_goremez_403(
    client: TestClient,
    db_session: Session,
    room: dict,  # type: ignore[type-arg]
    who: str,
) -> None:
    """V-31, NFR-05, AC-09.5 ile tutarlı: aboneliğin tarafı olmayan herkes 403."""
    if who == "baska_danisan":
        login_client(client, db_session, "baska@ornek.com")
    elif who == "baska_uzman":
        approved_expert(db_session, "baska-uzman@ornek.com", full_name="Başka")
        client.cookies.clear()
        login(client, "baska-uzman@ornek.com")
    else:
        login_admin(client, db_session)
    response = client.get(f"/rooms/{room['roomId']}")
    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"


def test_v31_olmayan_oda_404_oturumsuz_401(
    client: TestClient,
    room: dict,  # type: ignore[type-arg]
) -> None:
    assert client.get("/rooms/9999").status_code == 404
    client.cookies.clear()
    assert client.get(f"/rooms/{room['roomId']}").status_code == 401


# --------------------------------------------------------------------------- V-32
@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("GET", "/experts", None),
        ("GET", "/experts/1", None),
        ("POST", "/subscriptions", {"expertId": 1}),
        ("GET", "/me/subscriptions", None),
        ("POST", "/subscriptions/1/cancel", None),
    ],
)
@pytest.mark.parametrize("role", ["uzman", "admin"])
def test_v32_uzman_ve_admin_abonelik_islemlerine_403(
    client: TestClient,
    db_session: Session,
    method: str,
    path: str,
    body: dict | None,  # type: ignore[type-arg]
    role: str,
) -> None:
    """V-32 (SRS 2.2, UC-04 aktörü): uzman listesi ve abonelik yalnızca danışana; abonelik yok."""
    approved_expert(db_session)
    if role == "uzman":
        login(client, EXPERT_EMAIL)
    else:
        login_admin(client, db_session)
    response = client.request(method, path, json=body)
    assert response.status_code == 403
    assert subscription_rows(db_session) == []


def test_danisanlarim_yalnizca_active_aboneler(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    """Danışanlarım (M4 API, M5): ACTIVE aboneler; iptal edilen listeden çıkar."""
    expert = approved_expert(db_session)
    active_client = make_user(db_session, "aktif@ornek.com")
    add_subscription(db_session, active_client, expert, started_at=T0 - timedelta(days=1))
    add_subscription(db_session, make_user(db_session, "iptal@ornek.com"), expert, "CANCELLED")
    login(client, EXPERT_EMAIL)
    clients = client.get("/experts/me/clients").json()["clients"]
    assert [c["clientId"] for c in clients] == [active_client.id]
    assert clients[0]["startedAt"] == "2026-12-07T10:00:00+03:00"
    assert clients[0]["endsAt"] == "2027-01-06T10:00:00+03:00"
