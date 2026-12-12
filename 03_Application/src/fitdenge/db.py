"""Veritabanı bağlantısı – CO-02, NFR-08.

SQLite'ta yabancı anahtar denetimi bağlantı başına kapalı gelir; her bağlantıda
``PRAGMA foreign_keys=ON`` çalıştırılır. Migration'lar ise ``migration_connection``
ile denetim kapalıyken çalışır (batch kipinde veri kaybını önlemek için).
Oturumlar FastAPI bağımlılığı olarak verilir (``get_db``).

``begin_write``: "denetle, sonra yaz" yarışlarına karşı (BR-07 yeniden başvuru – BUG-003; BR-04
kontenjan – UC-04 5b, NFR-08) işlem SQLite'ta ``BEGIN IMMEDIATE`` ile açılır: yazma kilidi
denetimden ÖNCE alınır, aynı anda gelen ikinci istek ilk işlem bitene kadar bekler
(``sqlite3`` varsayılan bekleme süresi 5 sn) ve denetimi güncel veriyle yapar.

``tr_search_key``: SQLite ``lower()`` yalnızca ASCII küçültür; Türkçe duyarlı arama anahtarı
(FR-20, V-55, Issue #22) her bağlantıya SQL fonksiyonu olarak kaydedilir.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from fastapi import Request
from sqlalchemy import Connection, Engine, create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker

from fitdenge.core.text import SQL_FUNCTION_NAME, search_key


def _enable_sqlite_foreign_keys(dbapi_connection: Any, connection_record: Any) -> None:
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
    finally:
        cursor.close()
    # V-55: Türkçe duyarlı arama anahtarı (deterministic: aynı girdi aynı sonuç).
    dbapi_connection.create_function(SQL_FUNCTION_NAME, 1, search_key, deterministic=True)


def create_db_engine(database_url: str) -> Engine:
    """Motoru oluşturur; SQLite ise yabancı anahtar denetimini açar."""
    is_sqlite = database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    engine = create_engine(database_url, connect_args=connect_args)
    if is_sqlite:
        event.listen(engine, "connect", _enable_sqlite_foreign_keys)
    return engine


class ForeignKeyViolationError(RuntimeError):
    """Migration sonrası ``PRAGMA foreign_key_check`` ihlal buldu (CO-02)."""


@contextmanager
def migration_connection(engine: Engine) -> Iterator[Connection]:
    """Migration'lar için yabancı anahtar denetimi kapalı SQLite bağlantısı (CO-02, NFR-08).

    Alembic'in SQLite batch kipi tabloyu yeniden oluşturup eskisini DROP eder; denetim
    açıkken DROP, ON DELETE CASCADE ile bağlı satırları da siler. Bu yüzden migration
    denetim kapalıyken çalışır; çıkışta ``PRAGMA foreign_key_check`` ihlal bulursa
    ``ForeignKeyViolationError`` fırlatılır. Bağlantı havuza dönmeden denetim yeniden
    açılır. PRAGMA bir işlem (transaction) içinde etkisiz olduğu için işlem dışında
    çalıştırılır.
    """
    with engine.connect() as connection:
        connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
        connection.commit()
        try:
            yield connection
            violations = connection.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
            connection.rollback()
        finally:
            connection.exec_driver_sql("PRAGMA foreign_keys=ON")
            connection.commit()
        if violations:
            tables = sorted({str(row[0]) for row in violations})
            raise ForeignKeyViolationError(
                f"Migration sonrası yabancı anahtar ihlali: {', '.join(tables)}"
            )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Uygulamanın oturum fabrikası."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def check_database(engine: Engine) -> None:
    """Veritabanına basit bir sorgu gönderir; erişilemezse istisna fırlatır."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


def begin_write(session: Session) -> None:
    """Yazma işlemini kilitle başlatır (BUG-003, UC-04 5b, NFR-08).

    Oturumda açık bir veritabanı işlemi olmamalıdır (yalnızca okuma yapılmış olabilir:
    ``sqlite3`` okumada işlem açmaz). Kilit ``commit`` veya ``rollback`` ile bırakılır.
    """
    if session.get_bind().dialect.name == "sqlite":
        session.execute(text("BEGIN IMMEDIATE"))


def get_db(request: Request) -> Iterator[Session]:
    """FastAPI bağımlılığı: istek başına bir oturum."""
    session_factory: sessionmaker[Session] = request.app.state.session_factory
    with session_factory() as session:
        yield session
