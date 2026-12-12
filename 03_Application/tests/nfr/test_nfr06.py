"""NFR-06 API'ye doğrudan istek – TC-N-18 (Test_Design §7).

M1 (kayıt, giriş, profil), M2 (besin arama, hesap önizlemesi, öğün kaydı, fotoğraf tanıma) ve
M3 (su hedefi, su kaydı, egzersiz, kalori önerisi, enerji dengesi) ve M4 (uzman kaydı,
yeniden başvuru, aylık ücret, onay/ret), M5 (uzman listesi, abone olma, iptal, oda) ve M6
(mesaj, program, madde işareti, danışan kayıtları, günlük özet) uç noktaları için tür hatası,
eksik alan, fazladan alan ve bozuk JSON; her biri R-400 ({code, message, fieldErrors}), hiçbiri
500 değil ve kayıt oluşmaz. M7 (``M7_CASES``): gönderi, akış sorgusu, yorum, beğeni ve takip
(gövdesiz uç noktalarda yol parametresi türü).
TC-N-29 (FR-21, CR-01, V-59): indirilen CSV'de formül gibi başlayan metin hücreleri kaçışlanır
(CSV injection).
"""

from datetime import timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy.orm import Session

from fitdenge.core.clock import FixedClock
from tests.factories import (
    meal_item_count,
    registration,
    user_count,
    water_log_count,
    workout_count,
)

pytestmark = pytest.mark.nfr

_MISSING_PASSWORD = {k: v for k, v in registration().items() if k != "password"}
_BROKEN = b'{"email": "ayse@ornek.com",'


def _meal(**changes: Any) -> dict[str, Any]:
    return {"foodId": 1, "quantityG": 200, "mealType": "LUNCH", **changes}


def _workout(**changes: Any) -> dict[str, Any]:
    return {"workoutType": "RUNNING", "durationMin": 30, **changes}


_EST = "/workouts/estimate"

