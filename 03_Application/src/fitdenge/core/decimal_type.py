"""Ondalık değerler – BR-12, R-09, CLAUDE.md kural 4.

SQLite ``Numeric`` sütunlarını kayan nokta (REAL) olarak saklar; bu BR-12'nin
"float yerine decimal" kuralını bozar (R-09). ``DecimalText`` değeri TEXT
olarak saklar ve ``Decimal`` döndürür. ``float`` değer kabul edilmez.

Yuvarlama yardımcıları BR-12'deki half-up kuralını uygular
(TC-U-09..TC-U-12, TC-U-105, TC-U-106).
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from sqlalchemy import String
from sqlalchemy.engine import Dialect
from sqlalchemy.types import TypeDecorator

ONE_DECIMAL = Decimal("0.1")
TWO_DECIMALS = Decimal("0.01")
WHOLE = Decimal("1")


def to_decimal(value: Decimal | int | str) -> Decimal:
    """Değeri Decimal'e çevirir; float ve geçersiz değerleri reddeder (BR-12)."""
    if isinstance(value, bool | float):
        raise TypeError("Kalori, makro ve para değerlerinde float kullanılamaz")
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, int | str):
        try:
            result = Decimal(value)
        except InvalidOperation as exc:
            raise ValueError(f"Geçersiz ondalık değer: {value!r}") from exc
    else:
        raise TypeError(f"Desteklenmeyen tür: {type(value).__name__}")
    if not result.is_finite():
        raise ValueError(f"Geçersiz ondalık değer: {value!r}")
    return result


def round_half_up(value: Decimal | int | str, quantum: Decimal) -> Decimal:
    """Verilen basamağa yarım yukarı (ROUND_HALF_UP) yuvarlar."""
    return to_decimal(value).quantize(quantum, rounding=ROUND_HALF_UP)


def round_one_decimal(value: Decimal | int | str) -> Decimal:
    """Bir ondalığa half-up (BR-12: besin kalorisi ve makrolar). 4.05 → 4.1."""
    return round_half_up(value, ONE_DECIMAL)


def round_whole(value: Decimal | int | str) -> int:
    """Tam sayıya half-up (BR-12: yakılan kalori; V-12: yüzdeler). 112.5 → 113."""
    return int(round_half_up(value, WHOLE))


class DecimalText(TypeDecorator[Decimal]):
    """Decimal değeri TEXT olarak saklayan sütun tipi (R-09).

    ``scale`` en fazla kaç ondalık basamağa izin verildiğini belirtir; daha fazla
    basamaklı değer sessizce yuvarlanmaz, hata verir (yuvarlama iş katmanında,
    BR-12 kuralıyla yapılır). Değer her zaman ``scale`` basamakla yazılır.
    """

    impl = String(32)
    cache_ok = True

    def __init__(self, scale: int = 1) -> None:
        super().__init__()
        if scale < 0:
            raise ValueError("scale negatif olamaz")
        self.scale = scale
        self._quantum = Decimal(1).scaleb(-scale)

    def process_bind_param(self, value: Decimal | int | str | None, dialect: Dialect) -> str | None:
        if value is None:
            return None
        number = to_decimal(value)
        quantized = number.quantize(self._quantum)
        if quantized != number:
            raise ValueError(f"{number} en fazla {self.scale} ondalık basamak içerebilir")
        return format(quantized, "f")

    def process_result_value(self, value: str | None, dialect: Dialect) -> Decimal | None:
        if value is None:
            return None
        return Decimal(value)

    def __repr__(self) -> str:
        return f"DecimalText(scale={self.scale})"
