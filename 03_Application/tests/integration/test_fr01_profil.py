"""Profil: GET/PUT /me ile boy ve kilo güncelleme – FR-01, V-13, NFR-05, NFR-06."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.models import User, UserRole
from tests.factories import login, make_user, register

pytestmark = pytest.mark.integration


def _user(db: Session, email: str) -> User:
    db.expire_all()
    return db.scalars(select(User).where(User.email == email)).one()


def test_fr01_profil_okunur(client: TestClient) -> None:
    register(client)
    body = client.get("/me").json()
    assert body == {
        "id": body["id"],
        "fullName": "Ayşe Deneme",
        "email": "ayse@ornek.com",
        "role": "USER",
        "birthDate": "2000-01-01",
        "heightCm": 175,
        "weightKg": "70.0",
        "homePath": "/bugun",
        "approvedExpert": False,
    }
    assert "password" not in str(body).lower()


def test_fr01_boy_ve_kilo_profilden_guncellenir(client: TestClient, db_session: Session) -> None:
    register(client)
    response = client.put("/me", json={"heightCm": 180, "weightKg": "72.5"})
    assert response.status_code == 200
    assert (response.json()["heightCm"], response.json()["weightKg"]) == (180, "72.5")
    user = _user(db_session, "ayse@ornek.com")
    assert (user.height_cm, str(user.weight_kg)) == (180, "72.5")


@pytest.mark.parametrize(
    ("payload", "field"),
    [
        ({"heightCm": 99, "weightKg": 70}, "heightCm"),
        ({"heightCm": 175.5, "weightKg": 70}, "heightCm"),
        ({"heightCm": 175, "weightKg": "70.55"}, "weightKg"),
        ({"heightCm": 175, "weightKg": 301}, "weightKg"),
        ({"heightCm": 175}, "weightKg"),
    ],
)
def test_fr01_v13_gecersiz_boy_kilo_400_ve_profil_degismez(
    client: TestClient, db_session: Session, payload: dict, field: str
) -> None:
    register(client)
    response = client.put("/me", json=payload)
    assert response.status_code == 400
    assert field in response.json()["fieldErrors"]
    user = _user(db_session, "ayse@ornek.com")
    assert (user.height_cm, str(user.weight_kg)) == (175, "70.0")


@pytest.mark.parametrize("extra", [{"id": 1}, {"email": "x@ornek.com"}, {"role": "ADMIN"}])
def test_nfr06_profil_govdesinde_kimlik_eposta_rol_kabul_edilmez(
    client: TestClient, db_session: Session, extra: dict
) -> None:
    """Profil yalnızca oturumdaki kullanıcınındır; gövdedeki ID/e-posta/rol 400 (NFR-06)."""
    other = make_user(db_session, "ali@ornek.com")
    register(client)
    response = client.put("/me", json={"heightCm": 190, "weightKg": 90} | extra)
    assert response.status_code == 400
    assert set(response.json()["fieldErrors"]) == set(extra)
    assert _user(db_session, "ayse@ornek.com").height_cm == 175
    assert _user(db_session, "ali@ornek.com").height_cm == other.height_cm == 170


def test_nfr05_admin_profil_guncelleyemez_403(client: TestClient, db_session: Session) -> None:
    make_user(db_session, "admin@ornek.com", role=UserRole.ADMIN)
    login(client, "admin@ornek.com")
    assert client.get("/me").json()["heightCm"] is None
    response = client.put("/me", json={"heightCm": 180, "weightKg": 80})
    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"
    assert _user(db_session, "admin@ornek.com").height_cm is None
