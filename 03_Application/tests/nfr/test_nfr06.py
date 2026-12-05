"""NFR-06 API'ye doğrudan istek – TC-N-18 (Test_Design §7).

M1 (kayıt, giriş, profil) ve M2 (besin arama, hesap önizlemesi, öğün kaydı, fotoğraf tanıma)
uç noktaları için tür hatası, eksik alan, fazladan alan ve bozuk JSON; her biri R-400
({code, message, fieldErrors}), hiçbiri 500 değil ve kayıt oluşmaz. Diğer modüllerin FR
girdileri, uç noktaları eklendikçe ``CASES`` listesine eklenecektir.
"""

from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy.orm import Session

from tests.factories import meal_item_count, registration, user_count

pytestmark = pytest.mark.nfr

_MISSING_PASSWORD = {k: v for k, v in registration().items() if k != "password"}
_BROKEN = b'{"email": "ayse@ornek.com",'


def _meal(**changes: Any) -> dict[str, Any]:
    return {"foodId": 1, "quantityG": 200, "mealType": "LUNCH", **changes}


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
    response = _send(client, method, path, body)
    assert response.status_code == 400
    payload = response.json()
    assert set(payload) == {"code", "message", "fieldErrors"}
    assert payload["code"] == "VALIDATION_ERROR"
    assert field in payload["fieldErrors"]
    assert user_count(db_session) == users_before
    assert meal_item_count(db_session) == meals_before
