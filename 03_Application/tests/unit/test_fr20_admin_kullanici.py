"""FR-20 admin kullanıcı yönetimi – birim (Test_Design §3.5): TC-U-114..TC-U-116.

Servis fonksiyonları doğrudan çağrılır (HTTP yok): liste filtresi ve arama, imleçli sayfalama
(V-43 kalıbı), düzenleme gövdesinin doğrulaması (FR-01, BR-01, FR-09, NFR-06).
"""

from datetime import date
from typing import Any

import pytest
from sqlalchemy.orm import Session

from fitdenge.core.errors import ValidationAppError
from fitdenge.core.text import search_key
from fitdenge.models import ApplicationStatus, User, UserRole
from fitdenge.services.admin_users import (
    PAGE_SIZE,
    AdminExpertUpdate,
    AdminUserUpdate,
    UserFilter,
    list_users,
)
from fitdenge.services.registration import UNDERAGE_MESSAGE, validate_registration
from tests.conftest import T0
from tests.factories import BASE_EXPERT_FIELDS, add_application, make_user

pytestmark = pytest.mark.unit

TODAY = date(2026, 12, 8)


def _emails(db: Session, **filters: Any) -> list[str]:
    users, _next = list_users(db, UserFilter(**filters))
    return [item.user.email for item in users]


def _named(db: Session, email: str, name: str, role: UserRole = UserRole.USER) -> User:
    user = make_user(db, email, role=role)
    user.full_name = name
    db.commit()
    return user


def test_tc_u_114_arama_rol_durum_filtresi_admin_listede_yok(db_session: Session) -> None:
    """FR-20: ad veya e-posta parçası (büyük/küçük harf duyarsız); rol; aktif/pasif; ``%`` ve
    ``_`` joker sayılmaz; admin hiçbir filtrede görünmez; uzmanın son başvuru durumu döner."""
    make_user(db_session, "admin@ornek.com", role=UserRole.ADMIN)
    _named(db_session, "ayse@ornek.com", "Ayşe Deneme")
    _named(db_session, "ali_100@ornek.com", "Ali Veli")
    coach = _named(db_session, "koc@ornek.com", "Can Koç", UserRole.COACH)
    add_application(db_session, coach, ApplicationStatus.PENDING)
    passive = _named(db_session, "pasif@ornek.com", "Pasif Kişi")
    passive.is_active = False
    db_session.commit()

    newest_first = ["pasif@ornek.com", "koc@ornek.com", "ali_100@ornek.com", "ayse@ornek.com"]
    assert _emails(db_session) == newest_first
    assert _emails(db_session, q="AYŞE") == ["ayse@ornek.com"]  # Türkçe büyük harf de eşleşir
    assert _emails(db_session, q="deneme") == ["ayse@ornek.com"]
    assert _emails(db_session, q="  KOC@  ") == ["koc@ornek.com"]  # kırpılır, e-postada arar
    assert _emails(db_session, q="%") == []
    assert _emails(db_session, q="i_1") == ["ali_100@ornek.com"]
    assert _emails(db_session, q="admin") == []
    assert _emails(db_session, role=UserRole.COACH) == ["koc@ornek.com"]
    assert _emails(db_session, active=False) == ["pasif@ornek.com"]
    assert _emails(db_session, active=True, role=UserRole.USER) == [
        "ali_100@ornek.com",
        "ayse@ornek.com",
    ]
    users, _next = list_users(db_session, UserFilter(role=UserRole.COACH))
    assert users[0].application_status == ApplicationStatus.PENDING
    assert users[0].profile is None


def test_tc_u_115_imlecli_sayfalama_20_20_5_tekrar_yok(db_session: Session) -> None:
    """FR-20, V-43 kalıbı: 45 hesap → 20 / 20 / 5; ``nextBefore`` son sayfada None; tekrar yok."""
    for index in range(2 * PAGE_SIZE + 5):
        make_user(db_session, f"kisi{index:02d}@ornek.com")
    seen: list[int] = []
    sizes = []
    before = None
    while True:
        users, before = list_users(db_session, UserFilter(before=before))
        sizes.append(len(users))
        seen += [item.user.id for item in users]
        if before is None:
            break
        assert before == seen[-1]
    assert sizes == [20, 20, 5]
    assert seen == sorted(seen, reverse=True) and len(set(seen)) == 45


def _update(payload: dict[str, Any], model: type[AdminUserUpdate] = AdminUserUpdate) -> Any:
    return validate_registration(payload, today=TODAY, model=model)


BASE_EDIT = {
    "fullName": " Yeni Ad ",
    "email": " Yeni@Ornek.com ",
    "birthDate": "2008-12-08",
    "heightCm": 100,
    "weightKg": "300",
}


@pytest.mark.parametrize(
    ("changes", "errors"),
    [
        ({"fullName": "  "}, {"fullName": "Ad soyad zorunludur"}),
        ({"email": "yanlis"}, {"email": "Geçerli bir e-posta adresi girin"}),
        ({"birthDate": "2008-12-09"}, {"birthDate": UNDERAGE_MESSAGE}),
        (
            {"heightCm": 251, "weightKg": "29.9"},
            {
                "heightCm": "Boy 100-250 cm arasında olmalı",
                "weightKg": "Kilo 30-300 kg arasında olmalı",
            },
        ),
        ({"role": "COACH"}, {"role": "Bu alan kabul edilmiyor."}),
        ({"password": "Yeni2026sifre"}, {"password": "Bu alan kabul edilmiyor."}),
    ],
)
def test_tc_u_116_duzenleme_govdesi_dogrulamasi(
    changes: dict[str, Any], errors: dict[str, str]
) -> None:
    """FR-20: düzenlemede kayıtla aynı kurallar (V-16, V-17, V-13, BR-01: bugün 18 yaş sınırda
    kabul, yarın ret); rol ve şifre bu gövdeyle değiştirilemez (NFR-06)."""
    with pytest.raises(ValidationAppError) as raised:
        _update({**BASE_EDIT, **changes})
    assert raised.value.field_errors == errors


def test_tc_u_116_gecerli_govde_kirpilir_ve_uzman_alanlari_zorunlu() -> None:
    """Sınır değerler kabul edilir, ad ve e-posta kırpılır / küçültülür; uzman gövdesinde FR-09
    alanları (V-27, V-28) zorunludur."""
    data = _update(BASE_EDIT)
    assert (data.full_name, data.email, data.birth_date) == (
        "Yeni Ad",
        "yeni@ornek.com",
        date(2008, 12, 8),
    )
    with pytest.raises(ValidationAppError) as raised:
        _update(BASE_EDIT, AdminExpertUpdate)
    assert set(raised.value.field_errors) == {"specialtyDescription", "bio", "monthlyFee"}
    expert = _update({**BASE_EDIT, **BASE_EXPERT_FIELDS, "monthlyFee": "100"}, AdminExpertUpdate)
    assert str(expert.monthly_fee) == "100.00"
    assert T0.date() == TODAY


@pytest.mark.parametrize(
    ("text", "key"),
    [
        ("İREM", "irem"),
        ("IREM", "irem"),
        ("ırem", "irem"),
        ("ÖZGE Şahin", "özge şahin"),
        ("ÇAĞLA Ü", "çağla ü"),
        ("", ""),
        (None, ""),
    ],
)
def test_v55_issue22_arama_anahtari_turkce_kucultme(text: str | None, key: str) -> None:
    """FR-20, V-55: Türkçe küçültme (I → ı, İ → i), ardından ı = i; diğer harfler korunur."""
    assert search_key(text) == key
