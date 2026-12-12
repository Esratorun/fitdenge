"""NFR-05 yetkisiz erişim – TC-N-08..TC-N-17 (Test_Design §7); FR-01..FR-05, FR-09..FR-17,
BR-02, V-04, V-07, V-32, V-41, V-46, V-48.

TC-N-08/09: oturumsuz (veya çıkış yapılmış oturumla) istek; M1 (``/me``), M2 (``/meal-items``,
``/foods``, ``/food-recognition``), M3 (``/water-goal``, ``/water-logs``, ``/workouts``,
``/energy-balance``) ve M4 (``/me/application``, ``/expert-applications``, ``/me/monthly-fee``,
``/experts/me/clients``, ``/admin/applications``) ve M5 (``/experts``, ``/subscriptions``,
``/me/subscriptions``, ``/rooms``) ve M6 (``/rooms/{id}/messages``, ``/rooms/{id}/program``,
``/program-items/{id}/status``, ``/rooms/{id}/client-logs``, ``/rooms/{id}/daily-summary``)
ve M7 (``/posts``, ``/posts/{id}``, ``/posts/{id}/image``, ``/posts/{id}/like``,
``/posts/{id}/comments``, ``/users/{id}/follow``) ve FR-20 (``/admin/users``) uç noktaları.
TC-N-12: öğün (meal-item), egzersiz (workout) ve su (water-log) kayıtları.
TC-N-10, TC-N-11 (M4): kullanıcı rolüyle başvuru onayı ve uzman rolüyle başvuru listesi 403.
TC-N-13, TC-N-14, TC-N-15 (M6): odanın tarafı olmayan kullanıcı odayı okuyamaz / yazamaz;
danışan başka odanın programını okuyamaz; danışan program atayamaz.
TC-N-16 (M7): kullanıcı başkasının gönderisini silemez (403, V-48: hiçbir şey silinmez).
TC-N-26 (FR-20): Danışan, Diyetisyen ve Spor Koçu rolleri admin kullanıcı yönetimi uç noktalarında
403 alır; hiçbir hesap oluşmaz, değişmez, pasife alınmaz.
TC-N-27 (FR-20, V-50): pasif hesapla giriş AC-01.4 ile aynı 401'i alır ve aynı bcrypt doğrulama
yolundan geçer (hesabın varlığı yanıt veya süre farkıyla ele verilmez).
TC-N-28 (FR-21, CR-01): veri indirme oturumsuz 401, Kullanıcı dışı roller (Diyetisyen, Spor Koçu,
Admin) 403; yanıtta CSV yok; uç noktada kullanıcı kimliği parametresi yoktur (V-56).
TC-N-08 kapsamına FR-21 (``/me/data-export``) eklendi.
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
# M6 Özel oda (FR-13..FR-16, V-35..V-41).
M6_PROTECTED = [
    ("GET", "/rooms/1/messages?after=0", None),
    ("POST", "/rooms/1/messages", {"body": "Merhaba"}),
    ("GET", "/rooms/1/program", None),
    ("PUT", "/rooms/1/program", {"startDate": "2026-12-08", "endDate": "2026-12-08", "days": []}),
    ("PUT", "/program-items/1/status", {"status": "COMPLETED"}),
    ("GET", "/rooms/1/client-logs?date=2026-12-08", None),
    ("POST", "/rooms/1/daily-summary", {}),
]
# M7 Topluluk (FR-17, FR-18, FR-19, V-43..V-48).
M7_PROTECTED = [
    ("GET", "/posts", None),
    ("GET", "/posts?filter=following&before=10", None),
    ("POST", "/posts", {"body": "Merhaba"}),
    ("DELETE", "/posts/1", None),
    ("GET", "/posts/1/image", None),
    ("POST", "/posts/1/like", None),
    ("DELETE", "/posts/1/like", None),
    ("POST", "/posts/1/comments", {"body": "Harika"}),
    ("POST", "/users/1/follow", None),
    ("DELETE", "/users/1/follow", None),
]
# FR-20: admin kullanıcı yönetimi (V-49, V-50).
FR20_PROTECTED = [
    ("GET", "/admin/users", None),
    ("GET", "/admin/users?q=a&role=USER&status=ACTIVE&before=10", None),
    ("GET", "/admin/users/1", None),
    ("POST", "/admin/users", {"fullName": "A"}),
    ("PUT", "/admin/users/1", {"fullName": "A"}),
    ("PUT", "/admin/users/1/password", {"password": "Yeni2026sifre"}),
    ("DELETE", "/admin/users/1", None),
]
# FR-21 (CR-01): verilerimi indir (V-56).
FR21_PROTECTED = [
    ("GET", "/me/data-export", None),
    ("GET", "/me/data-export?startDate=2026-12-01&endDate=2026-12-08", None),
]
PROTECTED = (
    M1_PROTECTED
    + M2_PROTECTED
    + M3_PROTECTED
    + M4_PROTECTED
    + M5_PROTECTED
    + M6_PROTECTED
    + M7_PROTECTED
    + FR20_PROTECTED
    + FR21_PROTECTED
)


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


# --- M6 (FR-13, FR-14): oda erişimi -----------------------------------------------------
def test_tc_n_13_aboneligin_tarafi_olmayan_kullanici_odan(
    client: TestClient, db_session: Session
) -> None:
    """Aboneliğin tarafı olmayan kullanıcı odanın mesajlarını okuyamaz / yazamaz → 403;
    mesaj oluşmaz ve gövdede oda içeriği yok."""
    from tests.factories import CLIENT_EMAIL, login_as, room_rows, room_setup

    room = room_setup(db_session)
    login_as(client, CLIENT_EMAIL)
    assert client.post(f"/rooms/{room.room_id}/messages", json={"body": "Gizli"}).is_success
    make_user(db_session, "yabanci@ornek.com")
    login_as(client, "yabanci@ornek.com")
    before = room_rows(db_session)
    for response in (
        client.get(f"/rooms/{room.room_id}"),
        client.get(f"/rooms/{room.room_id}/messages"),
        client.post(f"/rooms/{room.room_id}/messages", json={"body": "Merhaba"}),
        client.post(f"/rooms/{room.room_id}/daily-summary", json={}),
    ):
        assert (response.status_code, response.json()) == (403, FORBIDDEN)
        assert "Gizli" not in response.text
    assert room_rows(db_session) == before


def test_tc_n_14_danisan_baska_bir_danisanin_odasinin(
    client: TestClient, db_session: Session
) -> None:
    """Danışan, başka bir danışanın odasının programını okuyamaz / işaretleyemez → 403."""
    from tests.conftest import T0
    from tests.factories import (
        EXPERT_EMAIL,
        item_ids,
        item_statuses,
        login_as,
        program_body,
        put_program,
        room_setup,
    )

    room = room_setup(db_session)
    login_as(client, EXPERT_EMAIL)
    put_program(client, room.room_id, program_body(T0.date(), T0.date()))
    [item_id, *_] = item_ids(client, room.room_id, T0.date())
    make_user(db_session, "diger.danisan@ornek.com")
    login_as(client, "diger.danisan@ornek.com")
    before = item_statuses(db_session)
    program = client.get(f"/rooms/{room.room_id}/program")
    assert (program.status_code, program.json()) == (403, FORBIDDEN)
    marked = client.put(f"/program-items/{item_id}/status", json={"status": "COMPLETED"})
    assert (marked.status_code, marked.json()) == (403, FORBIDDEN)
    assert item_statuses(db_session) == before


def test_tc_n_15_danisan_roluyle_put_rooms_id(client: TestClient, db_session: Session) -> None:
    """BR-02, FR-14: odanın danışanı ``PUT /rooms/{id}/program`` → 403; program oluşmaz."""
    from tests.conftest import T0
    from tests.factories import (
        CLIENT_EMAIL,
        login_as,
        program_body,
        put_program,
        room_rows,
        room_setup,
    )

    room = room_setup(db_session)
    login_as(client, CLIENT_EMAIL)
    response = put_program(client, room.room_id, program_body(T0.date(), T0.date()))
    assert (response.status_code, response.json()) == (403, FORBIDDEN)
    assert room_rows(db_session)["programs"] == 0


def test_tc_n_16_kullanici_baskasinin_gonderisini_siler(
    client: TestClient, db_session: Session
) -> None:
    """NFR-05, FR-17, UC-06 3c, V-48: 403; gönderi, beğeni ve yorum yerinde kalır."""
    from tests.factories import community_rows, login_as, share

    make_user(db_session, "yazar@ornek.com")
    make_user(db_session, "diger@ornek.com")
    login_as(client, "yazar@ornek.com")
    post_id = share(client).json()["id"]
    client.post(f"/posts/{post_id}/like")
    client.post(f"/posts/{post_id}/comments", json={"body": "Kendi yorumum"})
    before = community_rows(db_session)
    login_as(client, "diger@ornek.com")
    response = client.delete(f"/posts/{post_id}")
    assert response.status_code == 403
    assert response.json() == {
        "code": "FORBIDDEN",
        "message": "Yalnızca kendi gönderinizi silebilirsiniz",
        "fieldErrors": {},
    }
    assert (
        community_rows(db_session)
        == before
        == {
            "posts": 1,
            "likes": 1,
            "comments": 1,
            "follows": 0,
        }
    )


# --- FR-20: admin kullanıcı yönetimi ----------------------------------------------------
@pytest.mark.parametrize("role", ["USER", "DIETITIAN", "COACH"])
def test_tc_n_26_admin_disi_roller_kullanici_yonetimi_403(
    client: TestClient, db_session: Session, role: str
) -> None:
    """FR-20, NFR-05: yönetilen üç rol de her uç noktada 403; hesap sayısı, hedefin adı, şifresi
    ve durumu değişmez."""
    from fitdenge.models import UserRole
    from tests.factories import registration, user_count

    target = make_user(db_session, "hedef@ornek.com")
    make_user(db_session, "istekci@ornek.com", role=UserRole(role))
    assert login(client, "istekci@ornek.com").status_code == 200
    before = (user_count(db_session), target.full_name, target.password_hash)
    requests = [
        ("GET", "/admin/users", None),
        ("GET", f"/admin/users/{target.id}", None),
        ("POST", "/admin/users", registration(email="yeni@ornek.com")),
        ("PUT", f"/admin/users/{target.id}", {"fullName": "Değişti"}),
        ("PUT", f"/admin/users/{target.id}/password", {"password": "Yeni2026sifre"}),
        ("DELETE", f"/admin/users/{target.id}", None),
    ]
    for method, path, body in requests:
        response = client.request(method, path, json=body)
        assert response.status_code == 403, (method, path)
        assert response.json() == FORBIDDEN
    db_session.expire_all()
    changed = db_session.get(User, target.id)
    assert (user_count(db_session), changed.full_name, changed.password_hash) == before
    assert changed.is_active is True


def test_tc_n_27_pasif_hesap_girisi_ayni_401_ve_ayni_dogrulama_yolu(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FR-20, V-50, AC-01.4: pasif hesap doğru şifreyle de 401 "E-posta veya şifre hatalı" alır;
    yanıt yanlış şifre ve kayıtsız e-postayla birebir aynıdır; üçünde de bcrypt doğrulaması bir
    kez çalışır (süre farkı yaratan kısa yol yok); oturum açılmaz."""
    from fitdenge.services import auth

    passive = make_user(db_session, "pasif@ornek.com")
    passive.is_active = False
    db_session.commit()
    make_user(db_session, "aktif@ornek.com")
    calls: list[str] = []
    real = auth.verify_password
    monkeypatch.setattr(auth, "verify_password", lambda pw, h: calls.append(pw) or real(pw, h))
    cases = [
        ("pasif@ornek.com", "Denge2026"),
        ("aktif@ornek.com", "Yanlis2026"),
        ("kayitsiz@ornek.com", "Denge2026"),
    ]
    bodies = []
    for email, password in cases:
        response = login(client, email, password)
        assert response.status_code == 401
        assert SESSION_COOKIE not in response.cookies
        bodies.append(response.json())
    assert (
        bodies
        == [
            {
                "code": "INVALID_CREDENTIALS",
                "message": "E-posta veya şifre hatalı",
                "fieldErrors": {},
            }
        ]
        * 3
    )
    assert len(calls) == 3
    assert session_count(db_session) == 0