# (ad, yöntem, adres, gövde: dict = JSON, bytes = ham gövde, beklenen alan)
CASES: list[tuple[str, str, str, Any, str]] = [
    ("kayit_sayi_yerine_metin", "POST", "/auth/register", registration(heightCm="abc"), "heightCm"),
    ("kayit_metin_yerine_sayi", "POST", "/auth/register", registration(fullName=123), "fullName"),
    (
        "kayit_tarih_bicimsiz",
        "POST",
        "/auth/register",
        registration(birthDate="01.01.2000"),
        "birthDate",
    ),
    ("kayit_kvkk_metin", "POST", "/auth/register", registration(kvkkConsent="evet"), "kvkkConsent"),
    ("kayit_eksik_alan", "POST", "/auth/register", _MISSING_PASSWORD, "password"),
    ("kayit_fazladan_alan", "POST", "/auth/register", registration(isAdmin=True), "isAdmin"),
    ("kayit_bozuk_json", "POST", "/auth/register", _BROKEN, "body"),
    ("kayit_nesne_degil", "POST", "/auth/register", [registration()], "body"),
    ("giris_eksik_alan", "POST", "/auth/login", {"email": "ayse@ornek.com"}, "password"),
    ("giris_fazladan_alan", "POST", "/auth/login", {"email": "a", "password": "b", "x": 1}, "x"),
    ("giris_metin_yerine_sayi", "POST", "/auth/login", {"email": 1, "password": "b"}, "email"),
    ("giris_bozuk_json", "POST", "/auth/login", _BROKEN, "body"),
    ("profil_sayi_yerine_metin", "PUT", "/me", {"heightCm": "abc", "weightKg": 70}, "heightCm"),
    ("profil_eksik_alan", "PUT", "/me", {"heightCm": 175}, "weightKg"),
    ("profil_fazladan_alan", "PUT", "/me", {"heightCm": 175, "weightKg": 70, "id": 2}, "id"),
    ("profil_bozuk_json", "PUT", "/me", _BROKEN, "body"),
    # M2 (FR-03, FR-04, FR-05)
    ("arama_kisa", "GET", "/foods?q=p", None, "q"),
    ("onizleme_miktar_metin", "GET", "/foods/1/nutrition?quantityG=abc", None, "quantityG"),
    ("onizleme_miktar_eksik", "GET", "/foods/1/nutrition", None, "quantityG"),
    ("ogun_miktar_metin", "POST", "/meal-items", _meal(quantityG="abc"), "quantityG"),
    ("ogun_miktar_ondalik", "POST", "/meal-items", _meal(quantityG=200.5), "quantityG"),
    ("ogun_besin_metin", "POST", "/meal-items", _meal(foodId="pilav"), "foodId"),
    ("ogun_tarih_bicimsiz", "POST", "/meal-items", _meal(entryDate="08.12.2026"), "entryDate"),
    ("ogun_ogun_gecersiz", "POST", "/meal-items", _meal(mealType="BRUNCH"), "mealType"),
    ("ogun_eksik_alan", "POST", "/meal-items", {"foodId": 1, "mealType": "LUNCH"}, "quantityG"),
    ("ogun_fazladan_alan", "POST", "/meal-items", _meal(kcal="9999"), "kcal"),
    ("ogun_bozuk_json", "POST", "/meal-items", _BROKEN, "body"),
    ("ogun_duzenle_fazladan", "PUT", "/meal-items/1", {"quantityG": 1, "foodId": 2}, "foodId"),
    ("ogun_duzenle_bozuk_json", "PUT", "/meal-items/1", _BROKEN, "body"),
    ("ogun_gun_bicimsiz", "GET", "/meal-items?date=abc", None, "date"),
    ("tanima_dosya_yok", "POST", "/food-recognition", None, "photo"),
    ("tanima_json_govde", "POST", "/food-recognition", {"photo": "abc"}, "photo"),
    # M3 (FR-06, FR-07, FR-08)
    ("su_hedef_metin", "PUT", "/water-goal", {"dailyGoalMl": "abc"}, "dailyGoalMl"),
    ("su_hedef_ondalik", "PUT", "/water-goal", {"dailyGoalMl": 2000.5}, "dailyGoalMl"),
    ("su_hedef_bool", "PUT", "/water-goal", {"dailyGoalMl": True}, "dailyGoalMl"),
    ("su_hedef_eksik", "PUT", "/water-goal", {"glassSizeMl": 250}, "dailyGoalMl"),
    (
        "su_bardak_metin",
        "PUT",
        "/water-goal",
        {"dailyGoalMl": 2000, "glassSizeMl": "x"},
        "glassSizeMl",
    ),
    ("su_hedef_fazladan", "PUT", "/water-goal", {"dailyGoalMl": 2000, "userId": 2}, "userId"),
    ("su_hedef_bozuk_json", "PUT", "/water-goal", _BROKEN, "body"),
    ("su_kayit_fazladan", "POST", "/water-logs", {"amountMl": 5000}, "amountMl"),
    ("su_kayit_tarih_bicimsiz", "POST", "/water-logs", {"entryDate": "08.12.2026"}, "entryDate"),
    ("su_kayit_bozuk_json", "POST", "/water-logs", _BROKEN, "body"),
    ("su_gun_bicimsiz", "GET", "/water-logs?date=abc", None, "date"),
    ("egz_sure_metin", "POST", "/workouts", _workout(durationMin="abc"), "durationMin"),
    ("egz_sure_ondalik", "POST", "/workouts", _workout(durationMin=30.5), "durationMin"),
    ("egz_tur_gecersiz", "POST", "/workouts", _workout(workoutType="YOGA"), "workoutType"),
    ("egz_kalori_metin", "POST", "/workouts", _workout(burnedKcal="abc"), "burnedKcal"),
    ("egz_eksik_alan", "POST", "/workouts", {"workoutType": "RUNNING"}, "durationMin"),
    ("egz_fazladan_alan", "POST", "/workouts", _workout(metAtEntry="99"), "metAtEntry"),
    ("egz_tarih_bicimsiz", "POST", "/workouts", _workout(entryDate="abc"), "entryDate"),
    ("egz_bozuk_json", "POST", "/workouts", _BROKEN, "body"),
    (
        "egz_duzenle_fazladan",
        "PUT",
        "/workouts/1",
        _workout(weightKgAtEntry="1"),
        "weightKgAtEntry",
    ),
    ("egz_gun_bicimsiz", "GET", "/workouts?date=abc", None, "date"),
    ("oneri_sure_metin", "GET", f"{_EST}?workoutType=RUNNING&durationMin=abc", None, "durationMin"),
    ("oneri_tur_eksik", "GET", f"{_EST}?durationMin=30", None, "workoutType"),
    (
        "oneri_kayit_metin",
        "GET",
        f"{_EST}?workoutType=RUNNING&durationMin=3&workoutId=x",
        None,
        "workoutId",
    ),
    ("enerji_gun_bicimsiz", "GET", "/energy-balance?date=abc", None, "date"),
]


