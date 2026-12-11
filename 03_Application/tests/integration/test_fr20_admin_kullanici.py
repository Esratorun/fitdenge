"""FR-20 admin kullanıcı yönetimi – entegrasyon (Test_Design §3.5): TC-I-59..TC-I-66.

İzlenen: FR-20, FR-01, FR-09, BR-01, BR-02, NFR-04, NFR-05, NFR-06, NFR-08, AC-01.2, AC-01.4,
V-16, V-49, V-50. Saat T0 = 08.12.2026 10:00 (Europe/Istanbul) sabittir.
"""

from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.models import ApplicationStatus, ExpertApplication, Subscription, User, UserRole
from fitdenge.services.admin_users import (
    ACTIVE_SUBSCRIPTION_MESSAGE,
    ALREADY_PASSIVE_MESSAGE,
    PASSIVE_ACCOUNT_MESSAGE,
    SELF_DELETE_MESSAGE,
    USER_NOT_FOUND,
)
from fitdenge.services.auth import INVALID_CREDENTIALS_MESSAGE
from fitdenge.services.registration import EMAIL_TAKEN_MESSAGE, KVKK_REQUIRED, UNDERAGE_MESSAGE
from tests.conftest import T0
from tests.factories import (
    BASE_EXPERT_FIELDS,
    BASE_PASSWORD,
    CLIENT_EMAIL,
    add_subscription,
    approved_expert,
    login,
    login_admin,
    make_user,
    registration,
    session_count,
    user_count,
)

pytestmark = pytest.mark.integration

NEW_PASSWORD = "Yeni2026sifre"


def new_client_body(**changes: Any) -> dict[str, Any]:
    """V-49: kayıtla aynı alanlar; KVKK kutusu admin'in beyanıdır."""
    return registration(**{"email": "yeni@ornek.com", "fullName": "Yeni Danışan", **changes})


def new_expert_body(role: str = "COACH", **changes: Any) -> dict[str, Any]:
    return {
        **new_client_body(email="yeni.uzman@ornek.com", role=role),
        **BASE_EXPERT_FIELDS,
        **changes,
    }


def edit_body(user: User, **changes: Any) -> dict[str, Any]:
    body = {
        "fullName": "Düzenlenmiş Ad",
        "email": user.email,
        "birthDate": "1990-01-01",
        "heightCm": 180,
        "weightKg": "72.5",
    }
    return {**body, **changes}


def _user(db: Session, email: str) -> User:
    db.expire_all()
    return db.scalars(select(User).where(User.email == email)).one()


# --------------------------------------------------------------------------- Ekle (V-49)
def test_tc_i_59_admin_danisan_ekler_kayit_kurallariyla(
    client: TestClient, db_session: Session
) -> None:
    """FR-20, V-49: 201; KVKK rıza anı admin'in beyan anı (Clock T0); şifre bcrypt (cost 12);
    kişi kendi şifresiyle girer ve Bugün'e yönlenir (UI-02). Yanıtta şifre yok."""
    login_admin(client, db_session)
    response = client.post("/admin/users", json=new_client_body(email="Yeni@Ornek.com"))
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "yeni@ornek.com"  # V-16
    assert body["role"] == "USER" and body["active"] is True and body["profile"] is None
    assert body["applicationStatus"] is None
    assert body["createdAt"] == "2026-12-08T10:00:00+03:00"
    assert "password" not in response.text and "$2b$" not in response.text
    user = _user(db_session, "yeni@ornek.com")
    assert user.kvkk_consent_at == T0
    assert user.password_hash.startswith("$2b$12$")  # NFR-04: cost ≥ 10
    client.cookies.clear()
    assert login(client, "yeni@ornek.com").json()["homePath"] == "/bugun"


def test_tc_i_60_admin_uzman_ekler_belgesiz_approved(
    client: TestClient, db_session: Session
) -> None:
    """V-49: uzman belgesiz ve doğrudan APPROVED (karar veren admin); listede ve uzman
    listesinde görünür (BR-02); girişte Danışanlarım (UI-02)."""
    admin = login_admin(client, db_session)
    response = client.post("/admin/users", json=new_expert_body(monthlyFee="600.50"))
    assert response.status_code == 201
    body = response.json()
    assert body["applicationStatus"] == "APPROVED"
    assert body["profile"] == {
        "specialtyDescription": "Klinik beslenme",
        "bio": BASE_EXPERT_FIELDS["bio"],
        "monthlyFee": "600.50",
    }
    user = _user(db_session, "yeni.uzman@ornek.com")
    application = db_session.scalars(
        select(ExpertApplication).where(ExpertApplication.user_id == user.id)
    ).one()
    assert application.status == ApplicationStatus.APPROVED
    assert application.decided_by_id == admin.id and application.decided_at == T0
    listed = client.get("/admin/users?role=COACH").json()["users"]
    assert [u["email"] for u in listed] == ["yeni.uzman@ornek.com"]
    client.cookies.clear()
    assert login(client, "yeni.uzman@ornek.com").json()["homePath"] == "/danisanlarim"
    make_user(db_session, CLIENT_EMAIL)
    client.cookies.clear()
    login(client, CLIENT_EMAIL)
    assert [e["id"] for e in client.get("/experts").json()["experts"]] == [user.id]


