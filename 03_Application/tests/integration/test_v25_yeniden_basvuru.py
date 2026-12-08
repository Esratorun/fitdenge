"""V-25 yeniden başvuru – BR-07, BR-09, UC-03 (normal akış 1, 2b, 4a), AC-06.3, V-08, V-11
(Test_Design §3.3, §8).

Reddedilen uzman koşullar sağlanınca ``POST /expert-applications`` ile tam başvuru gönderir
(uzmanlık, özgeçmiş, ücret, 1-3 yeni belge); hesap bilgisi istenmez. Koşul sağlanmazsa 409,
başvuru oluşmaz ve profil değişmez. Profil güncellemesi ve başvuru tek transaction'dadır.

Senaryo saati: kayıt ve ret T0 = 08.12.2026 10:00; yeniden başvuru 15.12.2026'dan itibaren.
"""

from datetime import datetime, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.config import Settings
from fitdenge.core.clock import ISTANBUL, FixedClock
from fitdenge.models import ApplicationDocument, ApplicationStatus, ExpertProfile, User, UserRole
from tests.factories import (
    ADMIN_EMAIL,
    BASE_EXPERT_FIELDS,
    EXPERT_EMAIL,
    application_count,
    latest_application,
    login,
    login_admin,
    pdf_document,
    reapply,
    register,
    register_expert,
    stored_files,
)

pytestmark = pytest.mark.integration

NEW_FIELDS: dict[str, Any] = {
    "specialtyDescription": "Sporcu beslenmesi",
    "bio": "Sporcu beslenmesi ve diyabet alanında on iki yıllık deneyime sahip bir diyetisyenim.",
    "monthlyFee": "900.50",
}
OLD_PROFILE = (
    BASE_EXPERT_FIELDS["specialtyDescription"],
    BASE_EXPERT_FIELDS["bio"],
    "750.00",
)


def _profile(db: Session) -> tuple[str, str, str]:
    db.expire_all()
    profile = db.scalars(select(ExpertProfile)).one()
    return profile.specialty_description, profile.bio, str(profile.monthly_fee)


def _admin(client: TestClient, db: Session) -> None:
    """Admin oturumu: ilk seferde admin oluşturulur, sonra yeniden giriş yapılır."""
    if db.scalar(select(User).where(User.role == UserRole.ADMIN)) is None:
        login_admin(client, db)
        return
    client.cookies.clear()
    assert login(client, ADMIN_EMAIL).status_code == 200


def _reject_latest(client: TestClient, db: Session) -> None:
    """Admin en son başvuruyu reddeder; ardından uzman oturumuna dönülür."""
    application_id = latest_application(db).id
    _admin(client, db)
    response = client.post(
        f"/admin/applications/{application_id}/reject", json={"reason": "Belge okunaklı değil."}
    )
    assert response.status_code == 200
    client.cookies.clear()
    assert login(client, EXPERT_EMAIL).status_code == 200


@pytest.fixture
def rejected(client: TestClient, db_session: Session) -> None:
    """T0'da kayıt olmuş ve T0'da reddedilmiş uzman (oturum açık)."""
    assert register_expert(client).status_code == 201
    _reject_latest(client, db_session)


def _at(clock: FixedClock, day: int, hour: int = 0, minute: int = 0) -> None:
    clock.set(datetime(2026, 12, day, hour, minute, tzinfo=ISTANBUL))


def _reapply(client: TestClient, **kwargs: Any) -> Response:
    documents = kwargs.pop("documents", [pdf_document(name="yeni-diploma.pdf")])
    return reapply(client, documents=documents, **{**NEW_FIELDS, **kwargs})


@pytest.mark.usefixtures("rejected")
def test_v25_ret_arti_6_gun_409_profil_ve_basvuru_degismez(
    client: TestClient, db_session: Session, fixed_clock: FixedClock, settings: Settings
) -> None:
    """V-25: 7 gün dolmadan yeniden başvuru → ret; profildeki eski değerler aynen kalır."""
    _at(fixed_clock, 14, 23, 59)
    files_before = stored_files(settings.upload_dir)
    response = _reapply(client)
    assert response.status_code == 409
    assert response.json() == {
        "code": "REAPPLY_TOO_EARLY",
        "message": "Yeniden başvuru 15.12.2026 tarihinden itibaren yapılabilir",
        "fieldErrors": {},
    }
    assert application_count(db_session) == 1
    assert _profile(db_session) == OLD_PROFILE
    assert stored_files(settings.upload_dir) == files_before