# --- FR-21 (CR-01): verilerimi indir -------------------------------------------------------
def test_tc_n_28_veri_indirme_oturumsuz_401(client: TestClient, db_session: Session) -> None:
    """FR-21, NFR-05: oturumsuz ve çıkış yapılmış oturumla istek 401; gövde CSV değil."""
    response = client.get("/me/data-export")
    assert (response.status_code, response.json()) == (401, UNAUTHORIZED)
    make_user(db_session, "danisan@ornek.com")
    assert login(client, "danisan@ornek.com").status_code == 200
    assert client.post("/auth/logout").status_code == 204
    response = client.get("/me/data-export")
    assert (response.status_code, response.json()) == (401, UNAUTHORIZED)
    assert "text/csv" not in response.headers["content-type"]


@pytest.mark.parametrize("role", ["DIETITIAN", "COACH", "ADMIN"])
def test_tc_n_28_kullanici_disi_roller_403(
    client: TestClient, db_session: Session, role: str
) -> None:
    """FR-21, NFR-05: yalnızca Kullanıcı (danışan) kendi verisini indirir; uzman ve admin 403 alır,
    danışanın kaydı olsa ve kimliği sorguya eklense bile CSV dönmez."""
    from fitdenge.models import UserRole

    owner = make_user(db_session, "danisan@ornek.com")
    assert login(client, "danisan@ornek.com").status_code == 200
    assert add_water(client).status_code == 201
    client.cookies.clear()
    make_user(db_session, "istekci@ornek.com", role=UserRole(role))
    assert login(client, "istekci@ornek.com").status_code == 200
    for path in ("/me/data-export", f"/me/data-export?userId={owner.id}"):
        response = client.get(path)
        assert (response.status_code, response.json()) == (403, FORBIDDEN), path
        assert "text/csv" not in response.headers["content-type"]