@pytest.mark.parametrize(
    ("changes", "field", "message"),
    [
        ({"kvkkConsent": False}, "kvkkConsent", KVKK_REQUIRED),
        ({"birthDate": "2008-12-09"}, "birthDate", UNDERAGE_MESSAGE),  # BR-01: 18. yaş yarın
        ({"role": "ADMIN"}, "role", "Rol Kullanıcı, Diyetisyen veya Spor Koçu olmalı"),
        ({"password": "kisa1"}, "password", "Şifre 8-64 karakter olmalı"),
        ({"heightCm": 99}, "heightCm", "Boy 100-250 cm arasında olmalı"),
        ({"fullName": "   "}, "fullName", "Ad soyad zorunludur"),
    ],
)
def test_tc_i_61_ekle_gecersiz_alan_400_kayit_yok(
    client: TestClient, db_session: Session, changes: dict[str, Any], field: str, message: str
) -> None:
    """FR-20, NFR-06: kayıtla aynı doğrulama ve mesajlar; hesap oluşmaz."""
    login_admin(client, db_session)
    before = user_count(db_session)
    response = client.post("/admin/users", json=new_client_body(**changes))
    assert response.status_code == 400
    assert response.json()["fieldErrors"][field] == message
    assert user_count(db_session) == before


def test_tc_i_61_uzman_alanlari_ve_kayitli_eposta(client: TestClient, db_session: Session) -> None:
    """FR-09 alanları zorunlu (belge alanı yok); kayıtlı e-posta büyük harfle bile 409 (AC-01.2)."""
    login_admin(client, db_session)
    response = client.post("/admin/users", json=new_expert_body(bio="kısa", monthlyFee="99.99"))
    assert response.status_code == 400
    assert set(response.json()["fieldErrors"]) == {"bio", "monthlyFee"}
    make_user(db_session, "var@ornek.com")
    taken = client.post("/admin/users", json=new_client_body(email="VAR@ornek.com"))
    assert taken.status_code == 409
    assert taken.json() == {
        "code": "EMAIL_TAKEN",
        "message": EMAIL_TAKEN_MESSAGE,
        "fieldErrors": {"email": EMAIL_TAKEN_MESSAGE},
    }


# --------------------------------------------------------------------------- Düzenle
def test_tc_i_62_duzenle_alanlar_guncellenir_rol_degismez(
    client: TestClient, db_session: Session
) -> None:
    """FR-20: ad, e-posta, doğum, boy, kilo; uzmanda ücret (FR-12: mevcut abonelik ücreti aynı).
    Rol / şifre gövdede 400 (NFR-06); başka hesabın e-postası 409."""
    login_admin(client, db_session)
    expert = approved_expert(db_session)
    customer = make_user(db_session, CLIENT_EMAIL)
    subscription = add_subscription(db_session, customer, expert)
    body = edit_body(
        expert,
        email="Yeni.Uzman@ornek.com",
        specialtyDescription="Sporcu",
        bio=BASE_EXPERT_FIELDS["bio"],
        monthlyFee="900",
    )
    response = client.put(f"/admin/users/{expert.id}", json=body)
    assert response.status_code == 200
    out = response.json()
    assert (out["fullName"], out["email"], out["heightCm"], out["weightKg"]) == (
        "Düzenlenmiş Ad",
        "yeni.uzman@ornek.com",
        180,
        "72.5",
    )
    assert out["profile"]["monthlyFee"] == "900.00" and out["role"] == "DIETITIAN"
    db_session.expire_all()
    assert db_session.get(Subscription, subscription.id).monthly_fee == Decimal("750.00")
    extra = client.put(f"/admin/users/{customer.id}", json={**edit_body(customer), "role": "COACH"})
    assert extra.status_code == 400 and extra.json()["fieldErrors"] == {
        "role": "Bu alan kabul edilmiyor."
    }
    clash = client.put(
        f"/admin/users/{customer.id}", json=edit_body(customer, email="yeni.uzman@ornek.com")
    )
    assert clash.status_code == 409 and clash.json()["code"] == "EMAIL_TAKEN"
    under = client.put(
        f"/admin/users/{customer.id}", json=edit_body(customer, birthDate="2008-12-09")
    )
    assert under.json()["fieldErrors"] == {"birthDate": UNDERAGE_MESSAGE}
    assert _user(db_session, CLIENT_EMAIL).role == UserRole.USER


