"""NFR-05 yetkisiz erişim – TC-N-08, TC-N-09 (Test_Design §7); FR-02.

TC-N-08'in M1 kısmı: oturumsuz ``GET /me`` (ve diğer M1 korumalı uç noktaları).
``/meal-items`` (M2), ``/experts`` (M5) ve ``/posts`` (M7) uç noktaları kendi modülleriyle
eklendiğinde ``M1_PROTECTED`` yanına eklenecektir.
TC-N-10..TC-N-16 diğer modüllerin uç noktalarına aittir. TC-N-17 karar bekliyor (PR açıklaması).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.services.auth import SESSION_COOKIE
from tests.factories import register, session_count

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
