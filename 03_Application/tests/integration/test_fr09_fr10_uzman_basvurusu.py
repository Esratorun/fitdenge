"""M4 uzman kaydı ve admin onayı – FR-09, FR-10, BR-02, BR-09, NFR-06, AC-06.1, AC-06.2, AC-07.1,
AC-07.2, UC-03 4a, V-04, V-06, V-10, V-11, V-29 (Test_Design §1.2, §2.9, §4.2, §6).

TC-I-48, TC-I-49: uzman listesi (FR-11) M5'te gelir; "uzman listede yok / listede" kısmı
M5'te eklenir (kısmi – kalan kısım M5). Burada durum, mesaj ve "Onaylı Uzman" bilgisi doğrulanır.
"""

from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.config import Settings
from fitdenge.models import ApplicationDocument, ApplicationStatus, ExpertProfile
from tests.factories import (
    EXPERT_EMAIL,
    MB,
    PDF_MAGIC,
    application_count,
    document_count,
    latest_application,
    login,
    login_admin,
    pdf_document,
    register_expert,
    stored_files,
    user_count,
)

pytestmark = pytest.mark.integration


def _decide(client: TestClient, application_id: int, action: str, reason: Any = None) -> Response:
    path = f"/admin/applications/{application_id}/{action}"
    return client.post(path, json={"reason": reason} if action == "reject" else None)


def _expert_pending(client: TestClient, db: Session, role: str = "DIETITIAN") -> int:
    assert register_expert(client, role).status_code == 201
    return latest_application(db).id


# --- FR-09 kayıt --------------------------------------------------------------------------
def test_tc_i_48_uzman_kaydi_pending_ve_basvurunuz_incelemede(
    client: TestClient, db_session: Session, settings: Settings
) -> None:
    """AC-06.1: 2 MB PDF, 120 karakter özgeçmiş, 750 TL → PENDING, "Başvurunuz incelemede"
    (kısmi – kalan kısım M5: uzman listesinde görünmeme FR-11 ile)."""
    response = register_expert(client)
    assert response.status_code == 201
    assert response.json()["homePath"] == "/basvuru-durumu"  # V-04
    assert response.json()["approvedExpert"] is False  # BR-02
    status = client.get("/me/application").json()
    assert status["status"] == "PENDING"
    assert status["message"] == "Başvurunuz incelemede"
    assert status["applicationCount"] == 1 and status["maxApplications"] == 3
    assert status["profile"] == {
        "specialtyDescription": "Klinik beslenme",
        "bio": status["profile"]["bio"],
        "monthlyFee": "750.00",
    }
    assert len(status["profile"]["bio"]) == 120
    # Belge kendi başvurusuyla saklanır (BR-09, V-25).
    document = db_session.scalars(select(ApplicationDocument)).one()
    assert (document.content_type, document.size_bytes) == ("application/pdf", 2 * MB)
    assert document.original_filename == "diploma.pdf"
    assert len(stored_files(settings.upload_dir)) == 1


def test_v08_basvuru_zamani_istanbul_ofsetiyle_doner(client: TestClient) -> None:
    register_expert(client)
    assert client.get("/me/application").json()["submittedAt"] == "2026-12-08T10:00:00+03:00"


@pytest.mark.parametrize("role", ["DIETITIAN", "COACH"])
def test_fr09_diyetisyen_ve_spor_kocu_kaydi(
    client: TestClient, db_session: Session, role: str
) -> None:
    assert register_expert(client, role).status_code == 201
    assert latest_application(db_session).status == ApplicationStatus.PENDING


def test_ac_06_2_alti_mb_belge_413_ve_kayit_olusmaz(
    client: TestClient, db_session: Session, settings: Settings
) -> None:
    response = register_expert(client, documents=[pdf_document(6 * MB)])
    assert response.status_code == 413
    assert response.json() == {
        "code": "PAYLOAD_TOO_LARGE",
        "message": "Dosya en fazla 5 MB olabilir",
        "fieldErrors": {"documents": "Dosya en fazla 5 MB olabilir"},
    }
    assert user_count(db_session) == 0 and application_count(db_session) == 0
    assert stored_files(settings.upload_dir) == []


