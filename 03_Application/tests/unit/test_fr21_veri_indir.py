"""FR-21 "Verilerimi indir" (CR-01) – birim (Test_Design §3.6): TC-U-117..TC-U-119.

CSV biçimi (V-57), satır yapısı (V-58), CSV injection kaçışı (NFR-06, V-59) ve tarih aralığı
denetimi (V-56) servis fonksiyonlarıyla doğrudan sınanır (HTTP yok).
"""

import csv
import io
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from fitdenge.core.errors import ValidationAppError
from fitdenge.services.data_export import (
    COLUMNS,
    RANGE_MESSAGE,
    ExportRow,
    check_range,
    escape_formula,
    file_name,
    format_cell,
    to_csv,
)

pytestmark = pytest.mark.unit

# 08.12.2026 07:05 UTC = 10:05 Europe/Istanbul (UTC+3).
CREATED = datetime(2026, 12, 8, 7, 5, tzinfo=UTC)


def _row(*cells: object, day: date = date(2026, 12, 8)) -> ExportRow:
    return ExportRow(day, CREATED, 1, tuple(cells))  # type: ignore[arg-type]


# ----------------------------------------------------------------- TC-U-117 biçim (V-57, V-58)
@pytest.mark.parametrize(
    ("value", "text"),
    [
        (date(2026, 1, 5), "05.01.2026"),
        (CREATED, "08.12.2026 10:05"),  # İstanbul saatine çevrilir
        (Decimal("260.0"), "260,0"),
        (Decimal("0.5"), "0,5"),
        (Decimal("1E+1"), "10"),  # bilimsel gösterim yazılmaz
        (250, "250"),
        (None, ""),
        ("Pirinç pilavı", "Pirinç pilavı"),
    ],
)
def test_tc_u_117_hucre_bicimi_tarih_saat_ondalik_virgul(value: object, text: str) -> None:
    """FR-21, V-57: tarih GG.AA.YYYY, zaman GG.AA.YYYY SS:DD (İstanbul), ondalık virgül (BR-12
    Decimal, float yok), boş hücre boş metin."""
    assert format_cell(value) == text  # type: ignore[arg-type]


def test_tc_u_117_csv_bom_noktali_virgul_crlf_baslik_ve_tirnak() -> None:
    """FR-21, V-57, V-58: UTF-8 BOM, ``;`` ayraç, CRLF; başlık 12 sütun; ``;`` veya ``"`` içeren
    hücre tırnaklanır ve Excel'de tek hücre kalır."""
    meal = _row(
        "Öğün",
        date(2026, 12, 8),
        CREATED,
        "Öğle",
        'Ayran; "ev"',
        200,
        None,
        None,
        Decimal("260.0"),
        Decimal("5.4"),
        Decimal("56.0"),
        Decimal("0.6"),
    )
    content = to_csv([meal])
    assert content.startswith(b"\xef\xbb\xbf")
    text = content.decode("utf-8-sig")
    assert (
        text.endswith("\r\n") and text.count("\r\n") == 2 and "\n" not in text.replace("\r\n", "")
    )
    header, line = text.split("\r\n")[:2]
    assert header == ";".join(COLUMNS)
    assert line == 'Öğün;08.12.2026;08.12.2026 10:05;Öğle;"Ayran; ""ev""";200;;;260,0;5,4;56,0;0,6'
    parsed = list(csv.reader(io.StringIO(text), delimiter=";"))
    assert parsed[1][4] == 'Ayran; "ev"' and len(parsed[1]) == len(COLUMNS) == 12


def test_tc_u_117_dosya_adi_bugunun_tarihi() -> None:
    """FR-21: dosya adı fitdenge_verilerim_YYYYAAGG.csv."""
    assert file_name(date(2026, 12, 8)) == "fitdenge_verilerim_20261208.csv"


# ----------------------------------------------------------------- TC-U-118 CSV injection (V-59)
@pytest.mark.parametrize(
    ("text", "escaped"),
    [
        ('=HYPERLINK("http://x")', '\'=HYPERLINK("http://x")'),
        ("+90 555", "'+90 555"),
        ("-2+3", "'-2+3"),
        ("@SUM(A1)", "'@SUM(A1)"),
        ("Elma", "Elma"),
        ("Su = hayat", "Su = hayat"),  # formül karakteri başta değilse dokunulmaz
        ("", ""),
    ],
)
def test_tc_u_118_formul_ile_baslayan_metin_kacislanir(text: str, escaped: str) -> None:
    """NFR-06, V-59: ``=``, ``+``, ``-``, ``@`` ile başlayan metnin başına ``'`` eklenir."""
    assert escape_formula(text) == escaped


def test_tc_u_118_kacis_yalniz_metin_sutunlarinda() -> None:
    """V-59: kaçış Kayıt türü, Öğün ve Besin / egzersiz sütunlarına uygulanır; sayı ve tarih
    hücreleri değişmez."""
    row = _row(
        "Öğün",
        date(2026, 12, 8),
        CREATED,
        "=Öğle",
        "@Elma",
        100,
        None,
        None,
        Decimal("52.0"),
        Decimal("0.3"),
        Decimal("14.0"),
        Decimal("0.2"),
    )
    line = to_csv([row]).decode("utf-8-sig").split("\r\n")[1]
    assert line == "Öğün;08.12.2026;08.12.2026 10:05;'=Öğle;'@Elma;100;;;52,0;0,3;14,0;0,2"


# ----------------------------------------------------------------- TC-U-119 tarih aralığı (V-56)
@pytest.mark.parametrize(
    ("start", "end"),
    [
        (None, None),
        (date(2026, 12, 1), None),
        (None, date(2026, 12, 1)),
        (date(2026, 12, 1), date(2026, 12, 1)),  # aynı gün geçerli
        (date(2020, 1, 1), date(2030, 1, 1)),  # BR-08 geçmiş/gelecek sınırı uygulanmaz
    ],
)
def test_tc_u_119_gecerli_aralik(start: date | None, end: date | None) -> None:
    """FR-21, V-56: iki tarih de isteğe bağlı; başlangıç ≤ bitiş geçerli."""
    check_range(start, end)


def test_tc_u_119_baslangic_bitisten_sonra_400() -> None:
    """V-56: başlangıç > bitiş → 400, mesaj startDate alanında."""
    with pytest.raises(ValidationAppError) as error:
        check_range(date(2026, 12, 2), date(2026, 12, 1))
    assert error.value.status_code == 400
    assert error.value.field_errors == {"startDate": RANGE_MESSAGE}
    assert RANGE_MESSAGE == "Başlangıç tarihi bitiş tarihinden sonra olamaz"
