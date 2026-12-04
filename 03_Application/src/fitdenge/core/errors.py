"""Tek biçimli hata yanıtı – SRS 5.2, NFR-06, NFR-09.

Tüm hatalar ``{code, message, fieldErrors}`` gövdesiyle döner:

* FastAPI'nin varsayılan 422 doğrulama hatası 400'e çevrilir; ``fieldErrors``
  alan adı → Türkçe mesaj sözlüğüdür (NFR-06, UI-04, V-07).
* Beklenmeyen hatada 500 ve genel mesaj döner; stack trace ve SQL detayı yanıtta
  yer almaz, zaman damgasıyla log'a yazılır (NFR-09).
* 401/403/404/409/413/503/504 için yardımcı istisnalar vardır
  (NFR-05, V-05, V-10, V-11).
"""

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("fitdenge.errors")

GENERIC_ERROR_MESSAGE = "Beklenmeyen bir hata oluştu. Lütfen daha sonra tekrar deneyin."
VALIDATION_MESSAGE = "Gönderilen bilgiler geçersiz."
DEFAULT_FIELD_MESSAGE = "Geçersiz değer."

# Pydantic hata türü → Türkçe alan mesajı (V-07: AC'de metni olmayan mesajlar).
_FIELD_MESSAGES: dict[str, str] = {
    "missing": "Bu alan zorunludur.",
    "extra_forbidden": "Bu alan kabul edilmiyor.",
    "json_invalid": "Geçersiz JSON gövdesi.",
    "string_type": "Metin olmalı.",
    "string_too_short": "Değer çok kısa.",
    "string_too_long": "Değer çok uzun.",
    "int_type": "Tam sayı olmalı.",
    "int_parsing": "Tam sayı olmalı.",
    "int_from_float": "Tam sayı olmalı.",
    "decimal_type": "Sayı olmalı.",
    "decimal_parsing": "Sayı olmalı.",
    "decimal_max_places": "Ondalık basamak sayısı fazla.",
    "float_type": "Sayı olmalı.",
    "float_parsing": "Sayı olmalı.",
    "bool_type": "Doğru/yanlış değeri olmalı.",
    "bool_parsing": "Doğru/yanlış değeri olmalı.",
    "date_type": "Geçerli bir tarih olmalı.",
    "date_parsing": "Geçerli bir tarih olmalı (YYYY-AA-GG).",
    "date_from_datetime_parsing": "Geçerli bir tarih olmalı (YYYY-AA-GG).",
    "enum": "İzin verilen değerlerden biri olmalı.",
    "literal_error": "İzin verilen değerlerden biri olmalı.",
    "greater_than_equal": "Değer çok küçük.",
    "less_than_equal": "Değer çok büyük.",
    "greater_than": "Değer çok küçük.",
    "less_than": "Değer çok büyük.",
    "model_attributes_type": "Geçersiz istek gövdesi.",
    "model_type": "Geçersiz istek gövdesi.",
    "dict_type": "Geçersiz istek gövdesi.",
}

# Konum listesinin başındaki istek parçaları alan adına katılmaz.
_LOCATION_PREFIXES = {"body", "query", "path", "header", "cookie", "form"}


class AppError(Exception):
    """Uygulama hatası: HTTP kodu + {code, message, fieldErrors}."""

    status_code = 400
    code = "BAD_REQUEST"
    default_message = VALIDATION_MESSAGE

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        field_errors: dict[str, str] | None = None,
    ) -> None:
        self.message = message or self.default_message
        if code is not None:
            self.code = code
        self.field_errors = dict(field_errors or {})
        super().__init__(self.message)


class ValidationAppError(AppError):
    """400 – geçersiz girdi (NFR-06). Alan hataları ``field_errors`` ile verilir."""

    status_code = 400
    code = "VALIDATION_ERROR"
    default_message = VALIDATION_MESSAGE


class UnauthorizedError(AppError):
    """401 – oturum yok veya geçersiz (NFR-05, FR-02)."""

    status_code = 401
    code = "UNAUTHORIZED"
    default_message = "Bu işlem için giriş yapmalısınız."


class ForbiddenError(AppError):
    """403 – yetkisiz rol veya başkasına ait kaynak (NFR-05)."""

    status_code = 403
    code = "FORBIDDEN"
    default_message = "Bu işlem için yetkiniz yok."


class NotFoundError(AppError):
    """404 – kaynak bulunamadı (SRS 6.1 K1)."""

    status_code = 404
    code = "NOT_FOUND"
    default_message = "Kayıt bulunamadı."


