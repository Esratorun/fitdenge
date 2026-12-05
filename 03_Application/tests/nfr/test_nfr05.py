"""NFR-05 yetkisiz erişim – TC-N-08, TC-N-09, TC-N-17 (Test_Design §7); FR-01, FR-02, V-07.

TC-N-08'in M1 kısmı: oturumsuz ``GET /me`` (ve diğer M1 korumalı uç noktaları).
``/meal-items`` (M2), ``/experts`` (M5) ve ``/posts`` (M7) uç noktaları kendi modülleriyle
eklendiğinde ``M1_PROTECTED`` yanına eklenecektir.
TC-N-10..TC-N-16 diğer modüllerin uç noktalarına aittir. TC-N-17: profil uç noktası yalnızca
``/me``'dir (SRS 5.2); ID manipülasyonu gövdeye başka kullanıcının ``id``'si eklenerek denenir.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.models import User
from fitdenge.services.auth import SESSION_COOKIE
from tests.factories import make_user, register, session_count

pytestmark = pytest.mark.nfr

UNAUTHORIZED = {
    "code": "UNAUTHORIZED",
    "message": "Bu işlem için giriş yapmalısınız.",
    "fieldErrors": {},
}

# (yöntem, adres, gövde) – M1'in oturum gerektiren uç noktaları.
M1_PROTECTED = [
    ("GET", "/me", None),
    ("PUT", "/me", {"heightCm": 180, "weightKg": 80}),
    ("POST", "/auth/logout", None),
]


@pytest.mark.parametrize(("method", "path", "body"), M1_PROTECTED)
def test_tc_n_08_oturumsuz_istek_get_me_meal(
    client: TestClient, method: str, path: str, body: dict | None
) -> None:
    response = client.request(method, path, json=body)
    assert response.status_code == 401
    assert response.json() == UNAUTHORIZED


@pytest.mark.parametrize(("method", "path", "body"), M1_PROTECTED)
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