def _send(client: TestClient, method: str, path: str, body: Any) -> Response:
    if isinstance(body, bytes):
        headers = {"content-type": "application/json"}
        return client.request(method, path, content=body, headers=headers)
    return client.request(method, path, json=body)


@pytest.mark.parametrize(
    ("method", "path", "body", "field"),
    [case[1:] for case in CASES],
    ids=[case[0] for case in CASES],
)
def test_tc_n_18_api_ye_dogrudan_istek_tum(
    client: TestClient, db_session: Session, method: str, path: str, body: Any, field: str
) -> None:
    if not path.startswith("/auth"):  # Oturum gerektiren uç noktalar: önce geçerli kayıt.
        assert client.post("/auth/register", json=registration()).status_code == 201
    users_before = user_count(db_session)
    meals_before = meal_item_count(db_session)
    tracking_before = (water_log_count(db_session), workout_count(db_session))
    response = _send(client, method, path, body)
    assert response.status_code == 400
    payload = response.json()
    assert set(payload) == {"code", "message", "fieldErrors"}
    assert payload["code"] == "VALIDATION_ERROR"
    assert field in payload["fieldErrors"]
    assert user_count(db_session) == users_before
    assert meal_item_count(db_session) == meals_before
    assert (water_log_count(db_session), workout_count(db_session)) == tracking_before


# --- M4 (FR-09, FR-10, V-25, V-26): uzman kaydı multipart, diğerleri JSON ----------------
def _expert_form(**changes: Any) -> dict[str, str]:
    from tests.factories import expert_registration

    return expert_registration(**changes)


_NO_BIO = {k: v for k, v in _expert_form().items() if k != "bio"}

