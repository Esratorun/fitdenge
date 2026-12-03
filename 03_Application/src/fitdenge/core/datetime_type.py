"""UTC zaman sütun tipi – AS-05, CLAUDE.md kural 5.

Zamanlar veritabanında UTC saklanır. Yazarken saat dilimi bilgisi zorunludur
(saat dilimsiz zaman, hangi dilimde olduğu belirsiz olduğundan reddedilir);
okurken UTC saat dilimli ``datetime`` döner. İş kuralları ``core.clock.to_istanbul``
ile Istanbul saatine çevrilerek değerlendirilir.
"""

from datetime import UTC, datetime

from sqlalchemy import DateTime
from sqlalchemy.engine import Dialect
from sqlalchemy.types import TypeDecorator


class UTCDateTime(TypeDecorator[datetime]):
    """Saat dilimli datetime'ı UTC olarak saklar, UTC olarak döndürür."""

    impl = DateTime(timezone=False)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Veritabanına saat dilimi bilgisi olmayan zaman yazılamaz")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        return value.replace(tzinfo=UTC)
