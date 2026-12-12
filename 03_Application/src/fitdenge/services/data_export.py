"""Verilerimi indir – FR-21 (CR-01, SRS eki), NFR-05, NFR-06, V-56..V-60.

Kullanıcı kendi öğün (FR-03, FR-05), su (FR-06) ve egzersiz (FR-07) kayıtlarını tek bir CSV
dosyası olarak indirir (KVKK veri sahibinin erişim hakkı).

* Yalnızca oturumdaki kullanıcının kayıtları okunur; kullanıcı kimliği parametresi yoktur.
* Tarih aralığı isteğe bağlıdır; BR-08'in 7 gün geçmiş sınırı uygulanmaz (okuma işlemi, V-56).
* Biçim (V-57): UTF-8 BOM, ayraç ``;``, ondalık virgül, tarih GG.AA.YYYY, kayıt zamanı
  GG.AA.YYYY SS:DD (Europe/Istanbul), satır sonu CRLF.
* Yapı (V-58): tek dosya, "Kayıt türü" sütunu; türe uymayan hücre boş. Sıra tarihe göre eskiden
  yeniye, aynı günde öğün → su → egzersiz, tür içinde kayıt zamanına göre.
* CSV injection (NFR-06, V-59): ``=``, ``+``, ``-`` veya ``@`` ile başlayan metin hücresinin başına
  ``'`` eklenir; Excel hücreyi formül olarak çalıştırmaz.
* Kalori ve makrolar saklandığı Decimal değerle yazılır (BR-12); float kullanılmaz.
"""

import csv
import io
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from fitdenge.core.clock import to_istanbul
from fitdenge.core.errors import NotFoundError, ValidationAppError
from fitdenge.models import Food, MealItem, User, WaterLog, Workout
from fitdenge.services.meals import MEAL_LABELS
from fitdenge.services.workouts import WORKOUT_LABELS

# V-07 üslubunda mesajlar (AC'de metin yok; V-56, V-60).
RANGE_MESSAGE = "Başlangıç tarihi bitiş tarihinden sonra olamaz"
NO_RECORDS_MESSAGE = "Seçilen aralıkta indirilecek kayıt bulunamadı"

COLUMNS = (
    "Kayıt türü",
    "Tarih",
    "Kayıt zamanı",
    "Öğün",
    "Besin / egzersiz",
    "Miktar (g)",
    "Su (ml)",
    "Süre (dk)",
    "Kalori (kcal)",
    "Protein (g)",
    "Karbonhidrat (g)",
    "Yağ (g)",
)
KIND_MEAL, KIND_WATER, KIND_WORKOUT = "Öğün", "Su", "Egzersiz"
_KIND_ORDER = {KIND_MEAL: 0, KIND_WATER: 1, KIND_WORKOUT: 2}
# Metin hücreleri (Kayıt türü, Öğün, Besin / egzersiz): CSV injection kaçışı yalnızca bunlara.
_TEXT_COLUMNS = (0, 3, 4)
FORMULA_PREFIXES = ("=", "+", "-", "@")

BOM = "﻿"
DELIMITER = ";"
LINE_END = "\r\n"

Cell = str | int | Decimal | None


@dataclass(frozen=True)
class ExportRow:
    """CSV'nin bir satırı; ``cells`` COLUMNS sırasıyla."""

    entry_date: date
    created_at: datetime
    record_id: int
    cells: tuple[Cell, ...]

    @property
    def sort_key(self) -> tuple[date, int, datetime, int]:
        return (self.entry_date, _KIND_ORDER[str(self.cells[0])], self.created_at, self.record_id)


def check_range(start: date | None, end: date | None) -> None:
    """V-56: iki tarih de isteğe bağlı; ikisi de verildiyse başlangıç ≤ bitiş, değilse 400."""
    if start is not None and end is not None and start > end:
        raise ValidationAppError(field_errors={"startDate": RANGE_MESSAGE})


def _in_range(query: Select, column: Any, start: date | None, end: date | None) -> Select:
    if start is not None:
        query = query.where(column >= start)
    if end is not None:
        query = query.where(column <= end)
    return query


