"""Alembic ortamı – CO-02 (şema değişikliği yeni migration ile, veri korunarak).

Veritabanı adresi önce Alembic yapılandırmasındaki ``sqlalchemy.url``'den
(testler ``Config.set_main_option`` ile verir), yoksa uygulama ayarlarından
(``DATABASE_URL``) okunur. SQLite'ta ALTER kısıtları nedeniyle "batch" kipi açıktır.
"""

from logging.config import fileConfig

from alembic import context

from fitdenge.config import get_settings
from fitdenge.db import create_db_engine, migration_connection
from fitdenge.models import Base

config = context.config

if config.config_file_name is not None and config.attributes.get("configure_logger", True):
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _database_url() -> str:
    return config.get_main_option("sqlalchemy.url") or get_settings().database_url


def run_migrations_offline() -> None:
    """SQL betiği üretir (veritabanına bağlanmadan)."""
    context.configure(
        url=_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        render_as_batch=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Migration'ları veritabanına uygular.

    Yabancı anahtar denetimi migration boyunca kapalıdır; SQLite batch kipindeki
    DROP TABLE, ON DELETE CASCADE ile bağlı satırları silmesin diye. Sonunda
    ``PRAGMA foreign_key_check`` yapılır (``fitdenge.db.migration_connection``).
    """
    engine = create_db_engine(_database_url())
    with migration_connection(engine) as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=True,
        )
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