class ConflictError(AppError):
    """409 – durum veya kural çakışması (V-11, BR-03, BR-04)."""

    status_code = 409
    code = "CONFLICT"
    default_message = "İşlem mevcut durumla çakışıyor."


class PayloadTooLargeError(AppError):
    """413 – dosya boyutu aşımı (V-10)."""

    status_code = 413
    code = "PAYLOAD_TOO_LARGE"
    default_message = "Dosya boyutu sınırı aşıldı."


class ServiceUnavailableError(AppError):
    """503 – AI servisi hatası veya erişilemezlik (V-05, SRS 5.3)."""

    status_code = 503
    code = "SERVICE_UNAVAILABLE"
    default_message = "Servis şu anda kullanılamıyor. Lütfen metinle arama yapın."


class GatewayTimeoutError(AppError):
    """504 – AI servisi zaman aşımı (V-05, NFR-02)."""

    status_code = 504
    code = "TIMEOUT"
    default_message = "Servis zamanında yanıt vermedi. Lütfen metinle arama yapın."


def error_body(code: str, message: str, field_errors: dict[str, str] | None = None) -> dict:
    """SRS 5.2 hata gövdesi."""
    return {"code": code, "message": message, "fieldErrors": dict(field_errors or {})}


def _field_name(error: dict[str, Any]) -> str:
    # Bozuk JSON'da konum ("body", <karakter konumu>) gelir; karakter konumu bir alan
    # adı olmadığı için hata gövdenin tamamına ("body") bağlanır (NFR-06, UI-04).
    if error.get("type") == "json_invalid":
        return "body"
    parts = [str(part) for part in error.get("loc", ())]
    if parts and parts[0] in _LOCATION_PREFIXES:
        parts = parts[1:]
    return ".".join(parts) or "body"


def _field_message(error: dict[str, Any]) -> str:
    # Özel doğrulayıcıların (ValueError) Türkçe mesajı olduğu gibi kullanılır
    # (V-07, UI-04: AC mesajları birebir).
    if error.get("type") == "value_error":
        ctx_error = (error.get("ctx") or {}).get("error")
        if ctx_error is not None:
            return str(ctx_error)
    return _FIELD_MESSAGES.get(str(error.get("type")), DEFAULT_FIELD_MESSAGE)


def field_errors_from_validation(errors: list[dict[str, Any]]) -> dict[str, str]:
    """Pydantic hata listesini alan adı → Türkçe mesaj sözlüğüne çevirir.

    Aynı alan için birden çok hata varsa ilki kullanılır.
    """
    result: dict[str, str] = {}
    for error in errors:
        name = _field_name(error)
        result.setdefault(name, _field_message(error))
    return result


async def _app_error_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(exc.code, exc.message, exc.field_errors),
    )


async def _validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    field_errors = field_errors_from_validation(list(exc.errors()))
    return JSONResponse(
        status_code=400,
        content=error_body(ValidationAppError.code, VALIDATION_MESSAGE, field_errors),
    )


_HTTP_STATUS_ERRORS: dict[int, tuple[str, str]] = {
    401: (UnauthorizedError.code, UnauthorizedError.default_message),
    403: (ForbiddenError.code, ForbiddenError.default_message),
    404: (NotFoundError.code, NotFoundError.default_message),
    405: ("METHOD_NOT_ALLOWED", "Bu işlem bu adreste desteklenmiyor."),
    413: (PayloadTooLargeError.code, PayloadTooLargeError.default_message),
}


async def _http_error_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    code, message = _HTTP_STATUS_ERRORS.get(exc.status_code, ("HTTP_ERROR", GENERIC_ERROR_MESSAGE))
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(code, message),
        headers=getattr(exc, "headers", None),
    )


async def _unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    # NFR-09: ayrıntı yalnızca log'a (zaman damgalı); yanıtta genel mesaj.
    logger.error(
        "Beklenmeyen hata: %s %s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    return JSONResponse(
        status_code=500, content=error_body("INTERNAL_ERROR", GENERIC_ERROR_MESSAGE)
    )


def register_error_handlers(app: FastAPI) -> None:
    """Hata işleyicilerini uygulamaya ekler."""
    app.add_exception_handler(AppError, _app_error_handler)
    app.add_exception_handler(RequestValidationError, _validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, _http_error_handler)
    app.add_exception_handler(Exception, _unexpected_error_handler)
