"""02_Test_Planning/Test_Cases.xlsx dosyasını üretir (elle düzenlenmez).

Kaynak: Test_Design.md (ID, girdi, beklenen sonuç, izlenen ID) + tc_source.py
(teknik, ön koşul, adım, otomasyon, regresyon seti). Kullanım (depo kökünden):
    .venv\\Scripts\\python 02_Test_Planning/source/build_test_cases.py

Kontroller (biri başarısızsa dosya yazılmaz, çıkış kodu 1):
- tc_source.validate() (gereksinim/AC/BR kapsamı, ID geçerliliği)
- Test case kümesi = test_id_listesi.md'deki ID kümesi
- Regresyon seti = STP §13.3 tablosundaki ID'ler, en az 5 test
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation

import build_yurutme_kaydi
import tc_source
from build_risk import style_sheet

HERE = Path(__file__).resolve().parent
TARGET = HERE.parent / "Test_Cases.xlsx"
STATUSES = ["Pass", "Fail", "Blocked", "Not Run"]
FIRST_VERSION = "v1.0"


def stp_regression_ids() -> list[str]:
    text = (HERE / "Software_Test_Plan.md").read_text(encoding="utf-8")
    block = text.split("### 13.3", 1)[1].split("## 14.", 1)[0]
    return re.findall(r"^\| (TC-[UISNA]-\d+) \|", block, flags=re.M)


def list_file_ids() -> set[str]:
    text = (HERE / "test_id_listesi.md").read_text(encoding="utf-8")
    return set(re.findall(r"^\| (TC-[UISNA]-\d+) \|", text, flags=re.M))


def checks(cases: list[dict]) -> list[str]:
    errors = tc_source.validate()
    ids = {c["id"] for c in cases}
    if ids != list_file_ids():
        errors.append("Test case kümesi test_id_listesi.md ile aynı değil "
                      "(build_test_id_list.py yeniden çalıştırılmalı)")
    reg = [tc for tc, _ in tc_source.REGRESSION]
    if reg != stp_regression_ids():
        errors.append(f"Regresyon seti STP §13.3 ile aynı değil: {reg} != {stp_regression_ids()}")
    if len(reg) < 5:
        errors.append("Regresyon setinde 5'ten az test var")
    return errors


def sheet_definitions(wb: Workbook, cases: list[dict]) -> None:
    ws = wb.active
    ws.title = "Test_Tanimlari"
    ws.append(["TC ID", "Gereksinim ID(leri)", "Story/AC", "Amaç", "Seviye", "Teknik",
               "Tür", "Öncelik", "Ön koşul", "Test verisi", "Adımlar", "Beklenen sonuç",
               "Varsayım", "Otomasyon", "Planlanan test"])
    for c in cases:
        reqs = [t for t in c["trace"] if re.match(r"(FR|NFR|BR|UI)-", t)]
        ws.append([c["id"], ", ".join(reqs), c["story_ac"], c["purpose"], c["level_name"],
                   c["technique"], c["type"], c["priority"], c["precondition"], c["data"],
                   c["steps"], c["expected"], ", ".join(c["assumptions"]) or "-",
                   c["automation"], c["planned"]])
    style_sheet(ws, [10, 20, 18, 45, 13, 20, 12, 13, 40, 35, 55, 40, 10, 11, 50])


def execution_rows(cases: list[dict]) -> list[list]:
    """Yürütme satırları: ``yurutme_kaydi.csv`` (build_yurutme_kaydi.py) varsa ondan, yoksa her TC
    için tek "Not Run" satırı. Aynı TC'nin her sürümdeki yürütmesi ayrı satırdır."""
    order = {c["id"]: i for i, c in enumerate(cases)}
    record = build_yurutme_kaydi.kayit_oku()
    if not record:
        return [[c["id"], FIRST_VERSION, None, None, None, None, "Not Run", None, None,
                 c["note"] or None] for c in cases]
    unknown = sorted({r["TC ID"] for r in record} - set(order))
    if unknown:
        raise ValueError(f"yurutme_kaydi.csv'de bilinmeyen TC: {unknown}")
    rows = sorted(enumerate(record), key=lambda item: (order[item[1]["TC ID"]], item[0]))
    return [[r[k] or None for k in build_yurutme_kaydi.SUTUNLAR] for _i, r in rows]


def current_version() -> str:
    record = build_yurutme_kaydi.kayit_oku()
    return record[-1]["Sürüm"] if record else FIRST_VERSION


