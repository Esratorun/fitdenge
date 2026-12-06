"""FR-01 kayıt (EP, API + veritabanı) – TC-I-01, TC-I-03..TC-I-14; AC-01.1, AC-01.2, NFR-04,
NFR-06, V-06, V-16, V-18, V-19 (Test_Design §1.1).

TC-I-02 (uzman rolüyle kayıt → PENDING başvuru, FR-09) M4'te eklendi; uzman kaydı FR-01
alanlarına ek olarak uzman alanları ve belgelerle multipart gönderilir.
"""

from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.models import ApplicationStatus, User, UserRole, UserSession
from fitdenge.services.auth import SESSION_COOKIE, token_digest
from tests.conftest import T0
from tests.factories import (
    BASE_PASSWORD,
    application_count,
    latest_application,
    register,
    register_expert,
    session_count,
    user_count,
)

pytestmark = pytest.mark.integration


def _assert_r400(client: TestClient, db: Session, field: str, **changes: Any) -> dict:
    """R-400: 400, {code, message, fieldErrors}; alan fieldErrors'ta; kayıt oluşmaz."""
    response = register(client, **changes)
    assert response.status_code == 400
    body = response.json()
    assert set(body) == {"code", "message", "fieldErrors"}
    assert field in body["fieldErrors"]
    assert user_count(db) == 0
    assert SESSION_COOKIE not in response.cookies
    return body


def test_tc_i_01_taban_kayit_tum_alanlar_gecerli(client: TestClient, db_session: Session) -> None:
    response = register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ayse@ornek.com"
    assert body["homePath"] == "/bugun"  # AC-01.1, UI-02
    user = db_session.scalars(select(User)).one()
    assert (user.full_name, user.role, user.height_cm) == ("Ayşe Deneme", UserRole.USER, 175)
    assert str(user.weight_kg) == "70.0"
    # NFR-04: şifre hash'li saklanır.
    assert user.password_hash != BASE_PASSWORD
    assert user.password_hash.startswith("$2b$12$")
    # AS-05: KVKK onayı ve kayıt anı saatten alınır.
    assert user.kvkk_consent_at == T0
    assert user.created_at == T0
    # V-19 (AC-01.1 "Bugün" paneline yönlenir): kayıt sonrası oturum otomatik açılır.
    token = response.cookies[SESSION_COOKIE]
    stored = db_session.scalars(select(UserSession)).one()
    assert stored.token_hash == token_digest(token) != token
    assert client.get("/me").status_code == 200


def test_tc_i_03_e_posta_ayse_ornek_com(client: TestClient, db_session: Session) -> None:
    _assert_r400(client, db_session, "email", email="ayse.ornek.com")


def test_tc_i_04_e_posta_bos(client: TestClient, db_session: Session) -> None:
    _assert_r400(client, db_session, "email", email="")


def test_tc_i_05_ali_ornek_com_ile_kayitli(client: TestClient, db_session: Session) -> None:
    assert register(client, email="ali@ornek.com").status_code == 201
    for email in ("ali@ornek.com", "Ali@ornek.com"):
        response = register(client, email=email, fullName="Başka Kişi")
        assert response.status_code == 409  # V-11
        assert response.json() == {
            "code": "EMAIL_TAKEN",
            "message": "Bu e-posta zaten kayıtlı",
            "fieldErrors": {"email": "Bu e-posta zaten kayıtlı"},
        }
    assert user_count(db_session) == 1


def test_tc_i_06_sifre_denge26_7_karakter(client: TestClient, db_session: Session) -> None:
    _assert_r400(client, db_session, "password", password="Denge26")


def test_tc_i_07_sifre_65_karakter_harf_rakam(client: TestClient, db_session: Session) -> None:
    password = "Denge2026" * 7 + "ab"
    assert len(password) == 65
    _assert_r400(client, db_session, "password", password=password)


def test_tc_i_08_sifre_dengedenge_rakam_yok(client: TestClient, db_session: Session) -> None:
    _assert_r400(client, db_session, "password", password="DengeDenge")