# (ad, oturum: None/"uzman"/"reddedilen"/"admin", yöntem, adres, gövde, beklenen alan).
# Yeniden başvuru satırlarında aktör, BR-07'yi sağlayan reddedilmiş uzmandır (ret + 7 gün): PR #9
# notu 4'ten sonra bekleyen uzmanın isteği alan denetiminden önce 409 alır (BR-07).
#   gövde: ("form", alanlar) = multipart + 1 PDF; dict = JSON; bytes = bozuk JSON
M4_CASES: list[tuple[str, str | None, str, str, Any, str]] = [
    (
        "uzman_kayit_ucret_metin",
        None,
        "POST",
        "/auth/register",
        ("form", _expert_form(monthlyFee="yedi yüz")),
        "monthlyFee",
    ),
    (
        "uzman_kayit_ucret_virgul",
        None,
        "POST",
        "/auth/register",
        ("form", _expert_form(monthlyFee="750,50")),
        "monthlyFee",
    ),
    ("uzman_kayit_eksik_alan", None, "POST", "/auth/register", ("form", _NO_BIO), "bio"),
    (
        "uzman_kayit_fazladan_alan",
        None,
        "POST",
        "/auth/register",
        ("form", _expert_form(status="APPROVED")),
        "status",
    ),
    (
        "uzman_kayit_boy_metin",
        None,
        "POST",
        "/auth/register",
        ("form", _expert_form(heightCm="abc")),
        "heightCm",
    ),
    (
        "uzman_kayit_json_belgesiz",
        None,
        "POST",
        "/auth/register",
        {
            **registration(role="DIETITIAN"),
            "specialtyDescription": "a",
            "bio": "b" * 60,
            "monthlyFee": "750",
        },
        "documents",
    ),
    (
        "yeniden_basvuru_ucret_metin",
        "reddedilen",
        "POST",
        "/expert-applications",
        ("form", {"specialtyDescription": "a", "bio": "b" * 60, "monthlyFee": "x"}),
        "monthlyFee",
    ),
    (
        "yeniden_basvuru_fazladan",
        "reddedilen",
        "POST",
        "/expert-applications",
        (
            "form",
            {"specialtyDescription": "a", "bio": "b" * 60, "monthlyFee": "750", "userId": "2"},
        ),
        "userId",
    ),
    ("yeniden_basvuru_bozuk_json", "reddedilen", "POST", "/expert-applications", _BROKEN, "body"),
    ("ucret_metin", "uzman", "PUT", "/me/monthly-fee", {"monthlyFee": "abc"}, "monthlyFee"),
    ("ucret_eksik", "uzman", "PUT", "/me/monthly-fee", {}, "monthlyFee"),
    (
        "ucret_fazladan",
        "uzman",
        "PUT",
        "/me/monthly-fee",
        {"monthlyFee": "500", "userId": 2},
        "userId",
    ),
    ("ucret_bozuk_json", "uzman", "PUT", "/me/monthly-fee", _BROKEN, "body"),
    (
        "ret_gerekce_sayi",
        "admin",
        "POST",
        "/admin/applications/1/reject",
        {"reason": 123},
        "reason",
    ),
    (
        "ret_fazladan",
        "admin",
        "POST",
        "/admin/applications/1/reject",
        {"reason": "Belge okunaklı değil.", "status": "APPROVED"},
        "status",
    ),
    ("ret_bozuk_json", "admin", "POST", "/admin/applications/1/reject", _BROKEN, "body"),
    ("onay_id_metin", "admin", "POST", "/admin/applications/abc/approve", None, "application_id"),
    ("belge_id_metin", "admin", "GET", "/admin/applications/1/documents/x", None, "document_id"),
]


def _m4_send(client: TestClient, method: str, path: str, body: Any) -> Response:
    from tests.factories import pdf_document

    if isinstance(body, tuple):
        return client.request(method, path, data=body[1], files=[("documents", pdf_document())])
    return _send(client, method, path, body)


def _m4_session(
    client: TestClient, db_session: Session, who: str | None, clock: FixedClock
) -> None:
    from tests.factories import EXPERT_EMAIL, login, login_admin, register_expert

    if who is None:
        return
    assert register_expert(client).status_code == 201  # başvuru id 1 (PENDING)
    if who == "admin":
        login_admin(client, db_session)
    if who == "reddedilen":
        login_admin(client, db_session)
        reason = {"reason": "Belge okunaklı değil."}
        assert client.post("/admin/applications/1/reject", json=reason).status_code == 200
        clock.advance(timedelta(days=7))  # BR-07: ret + 7 gün
        client.cookies.clear()
        assert login(client, EXPERT_EMAIL).status_code == 200


@pytest.mark.parametrize(
    ("who", "method", "path", "body", "field"),
    [case[1:] for case in M4_CASES],
    ids=[case[0] for case in M4_CASES],
)
def test_tc_n_18_m4_uzman_girdileri(
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    who: str | None,
    method: str,
    path: str,
    body: Any,
    field: str,
) -> None:
    from fitdenge.models import ApplicationStatus
    from tests.factories import application_count, document_count

    _m4_session(client, db_session, who, fixed_clock)
    before = (user_count(db_session), application_count(db_session), document_count(db_session))
    response = _m4_send(client, method, path, body)
    assert response.status_code == 400
    payload = response.json()
    assert set(payload) == {"code", "message", "fieldErrors"}
    assert payload["code"] == "VALIDATION_ERROR"
    assert field in payload["fieldErrors"]
    after = (user_count(db_session), application_count(db_session), document_count(db_session))
    assert after == before
    if who is not None:
        from tests.factories import latest_application

        expected = ApplicationStatus.REJECTED if who == "reddedilen" else ApplicationStatus.PENDING
        assert latest_application(db_session).status == expected


