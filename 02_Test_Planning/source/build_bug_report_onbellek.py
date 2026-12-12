"""07_Defect_Management/Bug_Report.xlsx "Özet" formüllerinin hesaplanmış değerini (önbellek) yazar.

Bug_Report.xlsx'in satırları hata kaydıdır (Issue ile eşlenir); bu betik hücre içeriğine, biçime
veya sayılara dokunmaz, yalnızca Özet sayfasındaki formül hücrelerine ``<v>`` değeri ekler
(``xlsx_onbellek``). Değer, formülün kendisi okunarak Bug_Report sayfasından hesaplanır;
tanınmayan bir formül görülürse dosya yazılmaz. Bug_Report satırı eklendikten/değiştikten sonra
çalıştırılır. Kullanım (depo kökünden)::

    .venv\\Scripts\\python 02_Test_Planning/source/build_bug_report_onbellek.py

Desteklenen formüller (Özet sayfasındakilerin tamamı): ``COUNTIF(Bug_Report!$X$2:$X$200,Ay)``,
``SUM(Bm:Bn)``, ``COUNTA(Bug_Report!$X$2:$X$200)`` ve iki COUNTA'nın farkı.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string

import xlsx_onbellek

TARGET = Path(__file__).resolve().parents[2] / "07_Defect_Management" / "Bug_Report.xlsx"
SHEET, SUMMARY = "Bug_Report", "Özet"


def _range(group: int) -> str:
    """``Bug_Report!$X$2:$X$200`` deseni (aynı sütun iki kez); ``group`` sütun harfinin grup no'su."""
    return rf"Bug_Report!\$([A-Z]+)\$2:\$\{group}\$200"


COUNTIF = re.compile(rf"^=COUNTIF\({_range(1)},A(\d+)\)$")
SUM = re.compile(r"^=SUM\(B(\d+):B(\d+)\)$")
COUNTA = re.compile(rf"^=COUNTA\({_range(1)}\)$")
COUNTA_DIFF = re.compile(rf"^=COUNTA\({_range(1)}\)-COUNTA\({_range(2)}\)$")


def column(rows: list[tuple], letter: str) -> list[object]:
    return [r[column_index_from_string(letter) - 1] for r in rows]


def counta(rows: list[tuple], letter: str) -> int:
    return sum(v not in (None, "") for v in column(rows, letter))


def evaluate(formula: str, summary, rows: list[tuple], done: dict[str, object]) -> int:
    """Excel ile aynı anlam: COUNTIF metin eşleşmesi büyük/küçük harf duyarsız; COUNTA boş olmayan."""
    if m := COUNTIF.match(formula):
        key = str(summary[f"A{m.group(2)}"].value).casefold()
        return sum(isinstance(v, str) and v.casefold() == key for v in column(rows, m.group(1)))
    if m := SUM.match(formula):
        return sum(done[f"B{r}"] for r in range(int(m.group(1)), int(m.group(2)) + 1))
    if m := COUNTA.match(formula):
        return counta(rows, m.group(1))
    if m := COUNTA_DIFF.match(formula):
        return counta(rows, m.group(1)) - counta(rows, m.group(2))
    raise ValueError(f"Tanınmayan formül: {formula}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    wb = load_workbook(TARGET)
    rows = list(wb[SHEET].iter_rows(min_row=2, max_row=200, values_only=True))
    summary = wb[SUMMARY]
    values: dict[str, object] = {}
    for row in summary.iter_rows():
        for c in row:
            if c.data_type == "f":
                values[c.coordinate] = evaluate(c.value, summary, rows, values)
    xlsx_onbellek.onbellek_yaz(TARGET, {SUMMARY: values})
    print(f"{TARGET.name}: {len(values)} formül hücresinin önbelleği yazıldı: {values}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