@pytest.mark.parametrize("magic", [PDF_MAGIC, b"MZ\x90\x00\x03"], ids=["pdf", "exe"])
def test_tc_i_58_jpg_uzantili_pdf_exe_icerikli_belge_ret_ve_saklanmaz(
    client: TestClient, db_session: Session, settings: Settings, magic: bytes
) -> None:
    """TC-I-58 (belge kısmı, M4): içerik kontrolü; dosya saklanmaz, hesap oluşmaz."""
    fake = ("diploma.jpg", magic + b"\0" * 1024, "image/jpeg")
    response = register_expert(client, documents=[fake])
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {"documents": "Belge PDF, JPG veya PNG olmalı"}
    assert user_count(db_session) == 0 and document_count(db_session) == 0
    assert stored_files(settings.upload_dir) == []


def test_ui04_alan_ve_belge_hatalari_tek_yanitta(client: TestClient, db_session: Session) -> None:
    response = register_expert(client, documents=[], bio="kısa", monthlyFee="99")
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {
        "bio": "Özgeçmiş 50-1000 karakter olmalı",
        "monthlyFee": "Aylık ücret 100-10000 TL arasında olmalı",
        "documents": "En az 1, en fazla 3 belge yüklenmeli",
    }
    assert user_count(db_session) == 0


def test_v06_uzman_kaydinda_18_yas_ve_kvkk_kurali(client: TestClient, db_session: Session) -> None:
    response = register_expert(client, birthDate="2008-12-09", kvkkConsent=False)
    assert response.status_code == 400
    assert set(response.json()["fieldErrors"]) == {"birthDate", "kvkkConsent"}
    assert user_count(db_session) == 0


def test_fr01_kullanici_kaydi_belge_kabul_etmez(client: TestClient, db_session: Session) -> None:
    from tests.factories import _form, registration

    files = [("documents", pdf_document())]
    response = client.post("/auth/register", data=_form(registration()), files=files)
    assert response.status_code == 400
    assert response.json()["fieldErrors"]["documents"] == "Bu alan kabul edilmiyor."
    assert user_count(db_session) == 0


def test_v11_kayitli_e_posta_ile_uzman_kaydi_409_belge_kalmaz(
    client: TestClient, db_session: Session, settings: Settings
) -> None:
    assert register_expert(client).status_code == 201
    client.cookies.clear()
    response = register_expert(client)
    assert response.status_code == 409
    assert response.json()["message"] == "Bu e-posta zaten kayıtlı"
    assert document_count(db_session) == 1
    assert len(stored_files(settings.upload_dir)) == 1


# --- FR-10 onay / ret ---------------------------------------------------------------------
def test_tc_i_49_admin_onaylar_approved_ve_onayli_uzman(
    client: TestClient, db_session: Session
) -> None:
    """AC-07.1 (kısmi – kalan kısım M5: uzman listesinde görünme FR-11 ile)."""
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    response = _decide(client, application_id, "approve")
    assert response.status_code == 200
    assert response.json() == {
        "id": application_id,
        "status": "APPROVED",
        "rejectionReason": None,
        "reapplyDate": None,
    }
    client.cookies.clear()
    me = login(client, EXPERT_EMAIL).json()
    assert me["approvedExpert"] is True  # "Onaylı Uzman" rozeti (BR-02)
    assert me["homePath"] == "/danisanlarim"  # V-04
    assert client.get("/me/application").json()["approvedExpert"] is True
    assert client.get("/experts/me/clients").json() == {"clients": []}


def test_tc_i_50_admin_reddeder_uzman_gerekce_ve_tarih_gorur(
    client: TestClient, db_session: Session
) -> None:
    """UC-03 4a: 10 karakter gerekçe → REJECTED; uzman gerekçeyi ve ret + 7 günü görür."""
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    response = _decide(client, application_id, "reject", "Belge eksik")
    assert response.status_code == 200
    assert response.json()["status"] == "REJECTED"
    assert response.json()["reapplyDate"] == "2026-12-15"
    client.cookies.clear()
    assert login(client, EXPERT_EMAIL).json()["homePath"] == "/basvuru-durumu"
    status = client.get("/me/application").json()
    assert status["rejectionReason"] == "Belge eksik"
    assert status["reapplyDate"] == "2026-12-15"
    assert status["reapplyBlock"] == "Yeniden başvuru 15.12.2026 tarihinden itibaren yapılabilir"


