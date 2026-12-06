"""Uzman başvurusu durum geçişi – TC-I-51, TC-I-52; FR-09, UI-02, UC-03 4a, V-04, V-08
(Test_Design §4.2).

M1'de yönlendirme kısmı, M4'te kalan kısım eklendi (tamamlandı): PENDING veya REJECTED uzman
giriş yapınca ana sayfası "Başvuru durumu" (``/basvuru-durumu``) olur; ekranda durum ve
REJECTED'de gerekçe ile yeniden başvuru tarihi (ret günü + 7, V-08) görünür; uzman sayfaları
(Danışanlarım, ``GET /experts/me/clients``) 403'tür (``require_approved_expert``, V-04).
TC-I-48..TC-I-50, TC-U-96, TC-U-97: ``test_fr09_fr10_uzman_basvurusu.py``.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import ApplicationStatus, UserRole
from fitdenge.services.auth import HOME_APPLICATION
from fitdenge.services.experts import UNDER_REVIEW_MESSAGE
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


def _expert_pages_forbidden(client: TestClient) -> None:
    response = client.get("/experts/me/clients")  # Danışanlarım (V-04)
    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"


def test_tc_i_51_pending_uzman_giris_yapar(client: TestClient, db_session: Session) -> None:
    """V-04: PENDING uzman "Başvuru durumu" ekranına yönlenir; uzman sayfaları 403."""
    assert _expert_logs_in(client, db_session, ApplicationStatus.PENDING) == HOME_APPLICATION
    assert HOME_APPLICATION == "/basvuru-durumu"
    assert client.get(HOME_APPLICATION).status_code == 200
    status = client.get("/me/application").json()
    assert (status["status"], status["message"]) == ("PENDING", UNDER_REVIEW_MESSAGE)
    assert status["rejectionReason"] is None and status["reapplyDate"] is None
    _expert_pages_forbidden(client)


def test_tc_i_52_rejected_uzman_giris_yapar(client: TestClient, db_session: Session) -> None:
    """UC-03 4a: REJECTED uzman "Başvuru durumu"nda gerekçeyi ve yeniden başvuru tarihini görür;
    uzman sayfaları 403. Ret T0 + 1 gün (09.12.2026) → yeniden başvuru 16.12.2026 (V-08)."""
    assert _expert_logs_in(client, db_session, ApplicationStatus.REJECTED) == HOME_APPLICATION
    assert client.get(HOME_APPLICATION).status_code == 200
    status = client.get("/me/application").json()
    assert status["status"] == "REJECTED"
    assert status["rejectionReason"] == "Belge okunaklı değil."
    assert status["reapplyDate"] == "2026-12-16"
    assert status["reapplyBlock"] == "Yeniden başvuru 16.12.2026 tarihinden itibaren yapılabilir"
    _expert_pages_forbidden(client)
