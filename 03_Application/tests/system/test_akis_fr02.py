"""Sistem akışı: hatalı giriş – TC-S-02; FR-02, AC-01.4 (Test_Design §5)."""

import pytest
from fastapi.testclient import TestClient

from fitdenge.services.auth import SESSION_COOKIE
from tests.factories import login, register

pytestmark = pytest.mark.system


def test_tc_s_02_kayitli_hesapla_yanlis_sifre_ve(client: TestClient) -> None:
    assert register(client, email="ali@ornek.com").status_code == 201
    assert client.post("/auth/logout").status_code == 204

    wrong_password = login(client, "ali@ornek.com", "Yanlis2026")
    unknown_email = login(client, "kayitsiz@ornek.com", "Denge2026")

    # İkisinde de aynı genel mesaj; hangi alanın yanlış olduğu belirtilmez.
    for response in (wrong_password, unknown_email):
        assert response.status_code == 401
        assert SESSION_COOKIE not in response.cookies
    assert (
        wrong_password.json()
        == unknown_email.json()
        == {
            "code": "INVALID_CREDENTIALS",
            "message": "E-posta veya şifre hatalı",
            "fieldErrors": {},
        }
    )
    assert client.get("/me").status_code == 401
