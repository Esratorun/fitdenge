"""UI-02 giriş sonrası role göre yönlendirme – V-04, BR-02, SRS 6.3.

TC-I-51 / TC-I-52 (PENDING / REJECTED uzmanın "Başvuru durumu" ekranındaki gerekçe ve
yeniden başvuru tarihi, uzman sayfalarının 403'ü) FR-09 ve M4/M5 ekranlarına bağlıdır;
bu dosya yalnızca UI-02 yönlendirme kararını doğrular.
"""

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import ApplicationStatus, UserRole
from tests.conftest import T0
from tests.factories import add_application, login, make_user

pytestmark = pytest.mark.integration


def _home_after_login(client: TestClient, email: str) -> str:
    response = login(client, email)
    assert response.status_code == 200
    assert client.get("/me").json()["homePath"] == response.json()["homePath"]
    return response.json()["homePath"]


def test_ui02_kullanici_bugun_paneline(client: TestClient, db_session: Session) -> None:
    make_user(db_session, "ali@ornek.com")
    assert _home_after_login(client, "ali@ornek.com") == "/bugun"


def test_ui02_admin_bekleyen_basvurulara(client: TestClient, db_session: Session) -> None:
    make_user(db_session, "admin@ornek.com", role=UserRole.ADMIN)
    assert _home_after_login(client, "admin@ornek.com") == "/bekleyen-basvurular"


@pytest.mark.parametrize("role", [UserRole.DIETITIAN, UserRole.COACH])
def test_ui02_onayli_uzman_danisanlarima(
    client: TestClient, db_session: Session, role: UserRole
) -> None:
    expert = make_user(db_session, "uzman@ornek.com", role=role)
    add_application(db_session, expert, ApplicationStatus.APPROVED)
    assert _home_after_login(client, "uzman@ornek.com") == "/danisanlarim"


@pytest.mark.parametrize("status", [ApplicationStatus.PENDING, ApplicationStatus.REJECTED])
def test_ui02_v04_bekleyen_veya_reddedilen_uzman_basvuru_durumuna(
    client: TestClient, db_session: Session, status: ApplicationStatus
) -> None:
    expert = make_user(db_session, "uzman@ornek.com", role=UserRole.DIETITIAN)
    add_application(db_session, expert, status)
    assert _home_after_login(client, "uzman@ornek.com") == "/basvuru-durumu"


def test_ui02_v04_basvurusu_olmayan_uzman_basvuru_durumuna(
    client: TestClient, db_session: Session
) -> None:
    make_user(db_session, "uzman@ornek.com", role=UserRole.COACH)
    assert _home_after_login(client, "uzman@ornek.com") == "/basvuru-durumu"


def test_ui02_son_basvurunun_durumu_esas_alinir(client: TestClient, db_session: Session) -> None:
    """SRS 6.3: REJECTED → (BR-07 ile) yeni PENDING başvuru; karar son başvuruya göre."""
    expert = make_user(db_session, "uzman@ornek.com", role=UserRole.DIETITIAN)
    add_application(db_session, expert, ApplicationStatus.REJECTED, T0 - timedelta(days=10))
    add_application(db_session, expert, ApplicationStatus.APPROVED, T0 - timedelta(days=1))
    assert _home_after_login(client, "uzman@ornek.com") == "/danisanlarim"