# M5 (FR-11, FR-12, V-15, V-31): uzman türü filtresi, abone olma ve iptal girdileri.
M5_CASES: list[tuple[str, str, str, Any, str]] = [
    ("uzman_turu_tanimsiz", "GET", "/experts?type=ADMIN", None, "type"),
    ("uzman_turu_kucuk_harf", "GET", "/experts?type=dietitian", None, "type"),
    ("uzman_kimligi_metin", "GET", "/experts/bir", None, "expert_id"),
    ("abonelik_uzman_metin", "POST", "/subscriptions", {"expertId": "bir"}, "expertId"),
    ("abonelik_uzman_ondalik", "POST", "/subscriptions", {"expertId": 1.5}, "expertId"),
    ("abonelik_uzman_eksik", "POST", "/subscriptions", {}, "expertId"),
    ("abonelik_fazladan_alan", "POST", "/subscriptions", {"expertId": 1, "fee": 1}, "fee"),
    ("abonelik_govde_dizi", "POST", "/subscriptions", [1], "body"),
    ("iptal_kimligi_metin", "POST", "/subscriptions/bir/cancel", None, "subscription_id"),
    ("oda_kimligi_metin", "GET", "/rooms/bir", None, "room_id"),
]


@pytest.mark.parametrize(
    ("method", "path", "body", "field"),
    [case[1:] for case in M5_CASES],
    ids=[case[0] for case in M5_CASES],
)
def test_tc_n_18_m5_abonelik_girdileri(
    client: TestClient,
    db_session: Session,
    method: str,
    path: str,
    body: Any,
    field: str,
) -> None:
    """TC-N-18 (M5): tür hatası 400 + alan hatası; abonelik ve oda oluşmaz (NFR-06)."""
    from tests.factories import approved_expert, login_client, room_count, subscription_rows

    approved_expert(db_session)
    login_client(client, db_session)
    response = _send(client, method, path, body)
    assert response.status_code == 400
    payload = response.json()
    assert set(payload) == {"code", "message", "fieldErrors"}
    assert payload["code"] == "VALIDATION_ERROR"
    assert field in payload["fieldErrors"]
    assert (subscription_rows(db_session), room_count(db_session)) == ([], 0)


