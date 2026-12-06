"""Ortak test fixture'ları – STP §5.3, §7.

* Sabit test saati: T0 = 08.12.2026 10:00 Europe/Istanbul (Test_Design §0.3).
* Her test geçici bir SQLite dosyası ve log klasörü kullanır.
* AI servisi ``MockFoodRecognizer`` ile verilir (CO-04).
* Ayarlar .env okunmadan, yalnızca test değerleriyle kurulur (gerçek parola yok).
"""

from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from fitdenge.config import Settings
from fitdenge.core.clock import ISTANBUL, FixedClock
from fitdenge.db import create_db_engine, create_session_factory
from fitdenge.main import create_app
from fitdenge.models import Base
from fitdenge.services.food_recognizer import MockFoodRecognizer

T0 = datetime(2026, 12, 8, 10, 0, tzinfo=ISTANBUL)
APP_DIR = Path(__file__).resolve().parents[1]

# Yalnızca testlerde kullanılan uydurma değerler (gerçek hesap değildir).
TEST_ADMIN_EMAIL = "admin@ornek.com"
TEST_ADMIN_PASSWORD = "Test-Admin-2026"
TEST_DEMO_PASSWORD = "Test-Demo-2026"


def sqlite_url(path: Path) -> str:
    return f"sqlite:///{path.as_posix()}"


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        _env_file=None,
        database_url=sqlite_url(tmp_path / "test.db"),
        log_dir=tmp_path / "logs",
        upload_dir=tmp_path / "uploads",
        admin_email=TEST_ADMIN_EMAIL,
        admin_password=TEST_ADMIN_PASSWORD,
        demo_password=TEST_DEMO_PASSWORD,
        expiry_interval_seconds=0,  # V-30: zamanlayıcı testlerde kapalı (ayrı testi var)
    )


@pytest.fixture
def engine(settings: Settings) -> Iterator[Engine]:
    engine = create_db_engine(settings.database_url)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(engine: Engine) -> Iterator[Session]:
    with create_session_factory(engine)() as session:
        yield session


@pytest.fixture
def recognizer() -> MockFoodRecognizer:
    return MockFoodRecognizer()


@pytest.fixture
def app(
    settings: Settings, engine: Engine, fixed_clock: FixedClock, recognizer: MockFoodRecognizer
) -> Iterator[FastAPI]:
    application = create_app(settings, clock=fixed_clock, food_recognizer=recognizer)
    yield application
    application.state.engine.dispose()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    # 500 yanıtının gövdesini doğrulayabilmek için sunucu istisnaları yeniden fırlatılmaz.
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.fixture
def foods(db_session: Session) -> None:
    """M2: besin veritabanı seed verisiyle doldurulur (AS-02; 285 besin, Pirinç pilavı AC-02.1)."""
    from seed.run import SeedResult, seed_foods

    seed_foods(db_session, SeedResult())
    db_session.commit()


@pytest.fixture
def mets(db_session: Session) -> None:
    """M3: SRS Ek A MET tablosu seed verisiyle yüklenir (BR-12, FR-07)."""
    from seed.run import SeedResult, seed_met_values

    seed_met_values(db_session, SeedResult())
    db_session.commit()
