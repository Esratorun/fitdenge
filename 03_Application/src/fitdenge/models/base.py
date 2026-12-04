"""Model tabanı ve ortak sütun yardımcıları – CO-02."""

import enum
from datetime import datetime

from sqlalchemy import Enum, MetaData
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from fitdenge.core.datetime_type import UTCDateTime

# Alembic'in SQLite "batch" işlemleri için kısıt adları sabit olmalı.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Tüm modellerin tabanı."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def enum_column(enum_cls: type[enum.Enum], name: str) -> Enum:
    """Enum'u değerleriyle TEXT + CHECK kısıtı olarak saklar (SQLite'ta native enum yok)."""
    return Enum(
        enum_cls,
        name=name,
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
        values_callable=lambda members: [member.value for member in members],
        length=max(len(member.value) for member in enum_cls),
    )


def created_at_column() -> Mapped[datetime]:
    """Kayıt oluşturma anı (UTC). Değer uygulamada Clock'tan verilir (AS-05, STP §5.3)."""
    return mapped_column(UTCDateTime(), nullable=False)