def sheet_execution(wb: Workbook, cases: list[dict]) -> None:
    ws = wb.create_sheet("Yurutme_Kaydi")
    ws.append(["TC ID", "Sürüm", "Commit SHA", "Tarih", "Yürüten", "Gerçek sonuç",
               "Durum", "Kanıt", "Bug ID", "Not"])
    for row in execution_rows(cases):
        ws.append(row)
    last = ws.max_row
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=False,
                        showErrorMessage=True, errorTitle="Geçersiz durum",
                        error="Pass, Fail, Blocked veya Not Run seçin.")
    dv.add("G2:G2000")
    ws.add_data_validation(dv)
    style_sheet(ws, [10, 11, 14, 12, 16, 45, 10, 30, 10, 35])
    note = ws.cell(last + 2, 1, "Aynı testin her sürümdeki yürütmesi ayrı satırdır (yönerge 3.3). "
                                "Satırlar build_yurutme_kaydi.py ile araç çıktısından (JUnit XML, "
                                "ölçüm script'leri, yurutme_manuel.csv) üretilir; elle düzenlenmez.")
    note.font = Font(italic=True)
    ws.auto_filter.ref = f"A1:J{last}"


def sheet_regression(wb: Workbook, cases: list[dict]) -> None:
    by_id = {c["id"]: c for c in cases}
    ws = wb.create_sheet("Regresyon_Seti")
    ws.append(["TC ID", "Seviye", "Gereksinim ID(leri)", "Öncelik", "Seçilme gerekçesi"])
    for tc, why in tc_source.REGRESSION:
        c = by_id[tc]
        reqs = [t for t in c["trace"] if re.match(r"(FR|NFR|BR|UI)-", t)]
        ws.append([tc, c["level_name"], ", ".join(reqs), c["priority"], why])
    style_sheet(ws, [10, 14, 24, 13, 80])


def sheet_summary(wb: Workbook) -> None:
    ws = wb.create_sheet("Ozet")
    ws.append(["Seviye", "Önek", *STATUSES, "Toplam", "Pass Rate"])
    ws["K1"] = "Sürüm"
    ws["L1"] = current_version()
    rng_id, rng_ver, rng_st = "Yurutme_Kaydi!$A:$A", "Yurutme_Kaydi!$B:$B", "Yurutme_Kaydi!$G:$G"
    for prefix, name in tc_source.LEVEL_NAMES.items():
        r = ws.max_row + 1
        row = [name, f"TC-{prefix}"]
        for st in STATUSES:
            row.append(f'=COUNTIFS({rng_id},$B{r}&"-*",{rng_ver},$L$1,{rng_st},"{st}")')
        row.append(f"=SUM(C{r}:F{r})")
        row.append(f'=IF(C{r}+D{r}=0,"N/A",C{r}/(C{r}+D{r}))')
        ws.append(row)
    first, last = 2, ws.max_row
    t = last + 1
    ws.append(["Toplam", "", *[f"=SUM({col}{first}:{col}{last})" for col in "CDEFG"],
               f'=IF(C{t}+D{t}=0,"N/A",C{t}/(C{t}+D{t}))'])
    for r in range(first, t + 1):
        ws.cell(r, 8).number_format = "0.0%"
    ws.cell(t, 1).font = Font(bold=True)
    style_sheet(ws, [20, 8, 8, 8, 9, 9, 9, 11, 2, 2, 8, 8])
    ws.auto_filter.ref = f"A1:H{t}"
    ws.cell(t + 2, 1, "Sayılar L1'deki sürüm için Yurutme_Kaydi'ndan COUNTIFS ile hesaplanır. "
                      "Pass Rate = Pass / (Pass + Fail); payda 0 ise N/A.")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    cases = tc_source.test_cases()
    errors = checks(cases)
    if errors:
        print("Kontrol hatası:\n- " + "\n- ".join(errors), file=sys.stderr)
        return 1
    wb = Workbook()
    sheet_definitions(wb, cases)
    sheet_execution(wb, cases)
    sheet_regression(wb, cases)
    sheet_summary(wb)
    wb.calculation.fullCalcOnLoad = True
    wb.save(TARGET)
    counts = {p: sum(c["level"] == p for c in cases) for p in tc_source.LEVEL_NAMES}
    auto = sum(c["automation"] == "Otomatik" for c in cases)
    print(f"{TARGET.name} yazıldı: {len(cases)} test case {counts}; otomatik {auto}, "
          f"manuel {len(cases) - auto}; regresyon {len(tc_source.REGRESSION)}; kontroller geçti")
    return 0


if __name__ == "__main__":
    sys.exit(main())
