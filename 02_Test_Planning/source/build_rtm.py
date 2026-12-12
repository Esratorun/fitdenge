"""02_Test_Planning/Traceability_Matrix.xlsx dosyasını üretir (elle düzenlenmez).

Kaynak: tc_source.py (Test_Cases.xlsx ile aynı kaynak). Kullanım (depo kökünden):
    .venv\\Scripts\\python 02_Test_Planning/source/build_rtm.py
(Önce build_test_cases.py çalıştırılmalıdır; Test_Cases.xlsx ile karşılaştırılır.)

Kontroller (biri başarısızsa dosya yazılmaz, çıkış kodu 1):
- her FR ve NFR en az bir testte; her AC en az bir testte; her BR en az bir testte
- her TC var olan bir ID'ye bağlı
- Test_Cases.xlsx'teki TC kümesi = RTM'deki TC kümesi
- Test_Cases.xlsx Ozet sayfasının hesaplanmış değerleri = her TC'nin en son yürütmesinden seviye
  sayımı (RTM "Sonuç" da en son yürütmeyi kullanır; 24.1)
- Kapsam_Ozeti formüllerinin hesaplanmış değeri dosyaya yazılır (``xlsx_onbellek``)
"""

from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation

import build_yurutme_kaydi
import tc_source
import xlsx_onbellek
from build_risk import style_sheet

HERE = Path(__file__).resolve().parent
TARGET = HERE.parent / "Traceability_Matrix.xlsx"
TEST_CASES = HERE.parent / "Test_Cases.xlsx"
RESULTS = ["Not Run", "Pass", "Fail", "Kısmi"]
# Test kaydında Bug ID'si olmayan, ancak gereksinime bağlı bilinen hatalar (GitHub Issue):
# gereksinim → (Bug ID metni, Retest metni). Değerler Bug_Report.xlsx satırıyla aynı tutulur.
# Retest None: yeniden test metni yürütme kaydından üretilir (ilk Fail → en son yürütme).
_BUG011 = ("BUG-011 (#27, Closed – düzeltme 5fd15af, main 1a32241, PR #28; retest Pass Hülya Cerit "
           "12.12.2026, kapanış PR #29)")
KNOWN_BUGS = {"FR-20": ("BUG-010 (#22, Closed – düzeltme 4bb2450, v1.1; kapanış PR #25)",
                        "Pass (BUG-010 retest, Hülya Cerit, 12.12.2026, PR #25)"),
              "FR-04": (_BUG011, None), "NFR-02": (_BUG011, None), "NFR-03": (_BUG011, None)}
# BUG-012 (#33): işveren UAT gözlemi (12.12.2026, kod 1a32241) – alan hatası iki kez; açık, kalan hata.
_BUG012 = ("BUG-012 (#33, New – Low/P3, işveren UAT 12.12.2026, kod 1a32241; kalan hata)",
           "Bekliyor – düzeltme yapılmadı")
KNOWN_BUGS.update({"FR-03": _BUG012, "FR-07": _BUG012, "UI-04": _BUG012})
# Gereksinim sonucunun sınırlamaları (RTM "Kanıt" sütununa "Not:" olarak eklenir).
REQ_NOTES = {
    "NFR-07": ("TC-N-19 v1.1 (1f5abe0) üzerinde, 4/5 katılımcı. Sapmalar (06_Validation/NFR-07_Sonuc_Raporu.md "
               "§6): UAT grubundan katılımcı yok (5 ekip dışı gönüllü); süreler kayıt saatlerinden üst sınır; "
               "tamamlanma koşulunun içeriği veritabanından ayrıca kontrol edilmedi; K5 başarısız"),
}


def latest_runs() -> dict[str, list[dict[str, str]]]:
    """TC → kayıttaki tüm yürütme satırları (eskiden yeniye)."""
    runs: dict[str, list[dict[str, str]]] = {}
    for row in build_yurutme_kaydi.kayit_oku():
        runs.setdefault(row["TC ID"], []).append(row)
    return runs


