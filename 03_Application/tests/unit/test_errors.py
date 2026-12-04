"""Hata yanıtı yardımcıları – SRS 5.2, NFR-06, V-05, V-07, V-10, V-11."""

import pytest

from fitdenge.core.errors import (
    DEFAULT_FIELD_MESSAGE,
    AppError,
    ConflictError,
    ForbiddenError,
    GatewayTimeoutError,
    NotFoundError,
    PayloadTooLargeError,
    ServiceUnavailableError,
    UnauthorizedError,
    ValidationAppError,
    error_body,
    field_errors_from_validation,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("error_cls", "status", "code"),
    [
        (ValidationAppError, 400, "VALIDATION_ERROR"),
        (UnauthorizedError, 401, "UNAUTHORIZED"),
        (ForbiddenError, 403, "FORBIDDEN"),
        (NotFoundError, 404, "NOT_FOUND"),
        (ConflictError, 409, "CONFLICT"),
        (PayloadTooLargeError, 413, "PAYLOAD_TOO_LARGE"),
        (ServiceUnavailableError, 503, "SERVICE_UNAVAILABLE"),
        (GatewayTimeoutError, 504, "TIMEOUT"),
    ],
)
def test_srs52_yardimci_istisnalarin_kod_ve_durumu(
    error_cls: type[AppError], status: int, code: str
) -> None:
    error = error_cls()
    assert error.status_code == status
    assert error.code == code
    assert error.message  # Türkçe varsayılan mesaj
    assert error.field_errors == {}


def test_srs52_istisna_mesaj_kod_ve_alan_hatasi_ozellestirilebilir() -> None:
    error = ConflictError(
        "Aynı anda tek diyetisyen aboneliğiniz olabilir",
        code="SUBSCRIPTION_ROLE_TAKEN",
        field_errors={"expertId": "Seçilemez"},
    )
    assert error.message == "Aynı anda tek diyetisyen aboneliğiniz olabilir"
    assert error.code == "SUBSCRIPTION_ROLE_TAKEN"
    assert error.field_errors == {"expertId": "Seçilemez"}
    assert str(error) == error.message


def test_srs52_hata_govdesi_bicimi() -> None:
    assert error_body("X", "Mesaj") == {"code": "X", "message": "Mesaj", "fieldErrors": {}}
    assert error_body("X", "M", {"a": "b"})["fieldErrors"] == {"a": "b"}


def test_nfr06_alan_adi_istek_bolumu_olmadan_yazilir() -> None:
    errors = [
        {"type": "missing", "loc": ("body", "weight"), "msg": "Field required"},
        {"type": "int_parsing", "loc": ("query", "date"), "msg": "x"},
        {"type": "string_too_long", "loc": ("body", "items", 0, "name"), "msg": "x"},
    ]
    assert field_errors_from_validation(errors) == {
        "weight": "Bu alan zorunludur.",
        "date": "Tam sayı olmalı.",
        "items.0.name": "Değer çok uzun.",
    }


def test_v07_ozel_dogrulayici_mesaji_birebir_kullanilir() -> None:
    """CLAUDE.md kural 3: AC mesajı (ör. AC-02.3) olduğu gibi aktarılır."""
    errors = [
        {
            "type": "value_error",
            "loc": ("body", "quantity"),
            "msg": "Value error, Miktar 1-2000 g arasında olmalı",
            "ctx": {"error": ValueError("Miktar 1-2000 g arasında olmalı")},
        }
    ]
    assert field_errors_from_validation(errors) == {"quantity": "Miktar 1-2000 g arasında olmalı"}


def test_v07_bilinmeyen_hata_turu_genel_turkce_mesaj_alir() -> None:
    errors = [
        {"type": "bilinmeyen_tur", "loc": ("body", "x"), "msg": "x"},
        {"type": "value_error", "loc": ("body", "y"), "msg": "x", "ctx": {}},
    ]
    assert field_errors_from_validation(errors) == {
        "x": DEFAULT_FIELD_MESSAGE,
        "y": DEFAULT_FIELD_MESSAGE,
    }


def test_nfr06_ayni_alandaki_ilk_hata_kullanilir_ve_bos_konum_body_olur() -> None:
    errors = [
        {"type": "missing", "loc": ("body", "email"), "msg": "x"},
        {"type": "string_type", "loc": ("body", "email"), "msg": "x"},
        {"type": "missing", "loc": ("body",), "msg": "x"},
    ]
    assert field_errors_from_validation(errors) == {
        "email": "Bu alan zorunludur.",
        "body": "Bu alan zorunludur.",
    }


def test_nfr06_bozuk_json_hatasi_karakter_konumu_yerine_body_anahtarina_baglanir() -> None:
    """PR#2 inceleme bulgusu 1: FastAPI bozuk JSON'da gerçek konumu ("body", 1) verir."""
    errors = [{"type": "json_invalid", "loc": ("body", 1), "msg": "x", "ctx": {"error": "x"}}]
    assert field_errors_from_validation(errors) == {"body": "Geçersiz JSON gövdesi."}
