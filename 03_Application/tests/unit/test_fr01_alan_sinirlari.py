"""FR-01 alan sınırları (BVA) – TC-U-20..22, TC-U-111..113; NFR-06, V-13, V-17 (Test_Design §2.2).

Her geçersiz değer tek başına denenir; diğer alanlar taban kayıttan gelir. Ret, ilgili
alanın ``fieldErrors`` içinde yer almasıyla doğrulanır (V-07).
"""

import json
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from fitdenge.core.errors import ValidationAppError
from fitdenge.models import UserRole
from fitdenge.services.registration import (
    EMAIL_INVALID,
    EMAIL_REQUIRED,
    FULL_NAME_REQUIRED,
    FULL_NAME_TOO_LONG,
    KVKK_REQUIRED,
    PASSWORD_CHARACTERS,
    PASSWORD_LENGTH,
    ROLE_INVALID,
    WEIGHT_PLACES,
    RegistrationData,
    check_email,
    normalize_email,
    validate_registration,
)
from tests.factories import registration

pytestmark = pytest.mark.unit

BUGUN = date(2026, 12, 8)


def _validate(**changes: Any) -> RegistrationData:
    return validate_registration(registration(**changes), today=BUGUN)


def _errors(**changes: Any) -> dict[str, str]:
    with pytest.raises(ValidationAppError) as raised:
        _validate(**changes)
    assert raised.value.status_code == 400
    return raised.value.field_errors


def _password(length: int) -> str:
    """Harf + rakam içeren, verilen uzunlukta şifre."""
    return "a" * (length - 1) + "1"


@pytest.mark.parametrize(("length", "accepted"), [(7, False), (8, True), (64, True), (65, False)])
def test_tc_u_20_sifre_uzunlugu_7_8_64(length: int, accepted: bool) -> None:
    password = _password(length)
    assert len(password) == length
    if accepted:
        assert _validate(password=password).password == password
    else:
        assert _errors(password=password) == {"password": PASSWORD_LENGTH}


@pytest.mark.parametrize(
    ("height", "accepted"), [(99, False), (100, True), (250, True), (251, False)]
)
def test_tc_u_21_boy_99_100_250_251(height: int, accepted: bool) -> None:
    if accepted:
        assert _validate(heightCm=height).height_cm == height
    else:
        assert set(_errors(heightCm=height)) == {"heightCm"}


@pytest.mark.parametrize(
    ("weight", "accepted"), [(29, False), (30, True), (300, True), (301, False)]
)
def test_tc_u_22_kilo_29_30_300_301(weight: int, accepted: bool) -> None:
    if accepted:
        assert _validate(weightKg=weight).weight_kg == Decimal(weight)
    else:
        assert set(_errors(weightKg=weight)) == {"weightKg"}


@pytest.mark.parametrize("height", [175.5, "175.5"])
def test_tc_u_111_boy_175_5_cm_ondalik(height: object) -> None:
    """V-13: boy tam sayıdır; ondalıklı boy 400 (alan: boy)."""
    assert set(_errors(heightCm=height)) == {"heightCm"}


# Değerler hem JSON sayısı (istemci sayı gönderirse) hem metin (arayüz) olarak denenir.
@pytest.mark.parametrize("form", ["json_sayi", "metin"])
@pytest.mark.parametrize(
    ("weight", "accepted"),
    [("70.5", True), ("29.9", False), ("300.1", False), ("70.55", False)],
)
def test_tc_u_112_kilo_70_5_29_9(form: str, weight: str, accepted: bool) -> None:
    value = json.loads(weight) if form == "json_sayi" else weight
    if accepted:
        assert _validate(weightKg=value).weight_kg == Decimal(weight)
    else:
        assert set(_errors(weightKg=value)) == {"weightKg"}


def test_v13_kilo_sondaki_sifir_ondalik_sayilmaz_ve_tek_ondaliga_cevrilir() -> None:
    assert str(_validate(weightKg="70.50").weight_kg) == "70.5"
    assert str(_validate(weightKg=70).weight_kg) == "70.0"
    assert _errors(weightKg="70.55") == {"weightKg": WEIGHT_PLACES}