def test_tc_i_09_sifre_12345678_harf_yok(client: TestClient, db_session: Session) -> None:
    _assert_r400(client, db_session, "password", password="12345678")


def test_tc_i_10_boy_abc(client: TestClient, db_session: Session) -> None:
    _assert_r400(client, db_session, "heightCm", heightCm="abc")


def test_tc_i_11_kilo_abc(client: TestClient, db_session: Session) -> None:
    _assert_r400(client, db_session, "weightKg", weightKg="abc")


@pytest.mark.parametrize("role", ["ADMIN", "Admin"])
def test_tc_i_12_rol_admin(client: TestClient, db_session: Session, role: str) -> None:
    _assert_r400(client, db_session, "role", role=role)
    assert db_session.scalar(select(User).where(User.role == UserRole.ADMIN)) is None


def test_tc_i_13_kvkk_kutusu_isaretsiz(client: TestClient, db_session: Session) -> None:
    """FR-01, V-18: aydınlatma metni okunsa da açık rıza kutusu işaretlenmeden kayıt olmaz."""
    _assert_r400(client, db_session, "kvkkConsent", kvkkConsent=False)


@pytest.mark.parametrize("role", ["DIETITIAN", "COACH"])
def test_tc_i_14_uzman_roluyle_kvkk_kutusu_isaretsiz(
    client: TestClient, db_session: Session, role: str
) -> None:
    """V-06: KVKK açık rızası uzmanlar için de zorunlu; hesap ve başvuru oluşmaz."""
    response = register_expert(client, role=role, kvkkConsent=False)
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert set(body["fieldErrors"]) == {"kvkkConsent"}
    assert user_count(db_session) == 0
    assert application_count(db_session) == 0


@pytest.mark.parametrize(
    ("role", "user_role"), [("DIETITIAN", UserRole.DIETITIAN), ("COACH", UserRole.COACH)]
)
def test_tc_i_02_uzman_roluyle_kayit_pending_basvuru(
    client: TestClient, db_session: Session, role: str, user_role: UserRole
) -> None:
    """FR-09, V-06: uzman alanları geçerli → 201; hesap ve PENDING başvuru oluşur; oturum açılır
    ve Başvuru durumu sayfasına yönlenir (V-04, V-19)."""
    response = register_expert(client, role=role)
    assert response.status_code == 201
    body = response.json()
    assert (body["role"], body["homePath"], body["approvedExpert"]) == (
        role,
        "/basvuru-durumu",
        False,
    )
    application = latest_application(db_session)
    assert application.status == ApplicationStatus.PENDING
    assert application_count(db_session) == 1
    assert db_session.scalars(select(User.role)).one() == user_role
    assert client.get("/me").json()["homePath"] == "/basvuru-durumu"


def test_v16_kayitta_eposta_kirpilip_kucuk_harfe_cevrilerek_saklanir(
    client: TestClient, db_session: Session
) -> None:
    assert register(client, email="  Ayse@ORNEK.com ").status_code == 201
    assert db_session.scalars(select(User.email)).one() == "ayse@ornek.com"


def test_fr01_eszamanli_ayni_eposta_veritabaninda_yakalanir_409(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ön kontrol yarışı kaçırırsa benzersizlik kısıtı ikinci kaydı 409'a çevirir (V-16)."""
    assert register(client).status_code == 201
    client.cookies.clear()
    monkeypatch.setattr("fitdenge.api.auth.ensure_email_available", lambda db, email: None)
    response = register(client, email="AYSE@ornek.com")
    assert response.status_code == 409
    assert response.json()["message"] == "Bu e-posta zaten kayıtlı"
    assert user_count(db_session) == 1
    assert session_count(db_session) == 1


@pytest.mark.parametrize(
    ("field", "value"),
    [("heightCm", 99), ("heightCm", 251), ("weightKg", 29), ("weightKg", "300.1")],
)
def test_fr01_boy_kilo_sinir_disi_api_400(
    client: TestClient, db_session: Session, field: str, value: object
) -> None:
    _assert_r400(client, db_session, field, **{field: value})
