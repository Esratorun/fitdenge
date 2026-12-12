"""02_Test_Planning/Test_Cases.xlsx dosyasını üretir (elle düzenlenmez).

Kaynak: Test_Design.md (ID, girdi, beklenen sonuç, izlenen ID) + tc_source.py
(teknik, ön koşul, adım, otomasyon, regresyon seti). Kullanım (depo kökünden):
    .venv\\Scripts\\python 02_Test_Planning/source/build_test_cases.py

Kontroller (biri başarısızsa dosya yazılmaz, çıkış kodu 1):
- tc_source.validate() (gereksinim/AC/BR kapsamı, ID geçerliliği)
- Test case kümesi = test_id_listesi.md'deki ID kümesi
- Regresyon seti = STP §13.3 tablosundaki ID'ler, en az 5 test
- Ozet (24.1): her TC güncel sürümde tam bir kez, en son yürütme satırıyla sayılır; seviye
  toplamları = seviyedeki TC sayısı ve sayımlar ``build_yurutme_kaydi.seviye_sayimi`` ile aynı
  (raporlar ve RTM de bu sayımı kullanır). Formül hücrelerinin hesaplanmış değeri dosyaya yazılır
  (``xlsx_onbellek``); önbelleği boş formül kalırsa hata.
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
import xlsx_onbellek
from build_risk import style_sheet

HERE = Path(__file__).resolve().parent
TARGET = HERE.parent / "Test_Cases.xlsx"
STATUSES = ["Pass", "Fail", "Blocked", "Not Run"]
FIRST_VERSION = "v1.0"
COUNTED = ("Evet", "Hayır")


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


def not_run_rows(cases: list[dict]) -> list[list]:
    """Yürütme kaydı yokken her TC için tek "Not Run" satırı (özette sayılır)."""
    return [[c["id"], FIRST_VERSION, None, None, None, None, "Not Run", None, None,
             c["note"] or None, COUNTED[0]] for c in cases]


def execution_rows(cases: list[dict]) -> list[list]:
    """Yürütme satırları: ``yurutme_kaydi.csv`` (build_yurutme_kaydi.py) varsa ondan, yoksa her TC
    için tek "Not Run" satırı. Aynı TC'nin her sürümdeki yürütmesi ayrı satırdır. Son sütun
    "Özette sayılır": (TC, sürüm) için en son satır "Evet", önceki commit'lerdeki satırlar "Hayır"."""
    order = {c["id"]: i for i, c in enumerate(cases)}
    record = build_yurutme_kaydi.kayit_oku()
    if not record:
        return not_run_rows(cases)
    unknown = sorted({r["TC ID"] for r in record} - set(order))
    if unknown:
        raise ValueError(f"yurutme_kaydi.csv'de bilinmeyen TC: {unknown}")
    latest = build_yurutme_kaydi.son_satir_indisleri(record)
    # Kısmi yeniden yürütme sürümleri Ozet'e girmez (Ozet son tam koşuyu sayar; BUG-011 ölçümü).
    partial = {r["Sürüm"] for r in build_yurutme_kaydi.kismi_yurutmeler()}
    rows = sorted(enumerate(record), key=lambda item: (order[item[1]["TC ID"]], item[0]))
    return [[r[k] or None for k in build_yurutme_kaydi.SUTUNLAR]
            + [COUNTED[0] if i in latest and r["Sürüm"] not in partial else COUNTED[1]]
            for i, r in rows]


def current_version() -> str:
    """Ozet'in saydığı sürüm: tüm TC'lerin yürütüldüğü (tam koşu) en son sürüm."""
    return build_yurutme_kaydi.ozet_surumu() or FIRST_VERSION