@pytest.mark.parametrize("reason", [None, "", " " * 10, "a" * 9, "   dokuz kar   "], ids=str)
def test_tc_u_84_85_v29_kisa_gerekceyle_ret_islenmez(
    client: TestClient, db_session: Session, reason: str | None
) -> None:
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    response = _decide(client, application_id, "reject", reason)
    assert response.status_code == 400
    assert response.json() == {
        "code": "VALIDATION_ERROR",
        "message": "Gerekçe en az 10 karakter olmalı",
        "fieldErrors": {"reason": "Gerekçe en az 10 karakter olmalı"},
    }
    assert latest_application(db_session).status == ApplicationStatus.PENDING


def test_ac_07_2_govdesiz_ret_istegi_gerekce_mesaji(
    client: TestClient, db_session: Session
) -> None:
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    response = client.post(f"/admin/applications/{application_id}/reject", json={})
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {"reason": "Gerekçe en az 10 karakter olmalı"}


def test_tc_u_86_v29_gerekce_kirpilmis_saklanir(client: TestClient, db_session: Session) -> None:
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    assert _decide(client, application_id, "reject", "  Belge eksik.  ").status_code == 200
    assert latest_application(db_session).rejection_reason == "Belge eksik."


def test_tc_u_96_approved_basvuru_reddedilemez_ve_tekrar_onaylanamaz(
    client: TestClient, db_session: Session
) -> None:
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    assert _decide(client, application_id, "approve").status_code == 200
    for action, reason in (("reject", "Belge okunaklı değil."), ("approve", None)):
        response = _decide(client, application_id, action, reason)
        assert response.status_code == 409
        assert response.json()["code"] == "APPLICATION_DECIDED"
    assert latest_application(db_session).status == ApplicationStatus.APPROVED


def test_tc_u_97_rejected_basvuru_dogrudan_onaylanamaz(
    client: TestClient, db_session: Session
) -> None:
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    assert _decide(client, application_id, "reject", "Belge okunaklı değil.").status_code == 200
    response = _decide(client, application_id, "approve")
    assert response.status_code == 409
    assert response.json()["message"] == "Bu başvuru sonuçlandırılmış; yeniden işlem yapılamaz"
    assert latest_application(db_session).status == ApplicationStatus.REJECTED


def test_fr10_olmayan_basvuru_404(client: TestClient, db_session: Session) -> None:
    login_admin(client, db_session)
    assert _decide(client, 999, "approve").status_code == 404
    assert client.get("/admin/applications/999/documents/1").status_code == 404


# --- FR-10 bekleyen başvurular ve belgeler ------------------------------------------------
def test_fr10_bekleyen_basvurular_listesi_basvuran_profil_belgeler(
    client: TestClient, db_session: Session
) -> None:
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    applications = client.get("/admin/applications").json()["applications"]
    assert len(applications) == 1
    item = applications[0]
    assert item["id"] == application_id
    assert item["submittedAt"] == "2026-12-08T10:00:00+03:00"
    assert item["applicant"]["email"] == EXPERT_EMAIL
    assert item["applicant"]["role"] == "DIETITIAN"
    assert item["profile"]["monthlyFee"] == "750.00"
    [document] = item["documents"]
    assert document["filename"] == "diploma.pdf"
    assert document["url"] == f"/admin/applications/{application_id}/documents/{document['id']}"
    # Karar verilen başvuru listeden çıkar.
    _decide(client, application_id, "approve")
    assert client.get("/admin/applications").json() == {"applications": []}


def test_fr10_admin_belgeyi_tarayicida_acar(client: TestClient, db_session: Session) -> None:
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    url = client.get("/admin/applications").json()["applications"][0]["documents"][0]["url"]
    response = client.get(url)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.headers["content-disposition"].startswith("inline")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.content.startswith(PDF_MAGIC)
    assert len(response.content) == 2 * MB
    # Belge başka başvurunun adresiyle açılamaz.
    other = url.replace(f"/applications/{application_id}/", f"/applications/{application_id + 1}/")
    assert client.get(other).status_code == 404


