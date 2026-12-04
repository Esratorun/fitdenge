"""Saat (clock) bağımlılığı – AS-05, STP §5.3 (tek clock, testlerde sabitlenir).

Uygulamada şimdiki zaman yalnızca bu modüldeki Clock üzerinden okunur
(FastAPI bağımlılığı: ``get_clock``). Testlerde ``FixedClock`` ile sabitlenir
(STP §5.3, T0 = 08.12.2026 10:00 Europe/Istanbul).

Veritabanında zamanlar UTC saklanır; iş kuralları (BR-01, BR-05, BR-06, BR-08,
BR-13) Istanbul saatine çevrilerek değerlendirilir (TC-U-107, TC-U-108).
"""

from datetime import UTC, date, datetime, timedelta
from typing import Protocol, runtime_checkable
from zoneinfo import ZoneInfo

from fastapi import Request

ISTANBUL = ZoneInfo("Europe/Istanbul")


@runtime_checkable
class Clock(Protocol):
    """Şimdiki zamanı veren arabirim."""

    def now(self) -> datetime:
        """Europe/Istanbul saat dilimli şimdiki zaman."""
        ...


def _require_aware(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Saat dilimi bilgisi olmayan zaman kabul edilmez")
    return value


def to_utc(value: datetime) -> datetime:
    """Saat dilimli bir zamanı UTC'ye çevirir (veritabanına yazmadan önce)."""
    return _require_aware(value).astimezone(UTC)


def to_istanbul(value: datetime) -> datetime:
    """Saat dilimli bir zamanı Europe/Istanbul'a çevirir (iş kuralları için)."""
    return _require_aware(value).astimezone(ISTANBUL)


def local_date(value: datetime) -> date:
    """Bir anın Europe/Istanbul takvim günü (V-08)."""
    return to_istanbul(value).date()


def today(clock: Clock) -> date:
    """Saate göre Istanbul'daki bugünün tarihi (BR-08, V-08)."""
    return local_date(clock.now())


class SystemClock:
    """Gerçek sistem saati; her zaman Europe/Istanbul döner."""

    def now(self) -> datetime:
        return datetime.now(ISTANBUL)


class FixedClock:
    """Testler için sabitlenebilir saat.

    Saat dilimi verilmeyen zaman Europe/Istanbul kabul edilir.
    """

    def __init__(self, value: datetime) -> None:
        self._now = self._normalize(value)

    @staticmethod
    def _normalize(value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=ISTANBUL)
        return value.astimezone(ISTANBUL)

    def now(self) -> datetime:
        return self._now

    def set(self, value: datetime) -> None:
        """Saati verilen ana taşır."""
        self._now = self._normalize(value)

    def advance(self, delta: timedelta) -> None:
        """Saati ileri (negatifse geri) alır; mutlak zaman üzerinden hesaplanır."""
        self._now = (self._now.astimezone(UTC) + delta).astimezone(ISTANBUL)


def get_clock(request: Request) -> Clock:
    """FastAPI bağımlılığı: uygulamaya verilmiş saat."""
    return request.app.state.clock