# --------------------------------------------------------------------------- Şifre ata (V-50)
def test_tc_i_63_sifre_ata_eski_oturumlar_kapanir(
    client: TestClient, db_session: Session, caplog: pytest.LogCaptureFixture
) -> None:
    """V-50: 204, gövde yok; yeni şifreyle giriş, eskiyle 401; kişinin oturumları silinir;
    şifre yanıta ve log'a yazılmaz; kısa şifre 400 (FR-01)."""
    customer = make_user(db_session, CLIENT_EMAIL)
    login(client, CLIENT_EMAIL)
    login_admin(client, db_session)
    sessions = session_count(db_session)
    assert client.put(f"/admin/users/{customer.id}/password", json={"password": "kisa"}).json()[
        "fieldErrors"
    ] == {"password": "Şifre 8-64 karakter olmalı"}
    with caplog.at_level("DEBUG"):
        response = client.put(
            f"/admin/users/{customer.id}/password", json={"password": NEW_PASSWORD}
        )
    assert response.status_code == 204 and response.content == b""
    assert NEW_PASSWORD not in caplog.text
    assert session_count(db_session) == sessions - 1  # danışanın oturumu kapandı
    assert _user(db_session, CLIENT_EMAIL).password_hash.startswith("$2b$12$")
    client.cookies.clear()
    assert login(client, CLIENT_EMAIL).status_code == 401
    assert login(client, CLIENT_EMAIL, NEW_PASSWORD).status_code == 200


# --------------------------------------------------------------------------- Sil = pasife al (V-50)
@pytest.mark.parametrize("side", ["client", "expert"])
def test_tc_i_64_aktif_aboneligi_olan_hesap_silinemez_409(
    client: TestClient, db_session: Session, side: str
) -> None:
    """FR-20: aktif aboneliği olan danışan veya uzman 409 ACTIVE_SUBSCRIPTION; hesap aktif kalır."""
    login_admin(client, db_session)
    expert = approved_expert(db_session)
    customer = make_user(db_session, CLIENT_EMAIL)
    add_subscription(db_session, customer, expert)
    target = customer if side == "client" else expert
    response = client.delete(f"/admin/users/{target.id}")
    assert response.status_code == 409
    assert response.json() == {
        "code": "ACTIVE_SUBSCRIPTION",
        "message": ACTIVE_SUBSCRIPTION_MESSAGE,
        "fieldErrors": {},
    }
    assert _user(db_session, target.email).is_active is True


def test_tc_i_65_pasife_alinan_hesap_oturumu_silinir_giris_401(
    client: TestClient, db_session: Session
) -> None:
    """V-50: süresi dolmuş aboneliği olan uzman pasife alınır (geçmiş abonelik kaydı korunur);
    oturumları silinir, açık oturumu 401 alır; giriş AC-01.4 ile aynı 401; uzman listesinden
    çıkar, abone olma 404; ikinci silme 409; düzenleme ve şifre atama 409."""
    expert = approved_expert(db_session)
    customer = make_user(db_session, CLIENT_EMAIL)
    old = add_subscription(db_session, customer, expert, started_at=T0 - timedelta(days=31))
    expert_client = TestClient(client.app)
    assert login(expert_client, expert.email).status_code == 200
    login_admin(client, db_session)
    response = client.delete(f"/admin/users/{expert.id}")
    assert response.status_code == 200
    assert response.json()["active"] is False
    db_session.expire_all()
    assert db_session.get(Subscription, old.id).status.value == "EXPIRED"  # kayıt korunur
    assert expert_client.get("/me").status_code == 401  # oturum silindi
    failed = login(TestClient(client.app), expert.email)
    assert failed.status_code == 401
    assert failed.json() == {
        "code": "INVALID_CREDENTIALS",
        "message": INVALID_CREDENTIALS_MESSAGE,
        "fieldErrors": {},
    }
    again = client.delete(f"/admin/users/{expert.id}")
    assert again.status_code == 409 and again.json()["message"] == ALREADY_PASSIVE_MESSAGE
    edit = client.put(f"/admin/users/{expert.id}", json=edit_body(expert))
    assert edit.status_code == 409 and edit.json()["message"] == PASSIVE_ACCOUNT_MESSAGE
    reset = client.put(f"/admin/users/{expert.id}/password", json={"password": NEW_PASSWORD})
    assert reset.status_code == 409
    statuses = client.get("/admin/users?status=PASSIVE").json()["users"]
    assert [(u["id"], u["active"]) for u in statuses] == [(expert.id, False)]
    client.cookies.clear()
    login(client, CLIENT_EMAIL)
    assert client.get("/experts").json()["experts"] == []
    assert client.post("/subscriptions", json={"expertId": expert.id}).status_code == 404


