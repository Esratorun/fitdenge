"""Dinamik test raporlarının Markdown kaynaklarını araç çıktısından üretir (Adım 8-A).

Çıktı (05_Dynamic_Testing/): Unit_Test_Report.md, Integration_Test_Report.md,
System_Test_Report.md. PDF'leri ``build_pdfs.py`` üretir. Rapordaki her sayı aşağıdaki
dosyalardan okunur; elle sayı yazılmaz (CLAUDE.md kural 12):

* ``Test_Results/junit_<sürüm>.xml`` – pytest JUnit (tam koşu),
* ``Coverage_Report/coverage.xml`` ve ``Coverage_Report/html/`` – pytest-cov (statement/branch),
* ``Coverage_Report/radon_cc.txt`` – ``radon cc -s -a src``; ``Coverage_Report/ruff.txt``,
* ``NFR01_Yuk_Testi/ozet.json``, ``NFR08_Yeniden_Baslatma/kanit.json``,
* ``02_Test_Planning/source/yurutme_kaydi.csv`` – TC bazında sonuç (build_yurutme_kaydi.py).

Kontrol: rapor sayımları her TC'nin en son yürütmesiyle (Test_Cases Ozet, RTM) aynı olmalı;
değilse rapor yazılmaz (çıkış kodu 1).

Kullanım (depo kökünden): ``.venv\\Scripts\\python 02_Test_Planning/source/build_test_reports.py
--surum v1.0-aday``
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import build_yurutme_kaydi
import tc_source

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DYN = REPO / "05_Dynamic_Testing"
SEVIYE_KLASOR = {"U": "tests.unit", "I": "tests.integration", "S": "tests.system", "N": "tests.nfr"}
SEVIYE_AD = {"U": "Unit", "I": "Integration", "S": "System", "N": "NFR"}


def junit_ozet(yol: Path) -> dict[str, Counter]:
    """Klasör (tests.unit …) → passed/failed/skipped/sure sayacı."""
    ozet: dict[str, Counter] = {}
    for case in ET.parse(yol).getroot().iter("testcase"):
        klasor = ".".join(case.get("classname", "").split(".")[:2])
        sayac = ozet.setdefault(klasor, Counter())
        if case.find("failure") is not None or case.find("error") is not None:
            sayac["failed"] += 1
        elif case.find("skipped") is not None:
            sayac["skipped"] += 1
        else:
            sayac["passed"] += 1
        sayac["sure_ms"] += round(float(case.get("time", "0")) * 1000)
    return ozet


def junit_kok(yol: Path) -> dict[str, str]:
    kok = ET.parse(yol).getroot()
    suite = kok if kok.tag == "testsuite" else kok.find("testsuite")
    return {k: suite.get(k, "") for k in ("tests", "failures", "errors", "skipped", "time",
                                            "timestamp", "hostname")}


def junit_basarisiz(yol: Path) -> list[str]:
    return [f"{c.get('classname')}::{c.get('name')}" for c in ET.parse(yol).getroot().iter("testcase")
            if c.find("failure") is not None or c.find("error") is not None]


def kapsam() -> dict[str, object]:
    kok = ET.parse(DYN / "Coverage_Report" / "coverage.xml").getroot()
    deger = {k: kok.get(k) for k in ("lines-valid", "lines-covered", "branches-valid",
                                    "branches-covered", "line-rate", "branch-rate")}
    paketler = []
    for paket in kok.iter("package"):
        paketler.append((paket.get("name"), float(paket.get("line-rate")) * 100,
                         float(paket.get("branch-rate")) * 100))
    return {"toplam": deger, "paketler": paketler}


def yuzde(pay: str, payda: str) -> str:
    return f"%{int(pay) * 100 / int(payda):.2f}".replace(".", ",")


def radon() -> dict[str, object]:
    metin = (DYN / "Coverage_Report" / "radon_cc.txt").read_text(encoding="utf-8")
    ccler = [(int(m.group(2)), m.group(1)) for m in re.finditer(r"^\s+[FMC] \d+:\d+ (\S+) - [A-F] \((\d+)\)",
                                                                metin, re.M)]
    ortalama = re.search(r"Average complexity: ([A-F]) \(([\d.]+)\)", metin)
    bloklar = re.search(r"(\d+) blocks \(classes, functions, methods\) analyzed", metin)
    en_yuksek = sorted(ccler, reverse=True)[:5]
    return {"blok": bloklar.group(1) if bloklar else "?",
            "ortalama": f"{ortalama.group(1)} ({ortalama.group(2)})" if ortalama else "?",
            "en_yuksek": en_yuksek, "asan": [c for c in ccler if c[0] > 10]}


def tum_kayit(surum: str) -> list[dict[str, str]]:
    return [r for r in build_yurutme_kaydi.kayit_oku() if r["Sürüm"] == surum]


def kayit(surum: str) -> list[dict[str, str]]:
    """Sürümün son koşusu (son satırın commit'i); önceki commit'lerdeki satırlar ayrı bölümde."""
    satirlar = tum_kayit(surum)
    son = satirlar[-1]["Commit SHA"]
    return [r for r in satirlar if r["Commit SHA"] == son]


def onceki_kosular(surum: str) -> list[str]:
    """Aynı sürümün daha önceki commit'lerinde yürütülen TC'ler (ör. hata bulunan ilk koşu)."""
    satirlar = tum_kayit(surum)
    son = satirlar[-1]["Commit SHA"]
    eski = [r for r in satirlar if r["Commit SHA"] != son]
    if not eski:
        return []
    md = ["## Önceki koşular ve yeniden test", "",
          f"Aşağıdaki satırlar aynı sürümün önceki commit'lerinde yürütüldü; son koşunun (`{son}`) "
          "sonucu yukarıdaki tablolardadır (yeniden test).", "",
          "| TC ID | Commit | Durum | Gerçek sonuç | Bug ID | Kanıt |", "|---|---|---|---|---|---|"]
    md += [f"| {r['TC ID']} | `{r['Commit SHA']}` | **{r['Durum']}** | {r['Gerçek sonuç']} | "
           f"{r['Bug ID'] or '-'} | `{r['Kanıt']}` |" for r in eski]
    return md + [""]


def tc_tablosu(satirlar: list[dict[str, str]], seviye: str) -> list[str]:
    tanim = {c["id"]: c for c in tc_source.test_cases()}
    cikti = ["| TC ID | İzlenen ID | Beklenen (özet) | Durum | Gerçek sonuç | Bug ID |",
             "|---|---|---|---|---|---|"]
    for r in satirlar:
        if not r["TC ID"].startswith(f"TC-{seviye}-"):
            continue
        c = tanim[r["TC ID"]]
        beklenen = c["expected"] if len(c["expected"]) <= 140 else c["expected"][:137] + "…"
        cikti.append(f"| {r['TC ID']} | {', '.join(c['trace'])} | {beklenen} | **{r['Durum']}** | "
                     f"{r['Gerçek sonuç']} | {r['Bug ID'] or '-'} |")
    return cikti


def durum_sayimi(satirlar: list[dict[str, str]], seviye: str) -> Counter:
    return Counter(r["Durum"] for r in satirlar if r["TC ID"].startswith(f"TC-{seviye}-"))


def sayim_tutarliligi(surum: str) -> list[str]:
    """24.1: rapor sayımları (son koşunun satırları) = her TC'nin en son yürütmesi
    (Test_Cases Ozet ve RTM'nin kullandığı ``seviye_sayimi``); her TC son koşuda bir kez."""
    satirlar = kayit(surum)
    hatalar = []
    tekrar = sorted(tc for tc, n in Counter(r["TC ID"] for r in satirlar).items() if n > 1)
    if tekrar:
        hatalar.append(f"Son koşuda birden fazla satırı olan TC: {tekrar}")
    beklenen = build_yurutme_kaydi.seviye_sayimi(surum)
    for seviye in tc_source.LEVEL_NAMES:
        bulunan = {d: durum_sayimi(satirlar, seviye).get(d, 0) for d in build_yurutme_kaydi.DURUMLAR}
        if bulunan != beklenen[seviye]:
            hatalar.append(f"TC-{seviye} rapor sayımı {bulunan} != en son yürütme {beklenen[seviye]}")
    return hatalar


KOD_NOTU = "`main` 18dacdd + BUG-009 düzeltmesi d761c95; Adım 8-A test/ölçüm araçları"


def ust_bilgi(baslik: str, surum: str, satirlar: list[dict[str, str]], junit: Path) -> list[str]:
    ilk = satirlar[0]
    kok = junit_kok(junit)
    return [f"# {baslik}", "",
            "| Alan | Değer |", "|---|---|",
            f"| Sürüm | {surum} (uygulama kodu: {KOD_NOTU}) |",
            f"| Commit | `{ilk['Commit SHA']}` (dal `test/adim8-sistem`) |",
            f"| Tarih | {ilk['Tarih']} |", f"| Yürüten | {ilk['Yürüten']} |",
            f"| Komut | `cd 03_Application; ..\\.venv\\Scripts\\python -m pytest` (pyproject.toml "
            "addopts: `-m \"not gercek_ai\"`, `--cov=src/fitdenge --cov-branch`, JUnit XML) |",
            f"| JUnit | `05_Dynamic_Testing/Test_Results/{junit.name}` – {kok['tests']} test, "
            f"{kok['failures']} failure, {kok['errors']} error, {kok['skipped']} skipped, "
            f"{float(kok['time']):.1f} sn |",
            "| Ortam | Windows 11, Python 3.12.9, pytest 9.2.0, pytest-cov 7.1.0, SQLite 3.45.3 "
            "(geçici dosya/bellek veritabanı), FoodRecognizer mock, Clock T0 = 08.12.2026 10:00 |",
            ""]


def kapsam_bolumu() -> list[str]:
    k = kapsam()
    t = k["toplam"]
    satir = ["## Kapsam (NFR-10, TC-N-24)", "",
             f"Statement {t['lines-covered']}/{t['lines-valid']} = "
             f"**{yuzde(t['lines-covered'], t['lines-valid'])}** (hedef ≥ %80); branch "
             f"{t['branches-covered']}/{t['branches-valid']} = "
             f"**{yuzde(t['branches-covered'], t['branches-valid'])}** (hedef ≥ %70). Ölçüm tüm "
             "otomatik testlerin tek koşusundan (unit + integration + system + NFR) alınmıştır; "
             "HTML rapor `05_Dynamic_Testing/Coverage_Report/html/index.html`.", "",
             "| Paket | Statement % | Branch % |", "|---|---|---|"]
    satir += [f"| {ad} | {ls:.2f} | {bs:.2f} |" for ad, ls, bs in k["paketler"]]
    return satir + [""]


def birim_entegrasyon(seviye: str, baslik: str, surum: str, junit: Path) -> str:
    satirlar = kayit(surum)
    ozet = junit_ozet(junit).get(SEVIYE_KLASOR[seviye], Counter())
    sayim = durum_sayimi(satirlar, seviye)
    basarisiz = [b for b in junit_basarisiz(junit) if b.startswith(SEVIYE_KLASOR[seviye])]
    md = ust_bilgi(baslik, surum, satirlar, junit)
    md += ["## Özet", "",
           f"- `{SEVIYE_KLASOR[seviye].replace('.', '/')}/` altındaki pytest örnekleri: "
           f"**{ozet['passed']} geçti, {ozet['failed']} kaldı, {ozet['skipped']} atlandı** "
           f"(toplam süre {ozet['sure_ms'] / 1000:.1f} sn).",
           f"- Test_Design TC-{seviye} sonuçları (yürütme kaydı): "
           + ", ".join(f"{d} {sayim.get(d, 0)}" for d in build_yurutme_kaydi.DURUMLAR)
           + f" – toplam {sum(sayim.values())}.",
           "- Bir TC, \"Planlanan test\" sütunundaki tüm pytest testleri (parametreli örnekleriyle) "
           "geçtiyse Pass sayılır (build_yurutme_kaydi.py).",
           f"- Başarısız test: {', '.join(basarisiz) if basarisiz else 'yok'}.", ""]
    md += kapsam_bolumu()
    md += [f"## TC-{seviye} sonuçları", "", *tc_tablosu(satirlar, seviye), ""]
    return "\n".join(md)


def nfr01() -> list[str]:
    yol = DYN / "NFR01_Yuk_Testi" / "ozet.json"
    if not yol.exists():
        return ["NFR-01 ölçüm çıktısı yok."]
    o = json.loads(yol.read_text(encoding="utf-8"))
    md = [f"Araç: Locust {o['ortam']['locust']}, `scripts/nfr01_yuk_testi.py` (commit "
          f"{o['ortam']['commit']}); {o['baslangic']} – {o['bitis']}. Test verisi (geçici yük "
          f"veritabanı, demo veritabanı değil): `{json.dumps(o['veri'], ensure_ascii=False)}`. "
          f"Sunucu: uvicorn tek süreç, 127.0.0.1. Parametreler: {o['parametreler']} (V-51..V-54). "
          "Ham sayılar: `05_Dynamic_Testing/NFR01_Yuk_Testi/` (`*_ham.csv` her istek, "
          "`*_stats.csv` Locust, `ozet.json`).", "",
          "| Senaryo | Uç nokta | İstek | Hatalı | Hata % | p50 ms | p95 ms | Maks ms | "
          "Beklenen | Gerçek |", "|---|---|---|---|---|---|---|---|---|---|"]
    for ad, kosu in o["kosular"].items():
        for r in kosu["sonuc"]:
            gercek = ("Hedef tuttu" if r["p95_hedef_tuttu"] and r["hata_hedef_tuttu"]
                      else "HEDEF TUTMADI")
            md.append(f"| {'AnaYuk' if ad == 'ana' else 'OdaYoklama'} | {r['uc_nokta']} | "
                      f"{r['istek']} | {r['hatali']} | {r['hata_orani_yuzde']} | {r['p50_ms']} | "
                      f"{r['p95_ms']} | {r['maks_ms']} | p95 ≤ 2000 ms, hata ≤ %1 | {gercek} |")
    return md + [""]


def nfr08() -> list[str]:
    yol = DYN / "NFR08_Yeniden_Baslatma" / "kanit.json"
    if not yol.exists():
        return ["NFR-08 ölçüm çıktısı yok."]
    k = json.loads(yol.read_text(encoding="utf-8"))
    md = [f"Araç: `scripts/nfr08_yeniden_baslatma.py` (commit {k['ortam']['commit']}); "
          f"{k['baslangic']} – {k['bitis']}. Süreç A pid {k['a_pid']} → durdurma "
          f"({k['durdurma']['yontem']}, çıkış kodu {k['durdurma']['cikis_kodu']}, port kapalı: "
          f"{k['durdurma']['port_kapali']}) → süreç B pid {k['b_pid']}, aynı SQLite dosyası. "
          f"Karşılaştırılan kayıt grupları: {', '.join(k['once'])}.", "",
          "| Kontrol | Sonuç |", "|---|---|"]
    md += [f"| {ad} | {'Geçti' if ok else 'KALDI'} |" for ad, ok in k["sonuc"].items()]
    md += ["", f"NFR-04 veritabanı kaydı: `{json.dumps(k['nfr04_db'], ensure_ascii=False)}`.", "",
           "NFR-09 hata yanıtları (gerçek sunucu, AI anahtarı yok):", "",
           "| Senaryo | HTTP | Gövde anahtarları | Stack trace / SQL |", "|---|---|---|---|"]
    md += [f"| {ad} | {h['kod']} | {', '.join(h['anahtarlar'] or [])} | {h['sizinti'] or 'yok'} |"
           for ad, h in k["nfr09"]["hata_yanitlari"].items()]
    md += ["", f"AI kapalıyken çalışan işlevler (HTTP kodu): `{k['nfr09']['calisan_islevler']}`.",
           f"Log: {k['log']['zaman_damgali_kayit']} zaman damgalı kayıt; ilk: "
           f"`{k['log']['ilk_kayit']}`.", ""]
    return md


def radon_bolumu() -> list[str]:
    r = radon()
    ruff = (DYN / "Coverage_Report" / "ruff.txt").read_text(encoding="utf-8").strip()
    md = [f"Radon 6.0.1 (`radon cc -s -a src`, çıktı `05_Dynamic_Testing/Coverage_Report/"
          f"radon_cc.txt`): {r['blok']} blok, ortalama {r['ortalama']}; CC > 10 olan fonksiyon "
          f"sayısı **{len(r['asan'])}**. En yüksek beş: "
          + ", ".join(f"{ad} ({cc})" for cc, ad in r["en_yuksek"]) + ".",
          f"Ruff (`ruff check .`, çıktı `Coverage_Report/ruff.txt`): `{ruff.splitlines()[-1]}`.", ""]
    return md


NFR_SATIRLARI = [
    ("NFR-01", ["TC-N-01"], "Yük testi (Locust)", "nfr01"),
    ("NFR-02", ["TC-N-02", "TC-N-03"], "Performans ölçümü + zaman aşımı mock", None),
    ("NFR-03", ["TC-N-04", "TC-N-05"], "Doğruluk ölçümü", None),
    ("NFR-04", ["TC-N-06", "TC-N-07"], "Veritabanı kaydı + kod incelemesi", None),
    ("NFR-05", ["TC-N-08", "TC-N-09", "TC-N-10", "TC-N-11", "TC-N-12", "TC-N-13", "TC-N-14",
                "TC-N-15", "TC-N-16", "TC-N-17", "TC-N-26", "TC-N-27"], "Yetkisiz erişim", None),
    ("NFR-06", ["TC-N-18"], "Girdi doğrulama (API'ye doğrudan istek)", None),
    ("NFR-07", ["TC-N-19"], "Kullanılabilirlik görev testi (manuel)", None),
    ("NFR-08", ["TC-N-20", "TC-N-21"], "Gerçek yeniden başlatma + transaction", "nfr08"),
    ("NFR-09", ["TC-N-22", "TC-N-23"], "Hata enjeksiyonu, AI kapalı, log", None),
    ("NFR-10", ["TC-N-24", "TC-N-25"], "Kapsam + karmaşıklık", "radon"),
]


def sistem(surum: str, junit: Path, notlar: str) -> str:
    satirlar = kayit(surum)
    durum = {r["TC ID"]: r for r in satirlar}
    md = ust_bilgi("FitDenge – Sistem Testi Raporu (System Test Report, NFR dahil)", surum,
                   satirlar, junit)
    s_sayim, n_sayim = durum_sayimi(satirlar, "S"), durum_sayimi(satirlar, "N")
    ozet = junit_ozet(junit)
    md += ["## Özet", "",
           "- TC-S: " + ", ".join(f"{d} {s_sayim.get(d, 0)}" for d in build_yurutme_kaydi.DURUMLAR)
           + f" (toplam {sum(s_sayim.values())}).",
           "- TC-N: " + ", ".join(f"{d} {n_sayim.get(d, 0)}" for d in build_yurutme_kaydi.DURUMLAR)
           + f" (toplam {sum(n_sayim.values())}).",
           f"- pytest `tests/system/`: {ozet.get('tests.system', Counter())['passed']} geçti, "
           f"{ozet.get('tests.system', Counter())['failed']} kaldı; `tests/nfr/`: "
           f"{ozet.get('tests.nfr', Counter())['passed']} geçti, "
           f"{ozet.get('tests.nfr', Counter())['failed']} kaldı.", "", notlar, "",
           "## TC-S sonuçları", "", *tc_tablosu(satirlar, "S"), "",
           "## NFR sonuçları", "",
           "| NFR | Teknik | TC | Durum |", "|---|---|---|---|"]
    for nfr, tcler, teknik, _ in NFR_SATIRLARI:
        md.append(f"| {nfr} | {teknik} | " + ", ".join(tcler) + " | "
                  + ", ".join(f"{tc}: {durum[tc]['Durum']}" for tc in tcler) + " |")
    md += [""]
    bolumler = {"nfr01": nfr01, "nfr08": nfr08, "radon": radon_bolumu}
    for nfr, tcler, teknik, ek in NFR_SATIRLARI:
        md += [f"### {nfr} – {teknik}", ""]
        md += [f"- **{tc}** – {durum[tc]['Durum']}: {durum[tc]['Gerçek sonuç']}"
               + (f" Kanıt: `{durum[tc]['Kanıt']}`." if durum[tc]["Kanıt"] else "")
               for tc in tcler]
        md += [""] + (bolumler[ek]() if ek else [])
    md += kapsam_bolumu()
    md += ["## TC-N sonuçları (tam tablo)", "", *tc_tablosu(satirlar, "N"), ""]
    md += onceki_kosular(surum)
    return "\n".join(md)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--surum", required=True)
    parser.add_argument("--notlar", type=Path, default=DYN / "System_Test_Notlari.md",
                        help="sistem raporuna aynen eklenen gözlem metni (bulgular, sınırlar)")
    args = parser.parse_args()
    junit = DYN / "Test_Results" / f"junit_{args.surum}.xml"
    hatalar = sayim_tutarliligi(args.surum)
    if hatalar:
        print("Kontrol hatası:\n- " + "\n- ".join(hatalar), file=sys.stderr)
        return 1
    notlar = args.notlar.read_text(encoding="utf-8") if args.notlar.exists() else ""
    (DYN / "Unit_Test_Report.md").write_text(
        birim_entegrasyon("U", "FitDenge – Birim Testi Raporu (Unit Test Report)", args.surum,
                          junit), encoding="utf-8")
    (DYN / "Integration_Test_Report.md").write_text(
        birim_entegrasyon("I", "FitDenge – Entegrasyon Testi Raporu (Integration Test Report)",
                          args.surum, junit), encoding="utf-8")
    (DYN / "System_Test_Report.md").write_text(sistem(args.surum, junit, notlar),
                                               encoding="utf-8")
    print("Unit/Integration/System_Test_Report.md yazıldı")
    return 0


if __name__ == "__main__":
    sys.exit(main())
