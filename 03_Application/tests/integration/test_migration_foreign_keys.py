"""Migration sırasında yabancı anahtar denetimi – CO-02, NFR-08 (veri korunur).

SQLite'ta Alembic batch işlemi tabloyu yeniden oluşturup eskisini DROP eder; FK
denetimi açıkken DROP, ON DELETE CASCADE ile bağlı satırları da siler. Migration'lar
bu yüzden FK kapalı çalışır ve sonunda ``PRAGMA foreign_key_check`` yapılır
(PR#2 inceleme bulgusu 5).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Column, Connection, Engine, String, text

from fitdenge.db import ForeignKeyViolationError, create_db_engine, migration_connection
from tests.conftest import sqlite_url

pytestmark = pytest.mark.integration


@pytest.fixture
def fk_engine(tmp_path: Path) -> Iterator[Engine]:
    engine = create_db_engine(sqlite_url(tmp_path / "fk.db"))
    with engine.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
        connection.exec_driver_sql(
            "CREATE TABLE child (id INTEGER PRIMARY KEY, "
            "parent_id INTEGER NOT NULL REFERENCES parent(id) ON DELETE CASCADE)"
        )
        connection.exec_driver_sql("INSERT INTO parent (id) VALUES (1)")
        connection.exec_driver_sql("INSERT INTO child (id, parent_id) VALUES (1, 1), (2, 1)")
    yield engine
    engine.dispose()


def _batch_recreate_parent(connection: Connection) -> None:
    """Alembic'in SQLite batch kipi: yeni tablo, kopyala, eskisini DROP et, yeniden adlandır."""
    context = MigrationContext.configure(connection)
    with Operations(context).batch_alter_table("parent", recreate="always") as batch:
        batch.add_column(Column("ad", String(10)))


def _child_count(engine: Engine) -> int:
    with engine.connect() as connection:
        return connection.execute(text("SELECT COUNT(*) FROM child")).scalar_one()


def test_co02_fk_acikken_batch_migration_bagli_satirlari_siler(fk_engine: Engine) -> None:
    """Riskin kanıtı: korumasız bağlantıda bağlı satırlar kaybolur."""
    with fk_engine.begin() as connection:
        _batch_recreate_parent(connection)
    assert _child_count(fk_engine) == 0


def test_co02_migration_baglantisinda_batch_migration_veriyi_korur(fk_engine: Engine) -> None:
    with migration_connection(fk_engine) as connection, connection.begin():
        _batch_recreate_parent(connection)
    assert _child_count(fk_engine) == 2


def test_co02_migration_sonrasi_fk_denetimi_yeniden_acik(fk_engine: Engine) -> None:
    with migration_connection(fk_engine) as connection:
        assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 0
    with fk_engine.connect() as connection:
        assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 1


def test_co02_migration_sonrasi_fk_ihlali_hata_verir(fk_engine: Engine) -> None:
    with (
        pytest.raises(ForeignKeyViolationError, match="child"),
        migration_connection(fk_engine) as connection,
    ):
        connection.exec_driver_sql("INSERT INTO child (id, parent_id) VALUES (3, 99)")
        connection.commit()