def req_result(ids: list[str], runs: dict[str, list[dict[str, str]]]) -> str:
    """Kullanıcı kararı (Adım 8-A): Fail > Kısmi > Pass; hiçbiri koşmadıysa Not Run.

    Her TC'nin en son yürütmesi kullanılır; Blocked ve Not Run "koşmadı" sayılır."""
    states = [runs[tc][-1]["Durum"] if tc in runs else "Not Run" for tc in ids]
    if "Fail" in states:
        return "Fail"
    passed = states.count("Pass")
    if passed == len(states):
        return "Pass"
    return "Kısmi" if passed else "Not Run"


def req_bugs(req: str, ids: list[str], runs: dict[str, list[dict[str, str]]]) -> tuple[str, str]:
    """(Bug ID, Retest): Bug ID'li yürütmeden sonra aynı TC yeniden koştuysa son durumu."""
    bugs, retests = [], []
    for tc in ids:
        rows = runs.get(tc, [])
        for i, row in enumerate(rows):
            if row["Bug ID"]:
                bugs.append(f"{row['Bug ID']} ({tc})")
                later = rows[i + 1:]
                retests.append(f"{tc}: {later[-1]['Durum']}" if later else f"{tc}: bekliyor")
    if req in KNOWN_BUGS:
        bug, retest = KNOWN_BUGS[req]
        bugs.append(bug)
        retests += [retest] if retest else fail_then_latest(ids, runs)
    return "; ".join(dict.fromkeys(bugs)) or None, "; ".join(dict.fromkeys(retests)) or None


def fail_then_latest(ids: list[str], runs: dict[str, list[dict[str, str]]]) -> list[str]:
    """Bug ID'siz ilk Fail yürütmeden sonra yeniden koşan TC'ler: "TC: sürüm Fail → sürüm durum"."""
    out = []
    for tc in ids:
        rows = runs.get(tc, [])
        fails = [r for r in rows[:-1] if r["Durum"] == "Fail" and not r["Bug ID"]]
        if fails:
            out.append(f"{tc}: {fails[0]['Sürüm']} Fail → {rows[-1]['Sürüm']} {rows[-1]['Durum']}")
    return out


def req_versions(ids: list[str], runs: dict[str, list[dict[str, str]]], default: str) -> str:
    """Gereksinimin testlerinin en son yürütüldüğü sürüm(ler); kısmi yeniden yürütme ayrıca görünür."""
    found = [runs[tc][-1]["Sürüm"] for tc in ids if tc in runs]
    return ", ".join(dict.fromkeys(found)) or default


def story_for(req: str) -> str:
    if req in tc_source.NFR_WITHOUT_STORY or req.startswith("UI"):
        return "N/A"
    acs = {us: [a for a, _s, _t in tc_source.ACS if a[3:5] == us[3:]] for us in tc_source.US_REQS}
    parts = [f"{us} ({acs[us][0]}..{acs[us][-1]})" for us, (_t, reqs) in tc_source.US_REQS.items()
             if req in reqs]
    return "; ".join(parts) or "N/A"


def levels_of(ids: list[str], by_id: dict[str, dict]) -> str:
    order = list(tc_source.LEVEL_NAMES)
    found = sorted({by_id[i]["level"] for i in ids}, key=order.index)
    return ", ".join(tc_source.LEVEL_NAMES[x] for x in found)