def test_fr10_belge_baska_basvurunun_adresiyle_veya_olmayan_id_ile_404(
    client: TestClient, db_session: Session
) -> None:
    first = _expert_pending(client, db_session)
    client.cookies.clear()
    assert register_expert(client, email="ikinci@ornek.com").status_code == 201
    second = latest_application(db_session, "ikinci@ornek.com").id
    login_admin(client, db_session)
    documents = client.get("/admin/applications").json()["applications"]
    first_document = documents[0]["documents"][0]["id"]
    assert client.get(f"/admin/applications/{first}/documents/{first_document}").status_code == 200
    # Birinci başvurunun belgesi ikinci başvurunun adresiyle açılamaz.
    response = client.get(f"/admin/applications/{second}/documents/{first_document}")
    assert response.status_code == 404
    assert response.json()["message"] == "Belge bulunamadı"
    assert client.get(f"/admin/applications/{first}/documents/999").status_code == 404


def test_nfr06_kok_disina_cikan_belge_yolu_404(client: TestClient, db_session: Session) -> None:
    _expert_pending(client, db_session)
    document = db_session.scalars(select(ApplicationDocument)).one()
    document.stored_path = "../../conftest.py"
    db_session.commit()
    login_admin(client, db_session)
    url = f"/admin/applications/{document.application_id}/documents/{document.id}"
    assert client.get(url).status_code == 404


# --- V-26 aylık ücret ---------------------------------------------------------------------
@pytest.mark.parametrize(
    ("fee", "status", "stored"),
    [
        ("99", 400, "750.00"),
        ("100", 200, "100.00"),
        ("10000", 200, "10000.00"),
        ("10001", 400, "750.00"),
        ("750.555", 400, "750.00"),
        ("750,50", 400, "750.00"),
        ("abc", 400, "750.00"),
    ],
)
def test_v26_v28_ucret_sinirlari(
    client: TestClient, db_session: Session, fee: str, status: int, stored: str
) -> None:
    register_expert(client)
    response = client.put("/me/monthly-fee", json={"monthlyFee": fee})
    assert response.status_code == status
    if status == 400:
        assert set(response.json()["fieldErrors"]) == {"monthlyFee"}
    else:
        assert response.json() == {"monthlyFee": stored}
    db_session.expire_all()
    assert str(db_session.scalars(select(ExpertProfile)).one().monthly_fee) == stored


def test_v26_approved_uzman_da_ucret_degistirebilir(
    client: TestClient, db_session: Session
) -> None:
    application_id = _expert_pending(client, db_session)
    login_admin(client, db_session)
    _decide(client, application_id, "approve")
    client.cookies.clear()
    login(client, EXPERT_EMAIL)
    assert client.put("/me/monthly-fee", json={"monthlyFee": "900.50"}).json() == {
        "monthlyFee": "900.50"
    }


def test_v26_danisan_rolu_ucret_degistiremez_403(client: TestClient) -> None:
    from tests.factories import register

    register(client)
    assert client.put("/me/monthly-fee", json={"monthlyFee": "500"}).status_code == 403


def test_v26_profili_olmayan_uzman_404(client: TestClient, db_session: Session) -> None:
    from fitdenge.models import UserRole
    from tests.factories import make_user

    make_user(db_session, "profilsiz@ornek.com", role=UserRole.COACH)
    login(client, "profilsiz@ornek.com")
    assert client.put("/me/monthly-fee", json={"monthlyFee": "500"}).status_code == 404
    status = client.get("/me/application").json()
    assert (status["status"], status["profile"], status["applicationCount"]) == (None, None, 0)


def test_nfr05_belge_yalnizca_admin_acar(client: TestClient, db_session: Session) -> None:
    application_id = _expert_pending(client, db_session)
    document = db_session.scalars(select(ApplicationDocument)).one()
    url = f"/admin/applications/{application_id}/documents/{document.id}"
    assert client.get(url).status_code == 403  # başvuranın kendisi de açamaz
    client.cookies.clear()
    assert client.get(url).status_code == 401