@pytest.mark.usefixtures("rejected")
def test_v25_ret_arti_7_gun_yeni_pending_basvuru_ve_profil_guncellenir(
    client: TestClient, db_session: Session, fixed_clock: FixedClock, settings: Settings
) -> None:
    _at(fixed_clock, 15)
    documents = [pdf_document(1024, "yeni-diploma.pdf"), pdf_document(2048, "sertifika.pdf")]
    response = _reapply(client, documents=documents)
    assert response.status_code == 201
    body = response.json()
    assert (body["status"], body["message"]) == ("PENDING", "Başvurunuz incelemede")
    assert body["applicationCount"] == 2
    assert body["submittedAt"] == "2026-12-15T00:00:00+03:00"
    assert body["profile"] == NEW_FIELDS
    assert _profile(db_session) == tuple(NEW_FIELDS.values())
    # Her başvuru kendi belgeleriyle saklanır; eski başvurunun belgesi yerinde kalır.
    new = latest_application(db_session)
    names = db_session.scalars(
        select(ApplicationDocument.original_filename)
        .where(ApplicationDocument.application_id == new.id)
        .order_by(ApplicationDocument.id)
    ).all()
    assert names == ["yeni-diploma.pdf", "sertifika.pdf"]
    assert len(stored_files(settings.upload_dir)) == 3


