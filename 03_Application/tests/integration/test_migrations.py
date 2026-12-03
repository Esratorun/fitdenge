"""Alembic migration'ları – CLAUDE.md kural 9, CO-02.

upgrade head → şema modelle birebir; downgrade base → tablolar silinir; tekrar upgrade.
"""

from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import inspect, text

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


def test_kural9_upgrade_head_tum_tablolari_olusturur(alembic_config: Config) -> None:
    command.upgrade(alembic_config, "head")
    url = alembic_config.get_main_option("sqlalchemy.url")
    assert url is not None
    assert _tables(url) == set(Base.metadata.tables) | {"alembic_version"}


def test_kural9_migration_sonrasi_sema_modelle_ayni(alembic_config: Config) -> None:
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


def test_kural9_downgrade_base_ve_tekrar_upgrade(alembic_config: Config) -> None:
    url = alembic_config.get_main_option("sqlalchemy.url")
    assert url is not None
    command.upgrade(alembic_config, "head")
    command.downgrade(alembic_config, "base")
    assert _tables(url) == {"alembic_version"}
    command.upgrade(alembic_config, "head")
    assert _tables(url) == set(Base.metadata.tables) | {"alembic_version"}
