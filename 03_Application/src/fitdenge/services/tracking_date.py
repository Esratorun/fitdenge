"""Takip kaydı tarihi – BR-08, V-08, AC-05.4 (UC-01 5a/5b).

Takip kayıtları (öğün, su, egzersiz; M6'da program işareti) gelecek tarihe girilemez
ve bugünden en fazla 7 gün geçmişe kadar eklenip düzenlenebilir. "Gün" Europe/Istanbul takvim
günüdür; "bugün" saat (clock) bağımlılığından gelir (V-08, AS-05, TC-U-107).
"""

from datetime import date, timedelta

from fitdenge.core.errors import ValidationAppError

# AC-05.4 mesajı birebir; geçmiş sınırı mesajları AC üslubunda (V-07).
FUTURE_DATE_MESSAGE = "Gelecek tarihe kayıt girilemez"
TOO_OLD_MESSAGE = "En fazla 7 gün öncesine kadar kayıt girilebilir"
LOCKED_MESSAGE = "7 günden eski kayıt düzenlenemez veya silinemez"

MAX_DAYS_BACK = 7


def earliest_date(today: date) -> date:
    """BR-08: kayıt girilebilecek en eski gün (bugün − 7)."""
    return today - timedelta(days=MAX_DAYS_BACK)


def check_tracking_date(entry_date: date, today: date) -> date:
    """BR-08: bugün..bugün−7 geçerli; aksi halde ``ValueError`` (Türkçe mesaj)."""
    if entry_date > today:
        raise ValueError(FUTURE_DATE_MESSAGE)
    if entry_date < earliest_date(today):
        raise ValueError(TOO_OLD_MESSAGE)
    return entry_date


def is_editable(entry_date: date, today: date) -> bool:
    """BR-08: mevcut kayıt yalnızca tarihi bugün..bugün−7 aralığındaysa düzenlenir/silinir."""
    return earliest_date(today) <= entry_date <= today


def check_entry_date(entry_date: date, today: date) -> None:
    """BR-08 API biçimi: geçersiz tarih 400, alan ``entryDate`` (öğün, su, egzersiz; UI-04)."""
    try:
        check_tracking_date(entry_date, today)
    except ValueError as exc:
        raise ValidationAppError(str(exc), field_errors={"entryDate": str(exc)}) from None


def ensure_editable(entry_date: date, today: date) -> None:
    """BR-08: 7 günden eski kayıt düzenlenemez / silinemez → 400, alan ``entryDate``."""
    if not is_editable(entry_date, today):
        raise ValidationAppError(LOCKED_MESSAGE, field_errors={"entryDate": LOCKED_MESSAGE})
