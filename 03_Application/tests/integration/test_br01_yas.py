"""BR-01 uzman rolüyle yaş sınırı – TC-I-15; FR-09, V-06 (Test_Design §2.1)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import application_count, register, user_count

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("role", ["DIETITIAN", "COACH"])
def test_tc_i_15_uzman_roluyle_dogum_09_12(
    client: TestClient, db_session: Session, role: str
) -> None:
    """V-06: 18 yaş sınırı uzmanlar için de geçerli; AC-01.3 mesajı; başvuru oluşmaz."""
    response = register(client, role=role, birthDate="2008-12-09")
    assert response.status_code == 400
    assert response.json() == {
        "code": "VALIDATION_ERROR",
        "message": "18 yaşından küçükler kayıt olamaz",
        "fieldErrors": {"birthDate": "18 yaşından küçükler kayıt olamaz"},
    }
    assert user_count(db_session) == 0
    assert application_count(db_session) == 0


def test_br01_kullanici_roluyle_18_yas_dolmadan_kayit_yok(
    client: TestClient, db_session: Session
) -> None:
    response = register(client, birthDate="2008-12-09")
    assert response.status_code == 400
    assert response.json()["message"] == "18 yaşından küçükler kayıt olamaz"
    assert user_count(db_session) == 0
    assert register(client, birthDate="2008-12-08").status_code == 201