def test_tc_i_66_admin_kendini_silemez_admin_hesabi_yonetilemez(
    client: TestClient, db_session: Session
) -> None:
    """FR-20: admin kendini silemez (409 SELF_DELETE); admin hesabı ve olmayan kimlik 404;
    admin listede yer almaz."""
    admin = login_admin(client, db_session)
    other_admin = make_user(db_session, "ikinci.admin@ornek.com", role=UserRole.ADMIN)
    own = client.delete(f"/admin/users/{admin.id}")
    assert own.status_code == 409
    assert own.json() == {"code": "SELF_DELETE", "message": SELF_DELETE_MESSAGE, "fieldErrors": {}}
    for method, path in [
        ("GET", f"/admin/users/{other_admin.id}"),
        ("DELETE", f"/admin/users/{other_admin.id}"),
        ("PUT", f"/admin/users/{other_admin.id}/password"),
        ("GET", "/admin/users/9999"),
    ]:
        body = {"password": NEW_PASSWORD} if method == "PUT" else None
        response = client.request(method, path, json=body)
        assert response.status_code == 404, path
        assert response.json()["message"] == USER_NOT_FOUND
    assert client.get("/admin/users").json() == {"users": [], "nextBefore": None}
    assert _user(db_session, admin.email).is_active is True
    assert login(TestClient(client.app), admin.email, BASE_PASSWORD).status_code == 200


# --------------------------------------------------------------------------- savunma dalları
def test_fr20_danisan_duzenlenir_uzman_profili_olusmaz(
    client: TestClient, db_session: Session
) -> None:
    """FR-20: Danışan gövdesinde uzman alanı yoktur; düzenleme profil kaydı açmaz."""
    login_admin(client, db_session)
    customer = make_user(db_session, CLIENT_EMAIL)
    response = client.put(f"/admin/users/{customer.id}", json=edit_body(customer))
    assert response.status_code == 200
    assert response.json()["fullName"] == "Düzenlenmiş Ad" and response.json()["profile"] is None


def test_fr20_v16_eszamanli_ayni_eposta_veritabani_kisitiyla_409(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    """V-16, NFR-08: ön denetim yarışı kaçırsa da benzersiz indeks 409 verir, kayıt değişmez."""
    import fitdenge.services.admin_users as service

    login_admin(client, db_session)
    customer = make_user(db_session, CLIENT_EMAIL)
    make_user(db_session, "var@ornek.com")
    monkeypatch.setattr(service, "ensure_email_available", lambda *_args: None)
    monkeypatch.setattr(service, "_ensure_email_free", lambda *_args: None)
    before = user_count(db_session)
    created = client.post("/admin/users", json=new_client_body(email="var@ornek.com"))
    assert created.status_code == 409 and created.json()["code"] == "EMAIL_TAKEN"
    assert user_count(db_session) == before
    updated = client.put(
        f"/admin/users/{customer.id}", json=edit_body(customer, email="var@ornek.com")
    )
    assert updated.status_code == 409 and updated.json()["code"] == "EMAIL_TAKEN"
    assert _user(db_session, CLIENT_EMAIL).full_name != "Düzenlenmiş Ad"


def test_fr20_nfr08_silmede_beklenmeyen_hata_geri_alinir(
    db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    """NFR-08: pasife alma yarıda kalırsa hesap aktif kalır (rollback)."""
    import fitdenge.services.admin_users as service

    admin = make_user(db_session, "yonetici@ornek.com", role=UserRole.ADMIN)
    customer = make_user(db_session, CLIENT_EMAIL)

    def fail(*_args: Any) -> None:
        raise RuntimeError("enjekte hata")

    monkeypatch.setattr(service, "_close_sessions", fail)
    with pytest.raises(RuntimeError):
        service.deactivate(db_session, admin, customer.id, now=T0)
    assert _user(db_session, CLIENT_EMAIL).is_active is True


def test_v50_pasif_hesapta_kalan_oturum_401(client: TestClient, db_session: Session) -> None:
    """V-50, NFR-05: oturum kaydı bir şekilde kalsa da pasif hesap korumalı uç noktada 401."""
    customer = make_user(db_session, CLIENT_EMAIL)
    client.cookies.clear()
    assert login(client, CLIENT_EMAIL).status_code == 200
    customer.is_active = False
    db_session.commit()
    assert client.get("/me").status_code == 401