@pytest.mark.parametrize(
    ("password", "message"),
    [
        ("DengeDenge", PASSWORD_CHARACTERS),
        ("12345678", PASSWORD_CHARACTERS),
        ("Denge26", PASSWORD_LENGTH),
    ],
)
def test_fr01_sifre_harf_ve_rakam_kurali(password: str, message: str) -> None:
    assert _errors(password=password) == {"password": message}


def test_fr01_sifre_turkce_harfle_gecerli_ve_kirpilmaz() -> None:
    assert _validate(password=" Çığ2026 ").password == " Çığ2026 "


@pytest.mark.parametrize(
    ("email", "message"),
    [
        ("ayse.ornek.com", EMAIL_INVALID),
        ("", EMAIL_REQUIRED),
        ("   ", EMAIL_REQUIRED),
        ("ayse@ornek", EMAIL_INVALID),
        ("ay se@ornek.com", EMAIL_INVALID),
        ("a@b.com'; DROP TABLE users;--", EMAIL_INVALID),
        ("a" * 250 + "@x.com", EMAIL_INVALID),
    ],
)
def test_fr01_eposta_bicimi(email: str, message: str) -> None:
    assert _errors(email=email) == {"email": message}


def test_v16_eposta_kirpilir_ve_kucuk_harfe_cevrilir() -> None:
    assert normalize_email("  Ali@Ornek.COM ") == "ali@ornek.com"
    assert check_email("Ali@Ornek.com") == "ali@ornek.com"
    assert _validate(email=" Ayse@ORNEK.com ").email == "ayse@ornek.com"


@pytest.mark.parametrize(
    ("full_name", "stored", "message"),
    [
        ("", None, FULL_NAME_REQUIRED),  # 0 karakter
        ("   ", None, FULL_NAME_REQUIRED),  # kırpıldıktan sonra 0
        ("A", "A", None),  # 1 karakter
        ("a" * 100, "a" * 100, None),  # 100 karakter
        ("  " + "a" * 100 + "  ", "a" * 100, None),  # kırpıldıktan sonra 100
        ("a" * 101, None, FULL_NAME_TOO_LONG),  # 101 karakter
        ("  " + "a" * 101 + "  ", None, FULL_NAME_TOO_LONG),  # kırpıldıktan sonra 101
        (" Ayşe Deneme ", "Ayşe Deneme", None),
    ],
)
def test_tc_u_113_ad_soyad_kirpildiktan_sonra_0(
    full_name: str, stored: str | None, message: str | None
) -> None:
    """V-17: kırpılmış ad soyad 1–100 karakterse kabul ve kırpılmış saklanır; 0 veya 101+
    karakterse ret (fieldErrors.fullName, V-07)."""
    if message is None:
        assert _validate(fullName=full_name).full_name == stored
    else:
        assert _errors(fullName=full_name) == {"fullName": message}


@pytest.mark.parametrize("role", ["ADMIN", "Admin", "user", "", 1, None])
def test_fr01_rol_listede_olmayan_deger_reddedilir(role: object) -> None:
    assert _errors(role=role) == {"role": ROLE_INVALID}


@pytest.mark.parametrize(
    ("role", "expected"),
    [("USER", UserRole.USER), ("DIETITIAN", UserRole.DIETITIAN), ("COACH", UserRole.COACH)],
)
def test_fr01_kayit_rolleri(role: str, expected: UserRole) -> None:
    assert _validate(role=role).role is expected


@pytest.mark.parametrize("consent", [False, "false", 0])
def test_fr01_kvkk_isaretsiz_reddedilir(consent: object) -> None:
    assert _errors(kvkkConsent=consent) == {"kvkkConsent": KVKK_REQUIRED}


def test_nfr06_eksik_ve_fazladan_alan_reddedilir() -> None:
    payload = registration(isAdmin=True)
    del payload["password"]
    with pytest.raises(ValidationAppError) as raised:
        validate_registration(payload, today=BUGUN)
    assert set(raised.value.field_errors) == {"password", "isAdmin"}


def test_nfr06_snake_case_alan_adi_kabul_edilmez() -> None:
    payload = registration()
    payload["full_name"] = payload.pop("fullName")
    with pytest.raises(ValidationAppError) as raised:
        validate_registration(payload, today=BUGUN)
    assert set(raised.value.field_errors) == {"fullName", "full_name"}