@pytest.mark.usefixtures("rejected")
def test_v25_br07_ucuncu_basvurudan_sonra_dorduncu_409(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    _at(fixed_clock, 15)
    assert _reapply(client).status_code == 201  # 2. başvuru
    _reject_latest(client, db_session)
    _at(fixed_clock, 22)
    assert _reapply(client).status_code == 201  # 3. başvuru
    _reject_latest(client, db_session)
    _at(fixed_clock, 31)
    response = _reapply(client, monthlyFee="1200")
    assert response.status_code == 409
    assert response.json()["message"] == "En fazla 3 başvuru yapılabilir; başvuru hakkınız bitti"
    assert application_count(db_session) == 3
    assert _profile(db_session)[2] == "900.50"
    status = client.get("/me/application").json()
    assert status["reapplyBlock"] == "En fazla 3 başvuru yapılabilir; başvuru hakkınız bitti"
    assert status["applicationCount"] == 3


def test_v25_pending_varken_yeniden_basvuru_409(client: TestClient, db_session: Session) -> None:
    assert register_expert(client).status_code == 201
    response = _reapply(client)
    assert response.status_code == 409
    assert response.json()["code"] == "APPLICATION_PENDING"
    assert application_count(db_session) == 1
    assert _profile(db_session) == OLD_PROFILE
    assert client.get("/me/application").json()["reapplyBlock"] == (
        "İncelemede bir başvurunuz var; yeni başvuru yapılamaz"
    )


def test_v25_approved_uzman_yeniden_basvuramaz_409(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    assert register_expert(client).status_code == 201
    application_id = latest_application(db_session).id
    login_admin(client, db_session)
    client.post(f"/admin/applications/{application_id}/approve")
    client.cookies.clear()
    login(client, EXPERT_EMAIL)
    fixed_clock.advance(timedelta(days=30))
    response = _reapply(client)
    assert response.status_code == 409
    assert response.json()["code"] == "ALREADY_APPROVED"
    assert latest_application(db_session).status == ApplicationStatus.APPROVED


@pytest.mark.usefixtures("rejected")
@pytest.mark.parametrize("count", [0, 4])
def test_v25_br09_sifir_ve_dort_belge_400_profil_degismez(
    client: TestClient, db_session: Session, fixed_clock: FixedClock, count: int
) -> None:
    _at(fixed_clock, 15)
    documents = [pdf_document(1024, f"belge{i}.pdf") for i in range(count)]
    response = _reapply(client, documents=documents)
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {"documents": "En az 1, en fazla 3 belge yüklenmeli"}
    assert application_count(db_session) == 1
    assert _profile(db_session) == OLD_PROFILE


@pytest.mark.usefixtures("rejected")
def test_v25_hesap_bilgisi_gonderilemez(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    _at(fixed_clock, 15)
    response = _reapply(client, email="baska@ornek.com", password="Denge2026")
    assert response.status_code == 400
    assert set(response.json()["fieldErrors"]) == {"email", "password"}
    assert application_count(db_session) == 1


@pytest.mark.usefixtures("rejected")
def test_v25_tek_transaction_belge_kaydinda_hata_olursa_profil_degismez(
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Profil yazıldıktan ve belge diske kaydedildikten sonra hata: hepsi geri alınır."""
    import fitdenge.api.experts as api

    real = api.create_application

    def failing(*args: Any, **kwargs: Any) -> Any:
        real(*args, **kwargs)
        raise RuntimeError("benzetilmiş veritabanı hatası")

    monkeypatch.setattr(api, "create_application", failing)
    _at(fixed_clock, 15)
    files_before = stored_files(settings.upload_dir)
    response = _reapply(client)
    assert response.status_code == 500
    assert "benzetilmiş" not in response.text  # NFR-06: ayrıntı kullanıcıya gösterilmez
    assert application_count(db_session) == 1
    assert _profile(db_session) == OLD_PROFILE
    assert stored_files(settings.upload_dir) == files_before


def test_nfr05_danisan_yeniden_basvuru_yapamaz_403(client: TestClient, db_session: Session) -> None:
    register(client)
    assert _reapply(client).status_code == 403
    assert client.get("/me/application").status_code == 403
    assert application_count(db_session) == 0


# --------------------------------------------------------------------------- PR #9 notu 4
@pytest.mark.parametrize(
    ("approve", "code"), [(False, "APPLICATION_PENDING"), (True, "ALREADY_APPROVED")]
)
def test_br07_bekleyen_veya_onayli_uzmanda_alan_hatasindan_once_409(
    client: TestClient, db_session: Session, approve: bool, code: str
) -> None:
    """PR #9 notu 4, BR-07, SRS 6.3 (APPROVED son durum), V-11: bekleyen veya onaylı uzmanın
    geçersiz alanlı ve belgesiz yeniden başvurusu 400 değil 409 alır; hiçbir şey yazılmaz."""
    assert register_expert(client).status_code == 201
    if approve:
        application_id = latest_application(db_session).id
        login_admin(client, db_session)
        client.post(f"/admin/applications/{application_id}/approve")
        client.cookies.clear()
        login(client, EXPERT_EMAIL)
    response = _reapply(client, documents=[], bio="kısa", monthlyFee="5")
    assert response.status_code == 409
    assert response.json()["code"] == code
    assert response.json()["fieldErrors"] == {}
    assert application_count(db_session) == 1
    assert _profile(db_session) == OLD_PROFILE


# --------------------------------------------------------------------------- PR #12 onay notu 3
@pytest.mark.usefixtures("rejected")
def test_br07_ret_arti_7_gun_dolmamis_reddedilmis_uzmanda_alan_hatasindan_once_409(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    """PR #12 onay notu 3, BR-07, AC-06.3, UC-03 2b, V-11: ret + 7 gün dolmamışken geçersiz alanlı
    ve belgesiz istek 400 değil 409 REAPPLY_TOO_EARLY alır; hiçbir şey yazılmaz."""
    _at(fixed_clock, 14, 23, 59)
    response = _reapply(client, documents=[], bio="kısa", monthlyFee="5")
    assert response.status_code == 409
    assert (response.json()["code"], response.json()["fieldErrors"]) == ("REAPPLY_TOO_EARLY", {})
    assert application_count(db_session) == 1
    assert _profile(db_session) == OLD_PROFILE


@pytest.mark.usefixtures("rejected")
def test_br07_hakki_biten_reddedilmis_uzmanda_alan_hatasindan_once_409(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    """PR #12 onay notu 3, BR-07 (3/3 hak), V-11: geçersiz alanlı ve belgesiz istek 409
    APPLICATION_LIMIT alır; başvuru sayısı ve profil değişmez."""
    for day in (15, 22):
        _at(fixed_clock, day)
        assert _reapply(client).status_code == 201
        _reject_latest(client, db_session)
    _at(fixed_clock, 31)
    response = _reapply(client, documents=[], bio="kısa", monthlyFee="5")
    assert response.status_code == 409
    assert (response.json()["code"], response.json()["fieldErrors"]) == ("APPLICATION_LIMIT", {})
    assert application_count(db_session) == 3
    assert _profile(db_session)[2] == "900.50"