# --- M6 Özel oda (FR-13..FR-16, V-35..V-41) ------------------------------------------------
_PROGRAM = {"startDate": "2026-12-08", "endDate": "2026-12-08", "days": []}
M6_CASES = [
    ("oda_kimligi_metin_mesaj", "GET", "/rooms/bir/messages", None, "room_id"),
    ("after_metin", "GET", "/rooms/{room}/messages?after=son", None, "after"),
    ("after_negatif", "GET", "/rooms/{room}/messages?after=-1", None, "after"),
    ("mesaj_eksik", "POST", "/rooms/{room}/messages", {}, "body"),
    ("mesaj_sayi", "POST", "/rooms/{room}/messages", {"body": 5}, "body"),
    ("mesaj_null", "POST", "/rooms/{room}/messages", {"body": None}, "body"),
    (
        "mesaj_kart_metin",
        "POST",
        "/rooms/{room}/messages",
        {"body": "a", "replyToCardId": "bir"},
        "replyToCardId",
    ),
    (
        "mesaj_fazladan_alan",
        "POST",
        "/rooms/{room}/messages",
        {"body": "a", "senderId": 2},
        "senderId",
    ),
    ("mesaj_bozuk_json", "POST", "/rooms/{room}/messages", b'{"body": "a"', "body"),
    (
        "program_tarih_metin",
        "PUT",
        "/rooms/{room}/program",
        {**_PROGRAM, "startDate": "dün"},
        "startDate",
    ),
    (
        "program_bitis_eksik",
        "PUT",
        "/rooms/{room}/program",
        {k: v for k, v in _PROGRAM.items() if k != "endDate"},
        "endDate",
    ),
    ("program_gunler_nesne", "PUT", "/rooms/{room}/program", {**_PROGRAM, "days": {}}, "days"),
    (
        "program_madde_sayi",
        "PUT",
        "/rooms/{room}/program",
        {**_PROGRAM, "days": [{"date": "2026-12-08", "items": [5]}]},
        "days.0.items.0",
    ),
    (
        "program_turu_gonderilir",
        "PUT",
        "/rooms/{room}/program",
        {**_PROGRAM, "programType": "DIET"},
        "programType",
    ),
    ("madde_kimligi_metin", "PUT", "/program-items/bir/status", {"status": "COMPLETED"}, "item_id"),
    ("madde_durum_tanimsiz", "PUT", "/program-items/1/status", {"status": "DONE"}, "status"),
    ("madde_durum_kucuk_harf", "PUT", "/program-items/1/status", {"status": "completed"}, "status"),
    ("kayit_tarihi_metin", "GET", "/rooms/{room}/client-logs?date=bugun", None, "date"),
    ("ozet_not_sayi", "POST", "/rooms/{room}/daily-summary", {"note": 5}, "note"),
    ("ozet_fazladan_alan", "POST", "/rooms/{room}/daily-summary", {"kcalIn": "0"}, "kcalIn"),
    ("ozet_govde_dizi", "POST", "/rooms/{room}/daily-summary", [], "body"),
]


@pytest.mark.parametrize(
    ("method", "path", "body", "field"),
    [case[1:] for case in M6_CASES],
    ids=[case[0] for case in M6_CASES],
)
def test_tc_n_18_m6_oda_girdileri(
    client: TestClient,
    db_session: Session,
    method: str,
    path: str,
    body: Any,
    field: str,
) -> None:
    """TC-N-18 (M6): tür hatası, eksik / fazladan alan, bozuk JSON → 400 + alan hatası; hiçbiri
    500 değil; mesaj, kart, program ve madde oluşmaz (NFR-06, V-39)."""
    from tests.factories import CLIENT_EMAIL, login_as, room_rows, room_setup

    room = room_setup(db_session)
    login_as(client, CLIENT_EMAIL)
    response = _send(client, method, path.format(room=room.room_id), body)
    assert response.status_code == 400
    payload = response.json()
    assert set(payload) == {"code", "message", "fieldErrors"}
    assert payload["code"] == "VALIDATION_ERROR"
    assert field in payload["fieldErrors"]
    assert room_rows(db_session) == {"messages": 0, "cards": 0, "programs": 0, "items": 0}


# M7 Topluluk (FR-17, FR-18, FR-19, BR-10, V-43): (ad, yöntem, adres, gövde, beklenen alan).
M7_CASES = [
    ("gonderi_metin_sayi", "POST", "/posts", {"body": 123}, "body"),
    ("gonderi_metin_eksik", "POST", "/posts", {"progressCard": True}, "body"),
    ("gonderi_fazladan_alan", "POST", "/posts", {"body": "Merhaba", "authorId": 2}, "authorId"),
    (
        "gonderi_kart_metin",
        "POST",
        "/posts",
        {"body": "Merhaba", "progressCard": "evet"},
        "progressCard",
    ),
    ("gonderi_json_bozuk", "POST", "/posts", b'{"body": "Merhaba",', "body"),
    ("gonderi_govde_dizi", "POST", "/posts", [], "body"),
    ("akis_filtre_gecersiz", "GET", "/posts?filter=hepsi", None, "filter"),
    ("akis_imlec_metin", "GET", "/posts?before=son", None, "before"),
    ("akis_imlec_sifir", "GET", "/posts?before=0", None, "before"),
    ("yorum_metin_sayi", "POST", "/posts/{post}/comments", {"body": 5}, "body"),
    ("yorum_eksik", "POST", "/posts/{post}/comments", {}, "body"),
    ("yorum_fazladan_alan", "POST", "/posts/{post}/comments", {"body": "Ok", "x": 1}, "x"),
    ("yorum_json_bozuk", "POST", "/posts/{post}/comments", b'{"body": ', "body"),
    ("yorum_gonderi_id_metin", "POST", "/posts/abc/comments", {"body": "Ok"}, "post_id"),
    ("begeni_gonderi_id_metin", "POST", "/posts/abc/like", None, "post_id"),
    ("begeni_geri_id_metin", "DELETE", "/posts/abc/like", None, "post_id"),
    ("silme_gonderi_id_metin", "DELETE", "/posts/abc", None, "post_id"),
    ("takip_kullanici_id_metin", "POST", "/users/abc/follow", None, "user_id"),
    ("takipten_cik_id_metin", "DELETE", "/users/abc/follow", None, "user_id"),
]


