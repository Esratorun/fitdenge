"""Alembic migration'ları – CO-02 (şema değişikliği yeni migration ile).

upgrade head → şema modelle birebir; downgrade base → tablolar silinir; tekrar upgrade.
"""

from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from fitdenge.db import create_db_engine
from fitdenge.models import Base
from tests.conftest import APP_DIR, sqlite_url

pytestmark = pytest.mark.integration


@pytest.fixture
def alembic_config(tmp_path: Path) -> Config:
    config = Config(str(APP_DIR / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", sqlite_url(tmp_path / "migration.db"))
    config.attributes["configure_logger"] = False
    return config


def _tables(url: str) -> set[str]:
    engine = create_db_engine(url)
    try:
        return set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def test_co02_upgrade_head_tum_tablolari_olusturur(alembic_config: Config) -> None:
    command.upgrade(alembic_config, "head")
    url = alembic_config.get_main_option("sqlalchemy.url")
    assert url is not None
    assert _tables(url) == set(Base.metadata.tables) | {"alembic_version"}


def test_co02_migration_sonrasi_sema_modelle_ayni(alembic_config: Config) -> None:
    command.upgrade(alembic_config, "head")
    url = alembic_config.get_main_option("sqlalchemy.url")
    assert url is not None
    engine = create_db_engine(url)
    try:
        with engine.connect() as connection:
            diff = compare_metadata(MigrationContext.configure(connection), Base.metadata)
            partial_indexes = connection.execute(
                text(
                    "SELECT name, sql FROM sqlite_master "
                    "WHERE type = 'index' AND sql LIKE '%WHERE%'"
                )
            ).all()
    finally:
        engine.dispose()
    assert diff == []
    # BR-03 ve BR-07 kısmi tekil indeksleri migration'da da vardır.
    names = {name: sql for name, sql in partial_indexes}
    assert "status = 'ACTIVE'" in names["uq_subscriptions_active_client_expert"]
    assert "status = 'ACTIVE'" in names["uq_subscriptions_active_client_role"]
    assert "status = 'PENDING'" in names["uq_expert_applications_one_pending"]


def test_co02_downgrade_base_ve_tekrar_upgrade(alembic_config: Config) -> None:
    url = alembic_config.get_main_option("sqlalchemy.url")
    assert url is not None
    command.upgrade(alembic_config, "head")
    command.downgrade(alembic_config, "base")
    assert _tables(url) == {"alembic_version"}
    command.upgrade(alembic_config, "head")
    assert _tables(url) == set(Base.metadata.tables) | {"alembic_version"}


def test_v15_migration_0002_uzmanlik_aciklamasini_veriyi_koruyarak_ayirir(
    alembic_config: Config,
) -> None:
    """V-15: 0001'deki ``specialty`` verisi 0002'de ``specialty_description`` olur."""
    url = alembic_config.get_main_option("sqlalchemy.url")
    assert url is not None
    command.upgrade(alembic_config, "0001")
    engine = create_db_engine(url)
    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "INSERT INTO users (id, full_name, email, password_hash, role, birth_date, "
                    "height_cm, weight_kg, kvkk_consent_at, created_at) VALUES (1, 'Uzman', "
                    "'uzman@ornek.com', 'h', 'DIETITIAN', '1990-01-01', 170, '60.0', "
                    "'2026-12-08 07:00:00', '2026-12-08 07:00:00')"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO expert_profiles (user_id, specialty, bio, monthly_fee) "
                    "VALUES (1, 'Klinik beslenme', 'Özgeçmiş', '750.00')"
                )
            )
        command.upgrade(alembic_config, "head")
        with engine.connect() as connection:
            columns = {c["name"] for c in inspect(connection).get_columns("expert_profiles")}
            value = connection.execute(
                text("SELECT specialty_description FROM expert_profiles WHERE user_id = 1")
            ).scalar_one()
        assert "specialty" not in columns
        assert value == "Klinik beslenme"

        command.downgrade(alembic_config, "0001")
        with engine.connect() as connection:
            value = connection.execute(
                text("SELECT specialty FROM expert_profiles WHERE user_id = 1")
            ).scalar_one()
        assert value == "Klinik beslenme"
    finally:
        engine.dispose()


def _insert_user(connection, user_id: int, email: str) -> None:
    connection.execute(
        text(
            "INSERT INTO users (id, full_name, email, password_hash, role, birth_date, "
            "height_cm, weight_kg, kvkk_consent_at, created_at) VALUES (:id, 'Kullanıcı', "
            ":email, 'h', 'USER', '1990-01-01', 170, '60.0', '2026-12-08 07:00:00', "
            "'2026-12-08 07:00:00')"
        ),
        {"id": user_id, "email": email},
    )


def test_v16_migration_0003_eposta_nocase_veriyi_ve_bagli_satirlari_korur(
    alembic_config: Config,
) -> None:
    """V-16 (PR#2 inceleme sorusu 8): 0003 users.email'i COLLATE NOCASE yapar.

    users tablosu batch kipinde yeniden oluşturulur; ON DELETE CASCADE ile bağlı
    user_sessions satırı korunmalıdır (PR#2 inceleme bulgusu 5, CO-02, NFR-08).
    """
    url = alembic_config.get_main_option("sqlalchemy.url")
    assert url is not None
    command.upgrade(alembic_config, "0002")
    engine = create_db_engine(url)
    try:
        with engine.begin() as connection:
            _insert_user(connection, 1, "ali@ornek.com")
            connection.execute(
                text(
                    "INSERT INTO user_sessions (user_id, token_hash, created_at) "
                    "VALUES (1, :token, '2026-12-08 07:00:00')"
                ),
                {"token": "a" * 64},
            )
        command.upgrade(alembic_config, "head")
        with engine.connect() as connection:
            assert connection.execute(text("SELECT COUNT(*) FROM user_sessions")).scalar_one() == 1
            assert (
                connection.execute(
                    text("SELECT email FROM users WHERE email = 'ALI@ornek.com'")
                ).scalar_one()
                == "ali@ornek.com"
            )
        with pytest.raises(IntegrityError, match="users.email"), engine.begin() as connection:
            _insert_user(connection, 2, "Ali@Ornek.com")

        command.downgrade(alembic_config, "0002")
        with engine.begin() as connection:
            _insert_user(connection, 2, "Ali@Ornek.com")  # 0002'de büyük/küçük harf duyarlı
            assert connection.execute(text("SELECT COUNT(*) FROM user_sessions")).scalar_one() == 1
    finally:
        engine.dispose()
