"""Veritabanı bağlantısı – CO-02, NFR-08.

SQLite'ta yabancı anahtar denetimi bağlantı başına kapalı gelir; her bağlantıda
``PRAGMA foreign_keys=ON`` çalıştırılır. Oturumlar FastAPI bağımlılığı olarak
verilir (``get_db``).
"""

from collections.abc import Iterator
from typing import Any

from fastapi import Request
from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker


def _enable_sqlite_foreign_keys(dbapi_connection: Any, connection_record: Any) -> None:
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
    finally:
        cursor.close()


def create_db_engine(database_url: str) -> Engine:
    """Motoru oluşturur; SQLite ise yabancı anahtar denetimini açar."""
    is_sqlite = database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    engine = create_engine(database_url, connect_args=connect_args)
    if is_sqlite:
        event.listen(engine, "connect", _enable_sqlite_foreign_keys)
    return engine


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Uygulamanın oturum fabrikası."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def check_database(engine: Engine) -> None:
    """Veritabanına basit bir sorgu gönderir; erişilemezse istisna fırlatır."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


def get_db(request: Request) -> Iterator[Session]:
    """FastAPI bağımlılığı: istek başına bir oturum."""
    session_factory: sessionmaker[Session] = request.app.state.session_factory
    with session_factory() as session:
        yield session
