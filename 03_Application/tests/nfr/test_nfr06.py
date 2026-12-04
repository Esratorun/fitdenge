"""NFR-06 API'ye doğrudan istek – TC-N-18 (Test_Design §7).

M1 uç noktaları (kayıt, giriş, profil) için tür hatası, eksik alan, fazladan alan ve bozuk
JSON; her biri R-400 ({code, message, fieldErrors}), hiçbiri 500 değil ve kayıt oluşmaz.
Diğer modüllerin FR girdileri, uç noktaları eklendikçe ``CASES`` listesine eklenecektir.
"""

from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy.orm import Session

from tests.factories import registration, user_count

pytestmark = pytest.mark.nfr

_MISSING_PASSWORD = {k: v for k, v in registration().items() if k != "password"}
_BROKEN = b'{"email": "ayse@ornek.com",'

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
    if path == "/me":  # Profil uç noktası oturum ister; önce geçerli kayıt yapılır.
        assert client.post("/auth/register", json=registration()).status_code == 201
    users_before = user_count(db_session)
    response = _send(client, method, path, body)
    assert response.status_code == 400
    payload = response.json()
    assert set(payload) == {"code", "message", "fieldErrors"}
    assert payload["code"] == "VALIDATION_ERROR"
    assert field in payload["fieldErrors"]
    assert user_count(db_session) == users_before