def sheet_rtm(wb: Workbook, by_id: dict[str, dict]) -> tuple[set[str], list[tuple[str, str, str]]]:
    ws = wb.active
    ws.title = "RTM"
    ws.append(["Req ID", "Tür", "Kısa açıklama", "Öncelik", "Risk seviyesi", "Story/AC",
               "Test ID'leri (doğrudan + ilgili BR üzerinden)", "Test seviyeleri", "Sürüm",
               "Sonuç", "Bug ID", "Retest", "Kanıt"])
    levels = tc_source.requirement_levels()
    runs = latest_runs()
    version = build_yurutme_kaydi.ozet_surumu() or "v1.0"
    used: set[str] = set()
    summary_rows: list[tuple[str, str, str]] = []  # (tür, test ID'leri, sonuç) – Kapsam_Ozeti için
    for req, kind, title, prio in tc_source.all_reqs():
        ids = tc_source.tests_for_req(req)
        used.update(ids)
        risk = f"{levels[req][1]} ({levels[req][0]})" if req in levels else "-"
        bug, retest = req_bugs(req, ids, runs)
        req_version = req_versions(ids, runs, version)
        evidence = (f"Test_Cases.xlsx › Yurutme_Kaydi ({req_version})" if runs else None)
        if evidence and req in REQ_NOTES:
            evidence += f"; Not: {REQ_NOTES[req]}"
        result = req_result(ids, runs)
        summary_rows.append((kind, ", ".join(ids), result))
        ws.append([req, kind, title, prio, risk, story_for(req), ", ".join(ids),
                   levels_of(ids, by_id), req_version, result, bug, retest, evidence])
    dv = DataValidation(type="list", formula1='"' + ",".join(RESULTS) + '"', allow_blank=False)
    dv.add(f"J2:J{ws.max_row}")
    ws.add_data_validation(dv)
    style_sheet(ws, [9, 6, 34, 9, 13, 26, 60, 26, 7, 10, 10, 10, 20])
    return used, summary_rows


def sheet_backward(wb: Workbook) -> set[str]:
    ws = wb.create_sheet("Geri_Izlenebilirlik")
    ws.append(["AC ID", "Tür", "Kabul kriteri (özet)", "US", "Hikaye", "Req ID'leri", "TC ID'leri"])
    used: set[str] = set()
    for ac, sign, text in tc_source.ACS:
        us = f"US-{ac[3:5]}"
        title, reqs = tc_source.US_REQS[us]
        ids = [c["id"] for c in tc_source.test_cases() if ac in c["acs"]]
        used.update(ids)
        ws.append([ac, sign, text, us, title, ", ".join(reqs), ", ".join(ids)])
    style_sheet(ws, [9, 5, 50, 7, 32, 36, 40])
    return used


def sheet_br(wb: Workbook) -> set[str]:
    ws = wb.create_sheet("BR_Izlenebilirlik")
    ws.append(["BR ID", "Kural (özet)", "İlgili FR", "TC ID'leri", "Test sayısı"])
    used: set[str] = set()
    for br, frs in tc_source.BR_TO_FR.items():
        ids = [c["id"] for c in tc_source.test_cases() if br in c["brs"]]
        used.update(ids)
        ws.append([br, tc_source.BR_TEXT[br], ", ".join(frs), ", ".join(ids), len(ids)])
    style_sheet(ws, [8, 55, 26, 70, 10])
    return used


def coverage_values(rows: list[tuple[str, str, str]]) -> dict[str, object]:
    """Kapsam_Ozeti formüllerinin Python karşılığı (formül önbelleği için)."""
    values: dict[str, object] = {}
    for r, kind in ((2, "FR"), (3, "NFR")):
        mine = [x for x in rows if x[0] == kind]
        values.update({f"B{r}": len(mine), f"C{r}": sum(bool(x[1]) for x in mine),
                       f"E{r}": sum(x[2] in RESULTS[1:] for x in mine)})
    for col in "BCE":
        values[f"{col}4"] = values[f"{col}2"] + values[f"{col}3"]
    for r in (2, 3, 4):
        b = values[f"B{r}"]
        values[f"D{r}"] = 0 if b == 0 else values[f"C{r}"] / b
        values[f"F{r}"] = 0 if b == 0 else values[f"E{r}"] / b
    return values


def ozet_check() -> list[str]:
    """Test_Cases Ozet (hesaplanmış değerler) = en son yürütme sayımı (24.1)."""
    if not TEST_CASES.exists():
        return []
    ws = load_workbook(TEST_CASES, data_only=True)["Ozet"]
    version = ws["L1"].value
    expected = build_yurutme_kaydi.seviye_sayimi(version)
    errors = []
    for row in ws.iter_rows(min_row=2, max_row=1 + len(tc_source.LEVEL_NAMES), values_only=True):
        prefix = row[1].split("-")[1]
        found = dict(zip(build_yurutme_kaydi.DURUMLAR, row[2:6]))
        if found != expected[prefix]:
            errors.append(f"Test_Cases Ozet {row[0]} ({version}): {found} != en son yürütme "
                          f"sayımı {expected[prefix]} (build_test_cases.py yeniden çalıştırılmalı)")
    return errors