@pytest.mark.parametrize(
    ("method", "path", "body", "field"),
    [case[1:] for case in M7_CASES],
    ids=[case[0] for case in M7_CASES],
)
def test_tc_n_18_m7_topluluk_girdileri(
    client: TestClient, db_session: Session, method: str, path: str, body: Any, field: str
) -> None:
    """TC-N-18 (M7): tür hatası, eksik / fazladan alan, bozuk JSON → 400 + alan hatası; hiçbiri
    500 değil; gönderi, beğeni, yorum ve takip oluşmaz (NFR-06, BR-10)."""
    from tests.factories import community_rows, register, share

    assert register(client).status_code == 201
    post_id = share(client).json()["id"]
    before = community_rows(db_session)
    response = _send(client, method, path.format(post=post_id), body)
    assert response.status_code == 400
    payload = response.json()
    assert set(payload) == {"code", "message", "fieldErrors"}
    assert payload["code"] == "VALIDATION_ERROR"
    assert field in payload["fieldErrors"]
    assert community_rows(db_session) == before


# --- FR-21 (CR-01): CSV injection (TC-N-29, V-59) --------------------------------------------
@pytest.mark.usefixtures("foods")
def test_tc_n_29_csv_injection_formul_hucreleri_kacislanir(
    client: TestClient, db_session: Session
) -> None:
    """FR-21, NFR-06, V-59: veritabanındaki metin ``=``, ``+``, ``-`` veya ``@`` ile başlasa da
    indirilen CSV'de hücre ``'`` ile başlar (Excel formül çalıştırmaz); ``;`` ve ``"`` içeren metin
    tırnaklanıp tek hücre kalır; sayı hücreleri değişmez."""
    import csv
    import io
    from decimal import Decimal

    from fitdenge.models import Food
    from tests.factories import add_meal, login_client

    names = ['=HYPERLINK("http://x","tıkla")', "+90 cmd", "-2+3", "@SUM(A1)", 'Ayran; "ev"']
    for name in names:
        db_session.add(
            Food(
                name=name,
                kcal_per_100g=Decimal("10.0"),
                protein_per_100g=Decimal("1.0"),
                carb_per_100g=Decimal("1.0"),
                fat_per_100g=Decimal("1.0"),
            )
        )
    db_session.commit()
    login_client(client, db_session)
    for name in names:
        assert add_meal(client, db_session, name=name, quantityG=100).status_code == 201
    response = client.get("/me/data-export")
    assert response.status_code == 200
    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig")), delimiter=";"))
    cells = [row[4] for row in rows[1:]]
    assert cells == [
        """'=HYPERLINK("http://x","tıkla")""",
        "'+90 cmd",
        "'-2+3",
        "'@SUM(A1)",
        'Ayran; "ev"',
    ]
    assert all(len(row) == 12 and row[8] == "10,0" for row in rows[1:])
    raw = response.content.decode("utf-8-sig")
    assert '\r\nÖğün;08.12.2026;08.12.2026 10:00;Öğle;"Ayran; ""ev""";100;' in raw
