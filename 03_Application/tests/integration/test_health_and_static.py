"""GET /health (veritabanı kontrolü dahil) ve statik arayüz iskeleti – NFR-09, UI-01, UI-04."""

from pathlib import Path

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient

from fitdenge.config import Settings
from fitdenge.core.clock import Clock, get_clock
from fitdenge.core.logging import LOG_FILE_NAME
from fitdenge.main import create_app
from tests.conftest import T0, sqlite_url

pytestmark = pytest.mark.integration


def test_nfr09_health_uygulama_ve_veritabani_calisiyor(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_nfr09_health_veritabani_erisilemezse_503_ve_sql_detayi_yok(
    tmp_path: Path, settings: Settings
) -> None:
    broken = settings.model_copy(
        update={"database_url": sqlite_url(tmp_path / "olmayan-klasor" / "x.db")}
    )
    app = create_app(broken)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/health")
    app.state.engine.dispose()
    assert response.status_code == 503
    assert response.json() == {
        "code": "DATABASE_UNAVAILABLE",
        "message": "Veritabanına şu anda erişilemiyor.",
        "fieldErrors": {},
    }
    assert "sqlite" not in response.text.lower()
    log_text = (settings.log_dir / LOG_FILE_NAME).read_text(encoding="utf-8")
    assert "Sağlık kontrolünde veritabanı hatası" in log_text


def test_as05_uygulama_verilen_saati_bagimlilik_olarak_kullanir(client: TestClient) -> None:
    app = client.app
    route_path = "/_test/now"

    @app.get(route_path)  # type: ignore[union-attr]
    def now(clock: Clock = Depends(get_clock)) -> dict[str, str]:  # noqa: B008
        return {"now": clock.now().isoformat()}

    assert client.get(route_path).json() == {"now": T0.isoformat()}


def test_ui01_ana_sayfa_mobil_viewport_ve_ortak_dosyalar(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    html = response.text
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in html
    assert 'lang="tr"' in html
    assert "/static/css/app.css" in html
    assert "/static/js/api.js" in html


def test_ui04_statik_css_ve_js_sunulur(client: TestClient) -> None:
    css = client.get("/static/css/app.css")
    js = client.get("/static/js/api.js")
    assert css.status_code == 200
    assert "overflow-x: hidden" in css.text
    assert ".field-error" in css.text
    assert js.status_code == 200
    # UI-04: fieldErrors alanın yanında gösterilir; NFR-06: textContent ile, HTML işlenmeden.
    assert "showFieldErrors" in js.text
    assert "textContent" in js.text
    assert "innerHTML" not in js.text


def test_co02_get_db_istek_basina_oturum_verir(client: TestClient) -> None:
    from sqlalchemy import text
    from sqlalchemy.orm import Session

    from fitdenge.db import get_db

    app = client.app

    @app.get("/_test/db")  # type: ignore[union-attr]
    def db_check(session: Session = Depends(get_db)) -> dict[str, int]:  # noqa: B008
        return {"fk": session.execute(text("PRAGMA foreign_keys")).scalar_one()}

    assert client.get("/_test/db").json() == {"fk": 1}


def test_kural10_get_settings_tek_ornek_dondurur() -> None:
    from fitdenge.config import get_settings

    assert get_settings() is get_settings()