def sheet_summary(wb: Workbook) -> None:
    ws = wb.create_sheet("Kapsam_Ozeti")
    ws.append(["Tür", "Gereksinim sayısı", "En az bir testi olan", "Test kapsamı (%)",
               "En az bir tamamlanmış testle değerlendirilen", "Değerlendirme yüzdesi"])
    for kind in ["FR", "NFR"]:
        r = ws.max_row + 1
        done = " + ".join(f'COUNTIFS(RTM!$B:$B,"{kind}",RTM!$J:$J,"{res}")' for res in RESULTS[1:])
        ws.append([kind, f'=COUNTIF(RTM!$B:$B,"{kind}")',
                   f'=COUNTIFS(RTM!$B:$B,"{kind}",RTM!$G:$G,"<>")',
                   f"=IF(B{r}=0,0,C{r}/B{r})", f"={done}", f"=IF(B{r}=0,0,E{r}/B{r})"])
    t = ws.max_row + 1
    ws.append(["FR + NFR", "=B2+B3", "=C2+C3", f"=IF(B{t}=0,0,C{t}/B{t})", "=E2+E3",
               f"=IF(B{t}=0,0,E{t}/B{t})"])
    for r in range(2, t + 1):
        ws.cell(r, 4).number_format = "0.0%"
        ws.cell(r, 6).number_format = "0.0%"
    ws.cell(t, 1).font = Font(bold=True)
    style_sheet(ws, [10, 12, 14, 12, 22, 14])
    ws.auto_filter.ref = f"A1:F{t}"
    ws.cell(t + 2, 1, "Tamamlanmış = RTM 'Sonuç' sütunu Pass, Fail veya Kısmi (Not Run değil). "
                      "UI-01..UI-04 RTM'de izlenir ancak bu özete dahil değildir.")


def test_cases_ids() -> set[str]:
    if not TEST_CASES.exists():
        return set()
    ws = load_workbook(TEST_CASES, read_only=True)["Test_Tanimlari"]
    return {row[0] for row in ws.iter_rows(min_row=2, values_only=True) if row[0]}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    cases = tc_source.test_cases()
    by_id = {c["id"]: c for c in cases}
    errors = tc_source.validate() + ozet_check()
    wb = Workbook()
    used, summary_rows = sheet_rtm(wb, by_id)
    used |= sheet_backward(wb) | sheet_br(wb)
    sheet_summary(wb)
    tc_ids = test_cases_ids()
    if not tc_ids:
        errors.append("Test_Cases.xlsx bulunamadı veya boş (önce build_test_cases.py)")
    elif tc_ids != used:
        errors.append(f"TC kümeleri farklı. Yalnızca Test_Cases'te: {sorted(tc_ids - used)}; "
                      f"yalnızca RTM'de: {sorted(used - tc_ids)}")
    if errors:
        print("Kontrol hatası:\n- " + "\n- ".join(errors), file=sys.stderr)
        return 1
    wb.calculation.fullCalcOnLoad = True
    wb.save(TARGET)
    xlsx_onbellek.onbellek_yaz(TARGET, {"Kapsam_Ozeti": coverage_values(summary_rows)})
    n_req = sum(1 for r in tc_source.all_reqs() if r[1] in ("FR", "NFR"))
    print(f"{TARGET.name} yazıldı. Kontroller geçti: {n_req} FR/NFR'nin tamamı testli, "
          f"{len(tc_source.ACS)} AC'nin tamamı testli, {len(tc_source.BR_TO_FR)} BR'nin tamamı testli, "
          f"tüm TC'ler geçerli ID'lere bağlı, Test_Cases ve RTM TC kümesi aynı ({len(used)}); "
          "Test_Cases Ozet = en son yürütme sayımı; formül önbelleği dolu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
