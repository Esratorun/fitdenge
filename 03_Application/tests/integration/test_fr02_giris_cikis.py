"""FR-02 giriş ve çıkış (sunucu taraflı oturum) – AC-01.4, NFR-05, V-16, V-21."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from fitdenge.config import Settings
from fitdenge.core.clock import FixedClock
from fitdenge.main import create_app
from fitdenge.models import UserRole, UserSession
from fitdenge.services.auth import SESSION_COOKIE, token_digest
from tests.factories import login, make_user, register, session_count

pytestmark = pytest.mark.integration

GENERIC = {"code": "INVALID_CREDENTIALS", "message": "E-posta veya şifre hatalı", "fieldErrors": {}}


def test_fr02_giris_oturum_acar_ve_cerez_httponly_samesite_lax(
    client: TestClient, db_session: Session
) -> None:
    make_user(db_session, "ali@ornek.com")
    response = login(client, "ali@ornek.com")
    assert response.status_code == 200
    assert response.json()["homePath"] == "/bugun"
    cookie = response.headers["set-cookie"]
    assert cookie.startswith(f"{SESSION_COOKIE}=")
    assert "HttpOnly" in cookie
    assert "samesite=lax" in cookie.lower()
    assert "Path=/" in cookie
    token = response.cookies[SESSION_COOKIE]
    stored = db_session.scalars(select(UserSession)).one()
    assert stored.token_hash == token_digest(token)
    assert token not in stored.token_hash


def test_v16_giriste_eposta_kirpilip_kucuk_harfe_cevrilir(
    client: TestClient, db_session: Session
) -> None:
    make_user(db_session, "ali@ornek.com")
    assert login(client, "  ALI@Ornek.com ").status_code == 200


@pytest.mark.parametrize(
    ("email", "password"), [("ali@ornek.com", "Yanlis2026"), ("yok@ornek.com", "Denge2026")]
)
def test_fr02_hatali_giriste_alan_belirtmeyen_genel_mesaj(
    client: TestClient, db_session: Session, email: str, password: str
) -> None:
    make_user(db_session, "ali@ornek.com")
    response = login(client, email, password)
    assert response.status_code == 401
    assert response.json() == GENERIC
    assert SESSION_COOKIE not in response.cookies
    assert session_count(db_session) == 0


def test_fr02_cikis_sunucu_oturumunu_siler_ve_cerezi_temizler(
    client: TestClient, db_session: Session
) -> None:
    assert register(client).status_code == 201
    assert session_count(db_session) == 1
    response = client.post("/auth/logout")
    assert response.status_code == 204
    assert session_count(db_session) == 0
    assert 'fitdenge_session=""' in response.headers["set-cookie"]
    assert client.get("/me").status_code == 401


def test_fr02_cikis_yalnizca_kendi_oturumunu_kapatir(
    app: FastAPI, client: TestClient, db_session: Session
) -> None:
    """Aynı kullanıcının başka cihazdaki oturumu açık kalır."""
    make_user(db_session, "ali@ornek.com")
    assert login(client, "ali@ornek.com").status_code == 200
    with TestClient(app) as other:
        assert login(other, "ali@ornek.com").status_code == 200
        assert session_count(db_session) == 2
        assert client.post("/auth/logout").status_code == 204
        assert other.get("/me").status_code == 200
    assert session_count(db_session) == 1


def test_fr02_oturumsuz_cikis_401(client: TestClient) -> None:
    assert client.post("/auth/logout").status_code == 401


@pytest.mark.parametrize(
    "payload",
    [{"email": "ali@ornek.com"}, {"email": "", "password": "x"}, {"email": 1, "password": "x"}],
)
def test_nfr06_giris_govdesi_eksik_veya_hatali_400(client: TestClient, payload: dict) -> None:
    response = client.post("/auth/login", json=payload)
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"


def test_fr02_admin_de_ayni_uc_noktadan_girer(client: TestClient, db_session: Session) -> None:
    make_user(db_session, "admin@ornek.com", role=UserRole.ADMIN)
    response = login(client, "admin@ornek.com")
    assert response.status_code == 200
    assert response.json()["homePath"] == "/bekleyen-basvurular"


# V-21 (SRS 2.1; PR #3 onay notu 2): oturum çerezinin Secure bayrağı SESSION_COOKIE_SECURE
# ayarına bağlıdır; varsayılan false (yerel test ortamı HTTP), HTTPS yayında true olmalıdır.
def test_v21_secure_ayari_varsayilan_kapali_cerezde_secure_yok(
    client: TestClient, db_session: Session, settings: Settings
) -> None:
    assert settings.session_cookie_secure is False
    make_user(db_session, "ali@ornek.com")
    cookie = login(client, "ali@ornek.com").headers["set-cookie"]
    assert "secure" not in cookie.lower()


def test_v21_secure_ayari_ortam_degiskeninden_okunur(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "true")
    assert Settings(_env_file=None).session_cookie_secure is True
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "false")
    assert Settings(_env_file=None).session_cookie_secure is False


def test_v21_secure_ayari_acikken_kayit_giris_ve_cikis_cerezinde_secure_bayragi(
    settings: Settings, engine: Engine, fixed_clock: FixedClock, db_session: Session
) -> None:
    secure_settings = settings.model_copy(update={"session_cookie_secure": True})
    app = create_app(secure_settings, clock=fixed_clock)
    make_user(db_session, "ali@ornek.com")
    with TestClient(app, base_url="https://testserver") as secure_client:
        for response in (register(secure_client), login(secure_client, "ali@ornek.com")):
            assert response.status_code in (200, 201)
            cookie = response.headers["set-cookie"]
            assert "; Secure" in cookie
            assert "HttpOnly" in cookie
            assert "samesite=lax" in cookie.lower()
        response = secure_client.post("/auth/logout")
        assert response.status_code == 204
        assert "; Secure" in response.headers["set-cookie"]
    app.state.engine.dispose()
