"""Hata yanıtı biçimi uçtan uca – SRS 5.2, NFR-06, NFR-09, V-11.

Testler uygulamaya yalnızca test amaçlı uç noktalar ekler; iş mantığı içermez.
"""

import re
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.exc import OperationalError

from fitdenge.config import Settings
from fitdenge.core.errors import GENERIC_ERROR_MESSAGE, VALIDATION_MESSAGE, ConflictError
from fitdenge.core.logging import LOG_FILE_NAME

pytestmark = pytest.mark.integration


class _Ornek(BaseModel):
    model_config = ConfigDict(extra="forbid")

    weight: int = Field(ge=30, le=300)
    name: str = Field(min_length=1)
    quantity: int

    @field_validator("quantity")
    @classmethod
    def _quantity(cls, value: int) -> int:
        if not 1 <= value <= 2000:
            raise ValueError("Miktar 1-2000 g arasında olmalı")
        return value


@pytest.fixture
def test_app(app: FastAPI) -> FastAPI:
    @app.post("/_test/validate")
    def validate(body: _Ornek) -> dict[str, str]:
        return {"ok": "evet"}

    @app.get("/_test/items/{item_id}")
    def item(item_id: int) -> dict[str, int]:
        return {"id": item_id}

    @app.get("/_test/conflict")
    def conflict() -> None:
        raise ConflictError("İşlem mevcut durumla çakışıyor.", code="ALREADY_CANCELLED")

    @app.get("/_test/crash")
    def crash() -> None:
        raise RuntimeError("SELECT password_hash FROM users WHERE id = 1")

    @app.get("/_test/db-crash")
    def db_crash() -> None:
        raise OperationalError("SELECT * FROM users", {}, Exception("no such table: users"))

    return app


@pytest.fixture
def test_client(test_app: FastAPI, client: TestClient) -> TestClient:
    return client


def _assert_error_shape(body: dict) -> None:
    assert set(body) == {"code", "message", "fieldErrors"}
    assert isinstance(body["fieldErrors"], dict)


def test_nfr06_dogrulama_hatasi_422_yerine_400_ve_alan_mesajlari(test_client: TestClient) -> None:
    response = test_client.post(
        "/_test/validate", json={"weight": 29, "quantity": 2001, "fazla": 1}
    )
    assert response.status_code == 400
    body = response.json()
    _assert_error_shape(body)
    assert body["code"] == "VALIDATION_ERROR"
    assert body["message"] == VALIDATION_MESSAGE
    assert body["fieldErrors"] == {
        "weight": "Değer çok küçük.",
        "name": "Bu alan zorunludur.",
        "quantity": "Miktar 1-2000 g arasında olmalı",
        "fazla": "Bu alan kabul edilmiyor.",
    }


def test_nfr06_tur_hatasi_400(test_client: TestClient) -> None:
    """TC-N-18 (altyapı): sayı yerine metin → 400, 500 değil."""
    response = test_client.post(
        "/_test/validate", json={"weight": "yetmiş", "name": "a", "quantity": 1}
    )
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {"weight": "Tam sayı olmalı."}


def test_nfr06_bozuk_json_400(test_client: TestClient) -> None:
    response = test_client.post(
        "/_test/validate", content=b"{bozuk", headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400
    body = response.json()
    _assert_error_shape(body)
    # PR#2 inceleme bulgusu 1: FastAPI konumu ("body", <karakter konumu>) verir;
    # hata bir alana değil gövdenin tamamına bağlanır (NFR-06, UI-04).
    assert body["fieldErrors"] == {"body": "Geçersiz JSON gövdesi."}


def test_nfr06_yol_parametresi_hatasi_400(test_client: TestClient) -> None:
    response = test_client.get("/_test/items/abc")
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {"item_id": "Tam sayı olmalı."}


def test_v11_uygulama_istisnasi_kendi_kodu_ve_mesajiyla_doner(test_client: TestClient) -> None:
    response = test_client.get("/_test/conflict")
    assert response.status_code == 409
    assert response.json() == {
        "code": "ALREADY_CANCELLED",
        "message": "İşlem mevcut durumla çakışıyor.",
        "fieldErrors": {},
    }


@pytest.mark.parametrize(
    ("method", "path", "status", "code"),
    [("get", "/olmayan-adres", 404, "NOT_FOUND"), ("delete", "/health", 405, "METHOD_NOT_ALLOWED")],
)
def test_srs52_cerceve_http_hatalari_ayni_bicimde(
    test_client: TestClient, method: str, path: str, status: int, code: str
) -> None:
    response = getattr(test_client, method)(path)
    assert response.status_code == status
    body = response.json()
    _assert_error_shape(body)
    assert body["code"] == code


@pytest.mark.parametrize("path", ["/_test/crash", "/_test/db-crash"])
def test_nfr09_beklenmeyen_hatada_500_genel_mesaj_stack_trace_ve_sql_yok(
    test_client: TestClient, settings: Settings, path: str
) -> None:
    """TC-N-22 (altyapı): yanıtta stack trace/SQL yok; log'da zaman damgalı kayıt var."""
    response = test_client.get(path)
    assert response.status_code == 500
    assert response.json() == {
        "code": "INTERNAL_ERROR",
        "message": GENERIC_ERROR_MESSAGE,
        "fieldErrors": {},
    }
    for forbidden in (
        "Traceback",
        "SELECT",
        "users",
        "RuntimeError",
        "OperationalError",
        "File ",
        ".py",
    ):
        assert forbidden not in response.text

    log_text = Path(settings.log_dir, LOG_FILE_NAME).read_text(encoding="utf-8")
    assert re.search(
        rf"\d{{4}}-\d{{2}}-\d{{2}}T\d{{2}}:\d{{2}}:\d{{2}}\.\d{{3}}\+03:00 ERROR "
        rf"fitdenge\.errors Beklenmeyen hata: GET {re.escape(path)}",
        log_text,
    )
    assert "Traceback" in log_text