def sheet_execution(wb: Workbook, cases: list[dict]) -> list[list]:
    ws = wb.create_sheet("Yurutme_Kaydi")
    ws.append(["TC ID", "Sürüm", "Commit SHA", "Tarih", "Yürüten", "Gerçek sonuç",
               "Durum", "Kanıt", "Bug ID", "Not", "Özette sayılır"])
    rows = execution_rows(cases)
    for row in rows:
        ws.append(row)
    last = ws.max_row
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=False,
                        showErrorMessage=True, errorTitle="Geçersiz durum",
                        error="Pass, Fail, Blocked veya Not Run seçin.")
    dv.add("G2:G2000")
    ws.add_data_validation(dv)
    style_sheet(ws, [10, 11, 14, 12, 16, 45, 10, 30, 10, 35, 12])
    note = ws.cell(last + 2, 1, "Aynı testin her sürümdeki yürütmesi ayrı satırdır (yönerge 3.3). "
                                "Satırlar build_yurutme_kaydi.py ile araç çıktısından (JUnit XML, "
                                "ölçüm script'leri, yurutme_manuel.csv) üretilir; elle düzenlenmez. "
                                "'Özette sayılır' = Evet: TC'nin o sürümdeki en son yürütmesi "
                                "(önceki commit'teki satır yeniden testle geçersizleşir).")
    note.font = Font(italic=True)
    ws.auto_filter.ref = f"A1:K{last}"
    return rows


def sheet_regression(wb: Workbook, cases: list[dict]) -> None:
    by_id = {c["id"]: c for c in cases}
    ws = wb.create_sheet("Regresyon_Seti")
    ws.append(["TC ID", "Seviye", "Gereksinim ID(leri)", "Öncelik", "Seçilme gerekçesi"])
    for tc, why in tc_source.REGRESSION:
        c = by_id[tc]
        reqs = [t for t in c["trace"] if re.match(r"(FR|NFR|BR|UI)-", t)]
        ws.append([tc, c["level_name"], ", ".join(reqs), c["priority"], why])
    style_sheet(ws, [10, 14, 24, 13, 80])


def pass_rate(passed: int, failed: int) -> object:
    return "N/A" if passed + failed == 0 else passed / (passed + failed)


def summary_counts(rows: list[list], version: str) -> dict[str, dict[str, int]]:
    """Ozet formülünün Python karşılığı: L1 sürümünde "Özette sayılır" = Evet satırlar."""
    counts = {p: dict.fromkeys(STATUSES, 0) for p in tc_source.LEVEL_NAMES}
    for row in rows:
        if row[1] == version and row[-1] == COUNTED[0]:
            counts[row[0].split("-")[1]][row[6]] += 1
    return counts


def summary_checks(cases: list[dict], counts: dict[str, dict[str, int]], version: str) -> list[str]:
    """24.1: her TC bir kez sayılır ve sayım raporların/RTM'nin kaynağıyla aynıdır."""
    errors = []
    record = build_yurutme_kaydi.kayit_oku()
    expected = build_yurutme_kaydi.seviye_sayimi(version) if record else None
    for prefix, name in tc_source.LEVEL_NAMES.items():
        n_cases = sum(c["level"] == prefix for c in cases)
        if sum(counts[prefix].values()) != n_cases:
            errors.append(f"Ozet {name}: toplam {sum(counts[prefix].values())} != TC sayısı {n_cases} "
                          "(bir TC birden fazla kez veya hiç sayılmamış)")
        if expected is not None and counts[prefix] != expected[prefix]:
            errors.append(f"Ozet {name}: {counts[prefix]} != son yürütme sayımı {expected[prefix]}")
    return errors


