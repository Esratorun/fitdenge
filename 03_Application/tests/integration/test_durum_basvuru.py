"""Uzman başvurusu durum geçişi – TC-I-51, TC-I-52; FR-09, UI-02, V-04 (Test_Design §4.2).

Kısmi – kalan kısım M4. M1'de yalnızca yönlendirme kısmı doğrulanır: PENDING veya REJECTED
uzman giriş yapınca ana sayfası "Başvuru durumu" (``/basvuru-durumu``) olur. Ret gerekçesi,
yeniden başvuru tarihi (ret + 7 gün, V-08) ve uzman sayfalarının (ör. Danışanlarım) 403'ü
M4'te uzman başvurusu ve ekranlarıyla birlikte bu fonksiyonlara eklenecektir.
TC-I-48..TC-I-50 ve TC-U-96, TC-U-97 M4 kapsamındadır.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import ApplicationStatus, UserRole
from fitdenge.services.auth import HOME_APPLICATION
from tests.factories import add_application, login, make_user

pytestmark = pytest.mark.integration


def _expert_logs_in(client: TestClient, db_session: Session, status: ApplicationStatus) -> str:
    expert = make_user(db_session, "uzman@ornek.com", role=UserRole.DIETITIAN)
    add_application(db_session, expert, status)
    response = login(client, "uzman@ornek.com")
    assert response.status_code == 200
    # Yönlendirme hedefi oturum açıkken /me'de de aynıdır (UI-02).
    assert client.get("/me").json()["homePath"] == response.json()["homePath"]
    return response.json()["homePath"]


def test_tc_i_51_pending_uzman_giris_yapar(client: TestClient, db_session: Session) -> None:
    """V-04: PENDING uzman "Başvuru durumu" ekranına yönlenir (kısmi – kalan kısım M4)."""
    assert _expert_logs_in(client, db_session, ApplicationStatus.PENDING) == HOME_APPLICATION
    assert HOME_APPLICATION == "/basvuru-durumu"
    assert client.get(HOME_APPLICATION).status_code == 200


def test_tc_i_52_rejected_uzman_giris_yapar(client: TestClient, db_session: Session) -> None:
    """V-04: REJECTED uzman "Başvuru durumu" ekranına yönlenir (kısmi – kalan kısım M4)."""
    assert _expert_logs_in(client, db_session, ApplicationStatus.REJECTED) == HOME_APPLICATION
    assert client.get(HOME_APPLICATION).status_code == 200
