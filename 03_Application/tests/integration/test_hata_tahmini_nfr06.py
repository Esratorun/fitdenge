"""Hata tahmini: SQL enjeksiyon denemesi – TC-I-55; NFR-06, NFR-09, FR-01 (Test_Design §6).

Yalnızca kendi test ortamımızda (CO-05). Bu adımda TC-I-55'in FR-01 kısmı (kayıt ve giriş
e-posta alanı) yazıldı; besin araması (``GET /foods?q=``, FR-03) M2'de bu teste eklenecek.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, inspect, text
from sqlalchemy.orm import Session

from tests.factories import login, make_user, register, user_count

pytestmark = pytest.mark.integration

INJECTION_EMAIL = "a@b.com'; DROP TABLE users;--"


def test_tc_i_55_besin_aramasi_or_1_1(
    client: TestClient, db_session: Session, engine: Engine
) -> None:
    make_user(db_session, "ali@ornek.com")
    # Kayıt: R-400 (alan: e-posta); tablo ve veri sağlam; 500 yok.
    response = register(client, email=INJECTION_EMAIL)
    assert response.status_code == 400
    assert "email" in response.json()["fieldErrors"]
    # Giriş: `' OR 1=1 --` sorguyu değiştirmez; genel 401, 500 yok.
    for email in ("' OR 1=1 --", INJECTION_EMAIL):
        response = login(client, email, "' OR 1=1 --")
        assert response.status_code == 401
        assert response.json()["message"] == "E-posta veya şifre hatalı"
    assert "users" in inspect(engine).get_table_names()
    assert user_count(db_session) == 1
    with engine.connect() as connection:
        emails = connection.execute(text("SELECT email FROM users")).scalars().all()
    assert emails == ["ali@ornek.com"]
