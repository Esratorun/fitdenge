"""02_Test_Planning/Traceability_Matrix.xlsx dosyasını üretir (elle düzenlenmez).

Kaynak: tc_source.py (Test_Cases.xlsx ile aynı kaynak). Kullanım (depo kökünden):
    .venv\\Scripts\\python 02_Test_Planning/source/build_rtm.py
(Önce build_test_cases.py çalıştırılmalıdır; Test_Cases.xlsx ile karşılaştırılır.)

Kontroller (biri başarısızsa dosya yazılmaz, çıkış kodu 1):
- her FR ve NFR en az bir testte; her AC en az bir testte; her BR en az bir testte
- her TC var olan bir ID'ye bağlı
- Test_Cases.xlsx'teki TC kümesi = RTM'deki TC kümesi
"""

from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation

import tc_source
from build_risk import style_sheet

HERE = Path(__file__).resolve().parent
TARGET = HERE.parent / "Traceability_Matrix.xlsx"
TEST_CASES = HERE.parent / "Test_Cases.xlsx"
RESULTS = ["Not Run", "Pass", "Fail", "Kısmi"]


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


def sheet_rtm(wb: Workbook, by_id: dict[str, dict]) -> set[str]:
    ws = wb.active
    ws.title = "RTM"
    ws.append(["Req ID", "Tür", "Kısa açıklama", "Öncelik", "Risk seviyesi", "Story/AC",
               "Test ID'leri (doğrudan + ilgili BR üzerinden)", "Test seviyeleri", "Sürüm",
               "Sonuç", "Bug ID", "Retest", "Kanıt"])
    levels = tc_source.requirement_levels()
    used: set[str] = set()
    for req, kind, title, prio in tc_source.all_reqs():
        ids = tc_source.tests_for_req(req)
        used.update(ids)
        risk = f"{levels[req][1]} ({levels[req][0]})" if req in levels else "-"
        ws.append([req, kind, title, prio, risk, story_for(req), ", ".join(ids),
                   levels_of(ids, by_id), "v1.0", "Not Run", None, None, None])
    dv = DataValidation(type="list", formula1='"' + ",".join(RESULTS) + '"', allow_blank=False)
    dv.add(f"J2:J{ws.max_row}")
    ws.add_data_validation(dv)
    style_sheet(ws, [9, 6, 34, 9, 13, 26, 60, 26, 7, 10, 10, 10, 20])
    return used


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
    errors = tc_source.validate()
    wb = Workbook()
    used = sheet_rtm(wb, by_id) | sheet_backward(wb) | sheet_br(wb)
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
    n_req = sum(1 for r in tc_source.all_reqs() if r[1] in ("FR", "NFR"))
    print(f"{TARGET.name} yazıldı. Kontroller geçti: {n_req} FR/NFR'nin tamamı testli, "
          f"{len(tc_source.ACS)} AC'nin tamamı testli, {len(tc_source.BR_TO_FR)} BR'nin tamamı testli, "
          f"tüm TC'ler geçerli ID'lere bağlı, Test_Cases ve RTM TC kümesi aynı ({len(used)}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