def sheet_summary(wb: Workbook, counts: dict[str, dict[str, int]]) -> dict[str, object]:
    """Ozet sayfası; dönüş: formül hücresi → hesaplanmış değer (önbellek için)."""
    ws = wb.create_sheet("Ozet")
    ws.append(["Seviye", "Önek", *STATUSES, "Toplam", "Pass Rate"])
    ws["K1"] = "Sürüm"
    ws["L1"] = current_version()
    rng_id, rng_ver, rng_st = "Yurutme_Kaydi!$A:$A", "Yurutme_Kaydi!$B:$B", "Yurutme_Kaydi!$G:$G"
    rng_cnt = "Yurutme_Kaydi!$K:$K"
    values: dict[str, object] = {}
    for prefix, name in tc_source.LEVEL_NAMES.items():
        r = ws.max_row + 1
        row = [name, f"TC-{prefix}"]
        for col, st in zip("CDEF", STATUSES):
            row.append(f'=COUNTIFS({rng_id},$B{r}&"-*",{rng_ver},$L$1,{rng_st},"{st}",'
                       f'{rng_cnt},"{COUNTED[0]}")')
            values[f"{col}{r}"] = counts[prefix][st]
        row.append(f"=SUM(C{r}:F{r})")
        row.append(f'=IF(C{r}+D{r}=0,"N/A",C{r}/(C{r}+D{r}))')
        values[f"G{r}"] = sum(counts[prefix].values())
        values[f"H{r}"] = pass_rate(counts[prefix]["Pass"], counts[prefix]["Fail"])
        ws.append(row)
    first, last = 2, ws.max_row
    t = last + 1
    ws.append(["Toplam", "", *[f"=SUM({col}{first}:{col}{last})" for col in "CDEFG"],
               f'=IF(C{t}+D{t}=0,"N/A",C{t}/(C{t}+D{t}))'])
    for col in "CDEFG":
        values[f"{col}{t}"] = sum(values[f"{col}{r}"] for r in range(first, last + 1))
    values[f"H{t}"] = pass_rate(values[f"C{t}"], values[f"D{t}"])
    for r in range(first, t + 1):
        ws.cell(r, 8).number_format = "0.0%"
    ws.cell(t, 1).font = Font(bold=True)
    style_sheet(ws, [20, 8, 8, 8, 9, 9, 9, 11, 2, 2, 8, 8])
    ws.auto_filter.ref = f"A1:H{t}"
    ws.cell(t + 2, 1, "Sayılar L1'deki sürüm için Yurutme_Kaydi'ndan COUNTIFS ile hesaplanır; "
                      "her TC yalnızca en son yürütmesiyle ('Özette sayılır' = Evet) bir kez sayılır. "
                      "Pass Rate = Pass / (Pass + Fail); payda 0 ise N/A.")
    partial = build_yurutme_kaydi.kismi_yurutmeler()
    if partial:
        ws.cell(t + 3, 1, "Kısmi yeniden yürütmeler (Ozet'e dahil değil; RTM sonucu en son yürütmeyi "
                          "kullanır; ayrıntı Yurutme_Kaydi):")
        for n, r in enumerate(partial, t + 4):
            ws.cell(n, 1, f"{r['TC ID']} – {r['Sürüm']}, {r['Tarih']}: {r['Durum']}")
    return values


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
    rows = sheet_execution(wb, cases)
    sheet_regression(wb, cases)
    version = current_version()
    counts = summary_counts(rows, version)
    errors = summary_checks(cases, counts, version)
    if errors:
        print("Kontrol hatası:\n- " + "\n- ".join(errors), file=sys.stderr)
        return 1
    values = sheet_summary(wb, counts)
    wb.calculation.fullCalcOnLoad = True
    wb.save(TARGET)
    xlsx_onbellek.onbellek_yaz(TARGET, {"Ozet": values})
    per_level = {p: sum(c["level"] == p for c in cases) for p in tc_source.LEVEL_NAMES}
    auto = sum(c["automation"] == "Otomatik" for c in cases)
    total = {st: sum(c[st] for c in counts.values()) for st in STATUSES}
    print(f"{TARGET.name} yazıldı: {len(cases)} test case {per_level}; otomatik {auto}, "
          f"manuel {len(cases) - auto}; regresyon {len(tc_source.REGRESSION)}; Ozet ({version}): "
          f"S {counts['S']}, toplam {total} = {sum(total.values())}; kontroller geçti, "
          "formül önbelleği dolu")
    return 0


if __name__ == "__main__":
    sys.exit(main())