def _meal_rows(
    session: Session, user: User, start: date | None, end: date | None
) -> list[ExportRow]:
    query = select(MealItem, Food.name).join(Food).where(MealItem.user_id == user.id)
    rows = session.execute(_in_range(query, MealItem.entry_date, start, end)).all()
    return [
        ExportRow(
            item.entry_date,
            item.created_at,
            item.id,
            (
                KIND_MEAL,
                item.entry_date,
                item.created_at,
                MEAL_LABELS[item.meal_type],
                name,
                item.quantity_g,
                None,
                None,
                item.kcal,
                item.protein_g,
                item.carb_g,
                item.fat_g,
            ),
        )
        for item, name in rows
    ]


def _water_rows(
    session: Session, user: User, start: date | None, end: date | None
) -> list[ExportRow]:
    query = select(WaterLog).where(WaterLog.user_id == user.id)
    logs = session.scalars(_in_range(query, WaterLog.entry_date, start, end)).all()
    return [
        ExportRow(
            log.entry_date,
            log.created_at,
            log.id,
            (
                KIND_WATER,
                log.entry_date,
                log.created_at,
                None,
                None,
                None,
                log.amount_ml,
                None,
                None,
                None,
                None,
                None,
            ),
        )
        for log in logs
    ]


def _workout_rows(
    session: Session, user: User, start: date | None, end: date | None
) -> list[ExportRow]:
    query = select(Workout).where(Workout.user_id == user.id)
    workouts = session.scalars(_in_range(query, Workout.entry_date, start, end)).all()
    return [
        ExportRow(
            w.entry_date,
            w.created_at,
            w.id,
            (
                KIND_WORKOUT,
                w.entry_date,
                w.created_at,
                None,
                WORKOUT_LABELS[w.workout_type],
                None,
                None,
                w.duration_min,
                w.burned_kcal,
                None,
                None,
                None,
            ),
        )
        for w in workouts
    ]


def collect_rows(
    session: Session, user: User, start: date | None = None, end: date | None = None
) -> list[ExportRow]:
    """FR-21: kullanıcının aralıktaki tüm kayıtları, V-58 sırasıyla. Kayıt yoksa 404 (V-60)."""
    check_range(start, end)
    rows = (
        _meal_rows(session, user, start, end)
        + _water_rows(session, user, start, end)
        + _workout_rows(session, user, start, end)
    )
    if not rows:
        raise NotFoundError(NO_RECORDS_MESSAGE, code="NO_RECORDS")
    return sorted(rows, key=lambda row: row.sort_key)


def escape_formula(text: str) -> str:
    """NFR-06, V-59: formül gibi başlayan metnin başına ``'`` eklenir (CSV injection)."""
    return "'" + text if text.startswith(FORMULA_PREFIXES) else text


def format_cell(value: Cell) -> str:
    """V-57: tarih GG.AA.YYYY, zaman GG.AA.YYYY SS:DD (İstanbul), ondalık virgül, boş hücre ''."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        return to_istanbul(value).strftime("%d.%m.%Y %H:%M")
    if isinstance(value, date):
        return value.strftime("%d.%m.%Y")
    if isinstance(value, Decimal):
        return format(value, "f").replace(".", ",")
    return str(value)


def _line(cells: Iterable[Cell]) -> list[str]:
    out = [format_cell(cell) for cell in cells]
    for index in _TEXT_COLUMNS:
        out[index] = escape_formula(out[index])
    return out


def to_csv(rows: Iterable[ExportRow]) -> bytes:
    """V-57: UTF-8 BOM + başlık + satırlar; ``;`` ayraç, CRLF; gerekirse alan tırnaklanır."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=DELIMITER, lineterminator=LINE_END)
    writer.writerow(COLUMNS)
    for row in rows:
        writer.writerow(_line(row.cells))
    return (BOM + buffer.getvalue()).encode("utf-8")


def file_name(today: date) -> str:
    """İndirilen dosyanın adı: fitdenge_verilerim_YYYYAAGG.csv (bugün, Europe/Istanbul)."""
    return f"fitdenge_verilerim_{today:%Y%m%d}.csv"
