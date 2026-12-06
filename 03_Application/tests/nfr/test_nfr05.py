"""NFR-05 yetkisiz erişim – TC-N-08, TC-N-09, TC-N-10, TC-N-11, TC-N-12, TC-N-17 (Test_Design §7);
FR-01, FR-02, FR-03, FR-04, FR-05, FR-09, FR-10, FR-11, FR-12, V-04, V-07, V-32.

TC-N-08/09: oturumsuz (veya çıkış yapılmış oturumla) istek; M1 (``/me``), M2 (``/meal-items``,
``/foods``, ``/food-recognition``), M3 (``/water-goal``, ``/water-logs``, ``/workouts``,
``/energy-balance``) ve M4 (``/me/application``, ``/expert-applications``, ``/me/monthly-fee``,
``/experts/me/clients``, ``/admin/applications``) ve M5 (``/experts``, ``/subscriptions``,
``/me/subscriptions``, ``/rooms``) uç noktaları. TC-N-08 kısmi – kalan kısım M7: ``/posts``
kendi modülüyle ``PROTECTED`` listesine eklenecektir.
TC-N-12: öğün (meal-item), egzersiz (workout) ve su (water-log) kayıtları.
TC-N-10, TC-N-11 (M4): kullanıcı rolüyle başvuru onayı ve uzman rolüyle başvuru listesi 403.
TC-N-13..TC-N-16 diğer modüllerin uç noktalarına aittir.
TC-N-17: profil uç noktası yalnızca ``/me``'dir (SRS 5.2); ID manipülasyonu gövdeye başka
kullanıcının ``id``'si eklenerek denenir.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.models import MealItem, User, WaterLog, Workout
from fitdenge.services.auth import SESSION_COOKIE
from tests.factories import (
    add_meal,
    add_water,
    add_workout,
    login,
    make_user,
    register,
    session_count,
)

pytestmark = pytest.mark.nfr

UNAUTHORIZED = {
    "code": "UNAUTHORIZED",
    "message": "Bu işlem için giriş yapmalısınız.",
    "fieldErrors": {},
}

FORBIDDEN = {
    "code": "FORBIDDEN",
    "message": "Bu işlem için yetkiniz yok.",
    "fieldErrors": {},
}

# (yöntem, adres, gövde) – M1'in oturum gerektiren uç noktaları.
M1_PROTECTED = [
    ("GET", "/me", None),
    ("PUT", "/me", {"heightCm": 180, "weightKg": 80}),
    ("POST", "/auth/logout", None),
]
# M2 Kalori hesaplama (FR-03, FR-04, FR-05).
M2_PROTECTED = [
    ("GET", "/meal-items", None),
    ("POST", "/meal-items", {"foodId": 1, "quantityG": 200, "mealType": "LUNCH"}),
    ("GET", "/meal-items/1", None),
    ("PUT", "/meal-items/1", {"quantityG": 100}),
    ("DELETE", "/meal-items/1", None),
    ("GET", "/foods?q=pil", None),
    ("GET", "/foods/1/nutrition?quantityG=200", None),
    ("POST", "/food-recognition", None),
]
# M3 Su, egzersiz ve enerji dengesi (FR-06, FR-07, FR-08).
M3_PROTECTED = [
    ("GET", "/water-goal", None),
    ("PUT", "/water-goal", {"dailyGoalMl": 2000}),
    ("GET", "/water-logs", None),
    ("POST", "/water-logs", {}),
    ("GET", "/water-logs/1", None),
    ("DELETE", "/water-logs/1", None),
    ("GET", "/workouts", None),
    ("GET", "/workouts/estimate?workoutType=RUNNING&durationMin=30", None),
    ("POST", "/workouts", {"workoutType": "RUNNING", "durationMin": 30}),
    ("GET", "/workouts/1", None),
    ("PUT", "/workouts/1", {"workoutType": "RUNNING", "durationMin": 30}),
    ("DELETE", "/workouts/1", None),
    ("GET", "/energy-balance", None),
]
# M4 Uzman doğrulama (FR-09, FR-10, V-25, V-26).
M4_PROTECTED = [
    ("GET", "/me/application", None),
    ("POST", "/expert-applications", None),
    ("PUT", "/me/monthly-fee", {"monthlyFee": "500"}),
    ("GET", "/experts/me/clients", None),
    ("GET", "/admin/applications", None),
    ("GET", "/admin/applications/1/documents/1", None),
    ("POST", "/admin/applications/1/approve", None),
    ("POST", "/admin/applications/1/reject", {"reason": "Belge okunaklı değil."}),
]
# M5 Uzman listesi ve abonelik (FR-11, FR-12, V-31, V-32).
M5_PROTECTED = [
    ("GET", "/experts", None),
    ("GET", "/experts?type=COACH", None),
    ("GET", "/experts/1", None),
    ("POST", "/subscriptions", {"expertId": 1}),
    ("GET", "/me/subscriptions", None),
    ("POST", "/subscriptions/1/cancel", None),
    ("GET", "/rooms/1", None),
]
PROTECTED = M1_PROTECTED + M2_PROTECTED + M3_PROTECTED + M4_PROTECTED + M5_PROTECTED


@pytest.mark.parametrize(("method", "path", "body"), PROTECTED)
def test_tc_n_08_oturumsuz_istek_get_me_meal(
    client: TestClient, method: str, path: str, body: dict | None
) -> None:
    response = client.request(method, path, json=body)
    assert response.status_code == 401
    assert response.json() == UNAUTHORIZED


@pytest.mark.parametrize(("method", "path", "body"), PROTECTED)
def test_tc_n_09_cikis_yapilmis_oturumun_token_iyla(
    client: TestClient, db_session: Session, method: str, path: str, body: dict | None
) -> None:
    token = register(client).cookies[SESSION_COOKIE]
    assert client.post("/auth/logout").status_code == 204
    assert session_count(db_session) == 0
    # Çıkıştan önce alınan token yeniden gönderilir.
    client.cookies.set(SESSION_COOKIE, token)
    response = client.request(method, path, json=body)
    assert response.status_code == 401
    assert response.json() == UNAUTHORIZED


def _profile(db_session: Session, email: str) -> tuple[int | None, str]:
    db_session.expire_all()
    user = db_session.scalars(select(User).where(User.email == email)).one()
    return user.height_cm, str(user.weight_kg)


def test_tc_n_17_kullanici_baskasinin_profilini_put_me(
    client: TestClient, db_session: Session
) -> None:
    """Profil yalnızca /me üzerinden, oturum sahibine ait olarak güncellenir; gövdeye başka
    kullanıcının id'si eklenirse istek 400 ile reddedilir (V-07) ve diğer kullanıcının verisi
    değişmez."""
    other = make_user(db_session, "ali@ornek.com")
    before_other = _profile(db_session, "ali@ornek.com")
    register(client)  # Oturum: ayse@ornek.com
    response = client.put("/me", json={"id": other.id, "heightCm": 190, "weightKg": 90})
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert set(response.json()["fieldErrors"]) == {"id"}
    assert _profile(db_session, "ali@ornek.com") == before_other
    assert _profile(db_session, "ayse@ornek.com") == (175, "70.0")
    # ID alan bir profil uç noktası yoktur.
    for path in (f"/users/{other.id}", f"/me/{other.id}", f"/profile/{other.id}"):
        assert client.put(path, json={"heightCm": 190, "weightKg": 90}).status_code == 404
    assert _profile(db_session, "ali@ornek.com") == before_other
    # Geçerli istek yalnızca oturum sahibinin profilini değiştirir.
    assert client.put("/me", json={"heightCm": 190, "weightKg": 90}).status_code == 200
    assert _profile(db_session, "ayse@ornek.com") == (190, "90.0")
    assert _profile(db_session, "ali@ornek.com") == before_other


def _meal(db_session: Session, item_id: int) -> tuple[int, str]:
    db_session.expire_all()
    item = db_session.get_one(MealItem, item_id)
    return item.quantity_g, str(item.kcal)


def test_tc_n_12_kullanici_a_kullanici_b_nin(
    client: TestClient, db_session: Session, foods: None, mets: None
) -> None:
    """Kullanıcı A, kullanıcı B'nin öğün, egzersiz ve su kaydını okur / düzenler / siler → 403;
    veri değişmez."""
    make_user(db_session, "ali@ornek.com")
    assert login(client, "ali@ornek.com").status_code == 200
    b_item = add_meal(client, db_session).json()["id"]  # B = ali@ornek.com
    b_workout = add_workout(client).json()["id"]
    b_water = add_water(client).json()["id"]
    assert client.post("/auth/logout").status_code == 204
    register(client)  # A = ayse@ornek.com
    forbidden = {"code": "FORBIDDEN", "message": "Bu işlem için yetkiniz yok.", "fieldErrors": {}}
    for response in (
        client.get(f"/meal-items/{b_item}"),
        client.put(f"/meal-items/{b_item}", json={"quantityG": 1}),
        client.delete(f"/meal-items/{b_item}"),
        client.get(f"/workouts/{b_workout}"),
        client.put(f"/workouts/{b_workout}", json={"workoutType": "WALKING", "durationMin": 1}),
        client.delete(f"/workouts/{b_workout}"),
        client.get(
            "/workouts/estimate",
            params={"workoutType": "RUNNING", "durationMin": 30, "workoutId": b_workout},
        ),
        client.get(f"/water-logs/{b_water}"),
        client.delete(f"/water-logs/{b_water}"),
    ):
        assert response.status_code == 403
        assert response.json() == forbidden
    assert _meal(db_session, b_item) == (200, "260.0")
    # A'nın günlük listesinde B'nin kaydı görünmez.
    assert client.get("/meal-items").json()["totals"]["kcal"] == "0.0"
    db_session.expire_all()
    workout = db_session.get_one(Workout, b_workout)
    assert (workout.workout_type.value, workout.duration_min, workout.burned_kcal) == (
        "RUNNING",
        30,
        260,  # make_user: 65 kg → 8.0 × 65 × 0.5
    )
    assert db_session.get_one(WaterLog, b_water).amount_ml == 250
    assert client.get("/workouts").json()["burnedKcal"] == 0
    assert client.get("/water-logs").json()["consumedMl"] == 0


# --- M4 (FR-10): rol yetkisi --------------------------------------------------------------
def test_tc_n_10_kullanici_rolu_ile_post_admin_applications_id_approve(
    client: TestClient, db_session: Session
) -> None:
    """AC-07.3: kullanıcı rolüyle onay API'si 403; başvuru durumu değişmez."""
    from fitdenge.models import ApplicationStatus, UserRole
    from tests.factories import add_application, latest_application

    expert = make_user(db_session, "uzman@ornek.com", role=UserRole.DIETITIAN)
    application = add_application(db_session, expert, ApplicationStatus.PENDING)
    register(client)
    for action, body in (("approve", None), ("reject", {"reason": "Belge okunaklı değil."})):
        response = client.post(f"/admin/applications/{application.id}/{action}", json=body)
        assert response.status_code == 403
        assert response.json() == FORBIDDEN
    assert latest_application(db_session).status == ApplicationStatus.PENDING


@pytest.mark.parametrize("role", ["DIETITIAN", "COACH"])
@pytest.mark.parametrize("approved", [False, True])
def test_tc_n_11_uzman_rolu_ile_get_admin_applications(
    client: TestClient, db_session: Session, role: str, approved: bool
) -> None:
    """Uzman (onaylı olsa da) başvuru listesini ve belgeleri göremez: 403."""
    from fitdenge.models import ApplicationStatus, UserRole
    from tests.factories import add_application

    expert = make_user(db_session, "uzman@ornek.com", role=UserRole(role))
    status = ApplicationStatus.APPROVED if approved else ApplicationStatus.PENDING
    application = add_application(db_session, expert, status)
    assert login(client, "uzman@ornek.com").status_code == 200
    assert client.get("/admin/applications").status_code == 403
    assert client.get(f"/admin/applications/{application.id}/documents/1").status_code == 403
