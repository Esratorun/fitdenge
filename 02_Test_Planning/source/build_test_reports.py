"""Dinamik test raporlarının Markdown kaynaklarını araç çıktısından üretir (Adım 8-A).

Çıktı (05_Dynamic_Testing/): Unit_Test_Report.md, Integration_Test_Report.md,
System_Test_Report.md. PDF'leri ``build_pdfs.py`` üretir. Rapordaki her sayı aşağıdaki
dosyalardan okunur; elle sayı yazılmaz (CLAUDE.md kural 12):

* ``Test_Results/junit_<sürüm>.xml`` – pytest JUnit (tam koşu),
* ``Coverage_Report/coverage.xml`` ve ``Coverage_Report/html/`` – pytest-cov (statement/branch),
* ``Coverage_Report/radon_cc.txt`` – ``radon cc -s -a src``; ``Coverage_Report/ruff.txt``,
* ``NFR01_Yuk_Testi/ozet.json``, ``NFR08_Yeniden_Baslatma/kanit.json``,
* ``NFR02_Olcum/sonuclar.csv``, ``NFR03_Olcum/sonuclar.csv`` (Adım 8-B AI ölçümü, v1.1),
  ``NFR02_Olcum_v1_1_duzeltme/``, ``NFR03_Olcum_v1_1_duzeltme/`` (BUG-011 düzeltmesi sonrası) ve
  ``02_Test_Planning/Test_Data/ai_50/etiketler.csv`` (set, görsel kaynak ve lisansları),
* ``02_Test_Planning/source/yurutme_kaydi.csv`` – TC bazında sonuç (build_yurutme_kaydi.py).

Kontrol: rapor sayımları her TC'nin en son yürütmesiyle (Test_Cases Ozet, RTM) aynı olmalı;
değilse rapor yazılmaz (çıkış kodu 1).

Kullanım (depo kökünden): ``.venv\\Scripts\\python 02_Test_Planning/source/build_test_reports.py
--surum v1.0-aday``
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal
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
    ("NFR-02", ["TC-N-02", "TC-N-03"], "Performans ölçümü + zaman aşımı mock", "ai_ref"),
    ("NFR-03", ["TC-N-04", "TC-N-05"], "Doğruluk ölçümü", "ai_ref"),
    ("NFR-04", ["TC-N-06", "TC-N-07"], "Veritabanı kaydı + kod incelemesi", None),
    ("NFR-05", ["TC-N-08", "TC-N-09", "TC-N-10", "TC-N-11", "TC-N-12", "TC-N-13", "TC-N-14",
                "TC-N-15", "TC-N-16", "TC-N-17", "TC-N-26", "TC-N-27"], "Yetkisiz erişim", None),
    ("NFR-06", ["TC-N-18"], "Girdi doğrulama (API'ye doğrudan istek)", None),
    ("NFR-07", ["TC-N-19"], "Kullanılabilirlik görev testi (manuel)", None),
    ("NFR-08", ["TC-N-20", "TC-N-21"], "Gerçek yeniden başlatma + transaction", "nfr08"),
    ("NFR-09", ["TC-N-22", "TC-N-23"], "Hata enjeksiyonu, AI kapalı, log", None),
    ("NFR-10", ["TC-N-24", "TC-N-25"], "Kapsam + karmaşıklık", "radon"),
]


# Adım 8-B – NFR-02 / NFR-03 resmi ölçümü (gerçek AI servisi). Ölçüm v1.1 kodunda yapıldı;
# sonuçlar yürütme kaydının v1.1 satırlarından ve betik çıktılarından okunur.
AI_SURUM = "v1.1"
AI_TC = ("TC-N-02", "TC-N-04", "TC-N-05")
AI_SET = REPO / "02_Test_Planning" / "Test_Data" / "ai_50"
NFR02_CSV = DYN / "NFR02_Olcum" / "sonuclar.csv"
NFR03_CSV = DYN / "NFR03_Olcum" / "sonuclar.csv"
# BUG-011 (Issue #27) düzeltmesi sonrası yeniden ölçüm (kısmi yeniden yürütme; ilk koşu klasörleri
# değişmez). Sonuçlar yürütme kaydının bu sürüm satırlarından ve betik çıktılarından okunur.
DUZ_SURUM = "v1.2-aday (1a32241, BUG-011 düzeltmesi)"
DUZ_TC = ("TC-N-02", "TC-N-05")
NFR02_DUZ_CSV = DYN / "NFR02_Olcum_v1_1_duzeltme" / "sonuclar.csv"
NFR03_DUZ_CSV = DYN / "NFR03_Olcum_v1_1_duzeltme" / "sonuclar.csv"


def _csv_oku(yol: Path) -> list[dict[str, str]]:
    with yol.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _sayi(deger: Decimal) -> str:
    return str(deger).replace(".", ",")


def _oran(pay: int, payda: int) -> str:
    return _sayi((Decimal(pay) * 100 / payda).quantize(Decimal("0.01")))


def _hata_sayimi(satirlar: list[dict[str, str]]) -> dict[str, int]:
    return {kod: sum(r["hata"].startswith(kod) for r in satirlar) for kod in ("504", "503")}


def ai_gorsel_boyutu() -> tuple[int, int, int]:
    """(fotoğraf sayısı, uzun kenarı 1600 px'ten büyük olan, uzun kenar medyanı) – Pillow ile."""
    from PIL import Image  # yalnızca rapor üretiminde (03_Application bağımlılığı)

    kenarlar = []
    for yol in sorted(AI_SET.glob("*.jpg")):
        with Image.open(yol) as resim:
            kenarlar.append(max(resim.size))
    kenarlar.sort()
    return len(kenarlar), sum(k > 1600 for k in kenarlar), kenarlar[len(kenarlar) // 2]


def ai_istatistik(n3_yol: Path = NFR03_CSV, n2_yol: Path = NFR02_CSV) -> dict[str, object]:
    """Set doğrulaması ve NFR-02/NFR-03 sayıları – yalnızca betik çıktılarından (kural 12)."""
    etiket = _csv_oku(AI_SET / "etiketler.csv")
    n3, n2 = _csv_oku(n3_yol), _csv_oku(n2_yol)
    secili = {r["dosya"] for r in etiket if r["nfr02_secili"] == "evet"}
    if {r["dosya"] for r in n3} != {r["dosya"] for r in etiket} or {r["dosya"] for r in n2} != secili:
        raise ValueError("NFR-02/NFR-03 çıktısındaki fotoğraflar etiketler.csv ile aynı değil")
    sureler = sorted(Decimal(r["sure_sn"]) for r in n2)

    def yuzdelik(p: int) -> Decimal:  # nearest-rank (betikle aynı yöntem)
        return sureler[math.ceil(p * len(sureler) / 100) - 1]

    basarili3 = [r for r in n3 if not r["hata"]]
    en_uzun = max(n2, key=lambda r: Decimal(r["sure_sn"]))
    return {
        "foto": len(etiket), "besin": len({r["beklenen_besin"] for r in etiket}),
        "secili": len(secili),
        "n3_isabet": sum(r["isabet"] == "evet" for r in n3), "n3_toplam": len(n3),
        "n3_hata": _hata_sayimi(n3), "n3_basarili": len(basarili3),
        "n3_basarili_isabet": sum(r["isabet"] == "evet" for r in basarili3),
        "n2_toplam": len(n2),
        "n2_hedef": sum(Decimal(r["sure_sn"]) <= 5 and not r["hata"] for r in n2),
        "p50": yuzdelik(50), "p90": yuzdelik(90), "maks": sureler[-1], "min": sureler[0],
        "n2_hata": _hata_sayimi(n2), "en_uzun": en_uzun,
        "n3_maks": max(Decimal(r["sure_sn"]) for r in n3),
    }


def ai_satirlari(surum: str = AI_SURUM, tcler: tuple[str, ...] = AI_TC) -> dict[str, dict[str, str]]:
    satirlar = {r["TC ID"]: r for r in tum_kayit(surum) if r["TC ID"] in tcler}
    eksik = [tc for tc in tcler if tc not in satirlar]
    if eksik:
        raise ValueError(f"Yürütme kaydında {surum} satırı yok: {eksik}")
    return satirlar


def ai_tutarlilik(st: dict[str, object], satir: dict[str, dict[str, str]]) -> list[str]:
    """Yürütme kaydındaki gerçek sonuç metni ile betik çıktısından hesaplanan değerler aynı mı."""
    beklenen = {
        "TC-N-02": [f"{st['n2_hedef']}/{st['n2_toplam']} = %{_oran(st['n2_hedef'], st['n2_toplam'])}",
                    f"p90 {_sayi(st['p90'])} sn", f"en yüksek {_sayi(st['maks'])} sn"],
        "TC-N-05": [f"{st['n3_isabet']}/{st['n3_toplam']} = %{_oran(st['n3_isabet'], st['n3_toplam'])}",
                    f"504: {st['n3_hata']['504']}, 503: {st['n3_hata']['503']}"],
    }
    hatalar = [f"{tc}: '{parca}' yürütme kaydında yok" for tc, parcalar in beklenen.items()
               for parca in parcalar if parca not in satir[tc]["Gerçek sonuç"]]
    durum = {"TC-N-02": st["n2_hedef"] * 10 >= st["n2_toplam"] * 9,
             "TC-N-05": st["n3_isabet"] * 10 >= st["n3_toplam"] * 7}
    hatalar += [f"{tc}: durum {satir[tc]['Durum']} hesaplanan sonuçla uyuşmuyor"
                for tc, tuttu in durum.items() if satir[tc]["Durum"] != ("Pass" if tuttu else "Fail")]
    return hatalar


def _karar(tuttu: bool) -> str:
    return "Karşılandı" if tuttu else "**Karşılanmadı**"


def ai_ref() -> list[str]:
    satir, duz = ai_satirlari(), ai_satirlari(DUZ_SURUM, DUZ_TC)
    return [f"- {AI_SURUM} resmi ölçüm (Adım 8-B): " + "; ".join(
        f"{tc} **{satir[tc]['Durum']}**" for tc in AI_TC) + " – ayrıntı \"Adım 8-B\" bölümünde.",
        f"- Düzeltme sonrası ölçüm ({DUZ_SURUM}): " + "; ".join(
        f"{tc} **{duz[tc]['Durum']}**" for tc in DUZ_TC) + " – ayrıntı \"Düzeltme sonrası ölçüm\" bölümünde.",
        ""]


def ai_bolumu() -> list[str]:
    st, satir = ai_istatistik(), ai_satirlari()
    h3, h2 = st["n3_hata"], st["n2_hata"]
    uzun = st["en_uzun"]
    tuttu3 = st["n3_isabet"] * 10 >= st["n3_toplam"] * 7
    tuttu2 = st["n2_hedef"] * 10 >= st["n2_toplam"] * 9
    adet, buyuk, medyan = ai_gorsel_boyutu()
    md = ["## Adım 8-B – AI ölçümleri (NFR-02, NFR-03; v1.1 kodu)", "",
          f"Yukarıdaki tablolar v1.0-aday koşusudur ve değişmedi. NFR-02/NFR-03 resmi ölçümü v1.1 "
          f"kodunda (`{satir['TC-N-05']['Commit SHA']}`) gerçek AI servisiyle yapıldı; ölçüm kuralı "
          "Test_Design §7.1 (her fotoğraf bir kez gönderilir, 503/504 tekrar denenmez; NFR-03'te "
          "isabetsiz, NFR-02'de hedefi karşılamayan sayılır). Sonuçlar seçilmeden, betik çıktısı "
          "olduğu gibi raporlanır.", "",
          f"- Set: `02_Test_Planning/Test_Data/ai_50/` – {st['foto']} fotoğraf, {st['besin']} farklı "
          f"besin, NFR-02 için seçili {st['secili']} fotoğraf (`etiketler.csv`, `nfr02_secili`); "
          "`scripts/nfr_etiket_dogrula.py` ile doğrulandı. Hazırlayan: Hülya Cerit. Fotoğraf "
          f"boyutları: {adet} fotoğrafın {buyuk} tanesinde uzun kenar 1600 px'ten büyük, uzun "
          f"kenar medyanı {medyan} px (Pillow ile okundu).", "",
          "| Ölçüm | Değer | Hedef | Sonuç |", "|---|---|---|---|",
          f"| NFR-03 – doğru besin ilk 3 aday arasında (TC-N-05) | {st['n3_isabet']}/{st['n3_toplam']} = "
          f"%{_oran(st['n3_isabet'], st['n3_toplam'])} | ≥ %70 | {_karar(tuttu3)} |",
          f"| NFR-03 – servis hatası (isabetsiz sayıldı) | {h3['504'] + h3['503']} (504: {h3['504']}, "
          f"503: {h3['503']}) | – | – |",
          f"| NFR-03 – servis hatası almayan fotoğraflarda isabet | {st['n3_basarili_isabet']}/"
          f"{st['n3_basarili']} | – (bilgi) | – |",
          f"| NFR-02 – ≤ 5 sn ve servis hatasız istek (TC-N-02) | {st['n2_hedef']}/{st['n2_toplam']} = "
          f"%{_oran(st['n2_hedef'], st['n2_toplam'])} | ≥ %90 | {_karar(tuttu2)} |",
          f"| NFR-02 – süre p50 / p90 / en yüksek (nearest-rank) | {_sayi(st['p50'])} / "
          f"{_sayi(st['p90'])} / {_sayi(st['maks'])} sn | p90 ≤ 5 sn | {_karar(st['p90'] <= 5)} |",
          f"| NFR-02 – servis hatası | {h2['504'] + h2['503']} (504: {h2['504']}, 503: {h2['503']}) "
          "| – | – |", ""]
    md += [f"- **{tc}** – {satir[tc]['Durum']}: {satir[tc]['Gerçek sonuç']}. Kanıt: `{satir[tc]['Kanıt']}`."
           for tc in AI_TC]
    md += ["",
           f"- En yüksek süre ({_sayi(st['maks'])} sn, `{uzun['dosya']}`) uygulamanın 504 yanıtıdır; "
           f"betik çıktısındaki servis hatası: `{uzun['servis_hatasi'] or '-'}`. Uygulama 10 sn'de "
           "yanıt beklemeyi bırakmasına rağmen ölçülen sürenin bu kadar uzun olmasının nedeni "
           "doğrulanmadı (kalan risk listesinde).", ""]
    return md


def _hata(h: dict[str, int]) -> str:
    return f"{h['504'] + h['503']} (504: {h['504']}, 503: {h['503']})"


def ai_duzeltme_bolumu() -> list[str]:
    """BUG-011 düzeltmesi sonrası NFR-02/NFR-03 ölçümü, ilk koşuyla yan yana (Issue #27)."""
    ilk, son = ai_istatistik(), ai_istatistik(NFR03_DUZ_CSV, NFR02_DUZ_CSV)
    s_ilk, s_son = ai_satirlari(), ai_satirlari(DUZ_SURUM, DUZ_TC)
    tuttu3 = son["n3_isabet"] * 10 >= son["n3_toplam"] * 7
    tuttu2 = son["n2_hedef"] * 10 >= son["n2_toplam"] * 9
    adet, buyuk, medyan = ai_gorsel_boyutu()

    def oran(st: dict[str, object], pay: str, payda: str) -> str:
        return f"{st[pay]}/{st[payda]} = %{_oran(st[pay], st[payda])}"

    ilk_c, son_c = s_ilk["TC-N-05"]["Commit SHA"], s_son["TC-N-05"]["Commit SHA"]
    md = ["## Düzeltme sonrası ölçüm (BUG-011, Issue #27)", "",
          f"NFR-02 ve NFR-03, BUG-011 düzeltmesinden sonra (`main` `{son_c}`, PR #28) aynı setle "
          "(`ai_50`), aynı betiklerle ve aynı kuralla (Test_Design §7.1: her fotoğraf bir kez, "
          "503/504 tekrar denenmez ve başarısız sayılır) yeniden ölçüldü. Her ölçüm **tek koşudur**; "
          "koşu seçilmedi, tekrar edilmedi. İlk koşunun klasörleri ve yürütme kaydı satırları "
          f"değiştirilmedi; düzeltme sonrası satırlar yürütme kaydında `{DUZ_SURUM}` sürümüyle ayrıca "
          "durur (kısmi yeniden yürütme; Test_Cases Ozet'i son tam koşuyu, v1.1'i sayar).", "",
          f"| Ölçüm | İlk koşu (v1.1, `{ilk_c}`) | Düzeltme sonrası (`{son_c}`) | Hedef | Sonuç (düzeltme sonrası) |",
          "|---|---|---|---|---|",
          f"| NFR-03 – doğru besin ilk 3 aday arasında (TC-N-05) | {oran(ilk, 'n3_isabet', 'n3_toplam')} | "
          f"{oran(son, 'n3_isabet', 'n3_toplam')} | ≥ %70 | {_karar(tuttu3)} |",
          f"| NFR-03 – servis hatası (isabetsiz sayıldı) | {_hata(ilk['n3_hata'])} | {_hata(son['n3_hata'])} | – | – |",
          f"| NFR-03 – servis hatası almayan fotoğraflarda isabet | {ilk['n3_basarili_isabet']}/{ilk['n3_basarili']} | "
          f"{son['n3_basarili_isabet']}/{son['n3_basarili']} | – (bilgi) | – |",
          f"| NFR-03 – en yüksek istek süresi | {_sayi(ilk['n3_maks'])} sn | {_sayi(son['n3_maks'])} sn | – (bilgi) | – |",
          f"| NFR-02 – ≤ 5 sn ve servis hatasız istek (TC-N-02) | {oran(ilk, 'n2_hedef', 'n2_toplam')} | "
          f"{oran(son, 'n2_hedef', 'n2_toplam')} | ≥ %90 | {_karar(tuttu2)} |",
          f"| NFR-02 – süre p50 / p90 (nearest-rank) | {_sayi(ilk['p50'])} / {_sayi(ilk['p90'])} sn | "
          f"{_sayi(son['p50'])} / {_sayi(son['p90'])} sn | p90 ≤ 5 sn | {_karar(son['p90'] <= 5)} |",
          f"| NFR-02 – en düşük / en yüksek süre | {_sayi(ilk['min'])} / {_sayi(ilk['maks'])} sn | "
          f"{_sayi(son['min'])} / {_sayi(son['maks'])} sn | – (bilgi) | – |",
          f"| NFR-02 – servis hatası | {_hata(ilk['n2_hata'])} | {_hata(son['n2_hata'])} | – | – |", ""]
    md += [f"- **{tc}** ({DUZ_SURUM}) – {s_son[tc]['Durum']}: {s_son[tc]['Gerçek sonuç']}. "
           f"Kanıt: `{s_son[tc]['Kanıt']}`." for tc in DUZ_TC]
    md += ["", "**Düzeltmede değişenler (BUG-011, PR #28):**", "",
           f"- Görsel küçültme (V-62): uzun kenarı 1600 px'ten büyük fotoğraf Gemini'ye gitmeden önce "
           f"1600 px'e küçültülür (EXIF yönü uygulanır, JPEG kalite 85). Sette {adet} fotoğrafın "
           f"{buyuk} tanesi 1600 px'ten büyük (uzun kenar medyanı {medyan} px); ilk koşuda bunlar "
           "olduğu gibi gönderiliyordu.",
           "- Süre aşımında arka plan işinin iptali: 10 sn toplam süre dolunca 504 döner (değer ve mesaj "
           "aynı), arka plandaki işin geç gelen sonucu yok sayılır ve sonraki isteği etkilemez.",
           "- İyileşmenin bu iki değişiklikten hangisinden ne kadar geldiği ayrı ayrı ölçülmedi.", "",
           "**Dürüst uyarılar:**", "",
           "- Her ölçüm tek koşudur; servis tarafı yük ve ağ koşulları farklı bir koşuda sonucu "
           "değiştirebilir. Ölçüm Esra Torun'un bilgisayarında, ücretsiz katmanda yapıldı.",
           f"- Gemini servis dalgalanması sürüyor: NFR-03 koşusunda {_hata(son['n3_hata'])} servis "
           "hatası oldu ve isabetsiz sayıldı; 504'ler 10 sn sınırında kesildi.",
           f"- İlk koşudaki {_sayi(ilk['maks'])} sn'lik isteğin (`{ilk['en_uzun']['dosya']}`) kesin "
           f"nedeni doğrulanamadı; yeni koşularda en yüksek süre NFR-02'de {_sayi(son['maks'])} sn, "
           f"NFR-03'te {_sayi(son['n3_maks'])} sn (504 sınırı).",
           "- Kapsam ve set aynı (`ai_50`, 50 fotoğraf / NFR-02 için 30 seçili fotoğraf); set dışı "
           "fotoğraflar için genelleme yapılmaz. NFR-03'ün ikinci testi TC-N-04 (ön deneme) bu sürümde "
           "yeniden koşulmadı; RTM'de NFR-03 bu yüzden \"Kısmi\" görünür.",
           "- BUG-011 yeniden testi (Hülya Cerit) ve kapanış koşulları değerlendirmesi bekleniyor "
           "(Bug_Report BUG-011, durum Retest).", "",
           "**SRS NFR-03 notu:** SRS, NFR-03 hedefi tutmazsa Change Request öngörür. Düzeltme sonrası "
           "ölçümde hedef karşılandığı için Change Request açılmadı; ilk koşunun Fail sonucu yürütme "
           "kaydında ve bu raporda kalır.", ""]
    return md


def kalan_risk_bolumu() -> list[str]:
    uzun = ai_istatistik()["en_uzun"]
    if "WriteTimeout" not in uzun["servis_hatasi"]:  # risk metni betik çıktısıyla uyuşmalı (PR #26, 26.3)
        raise ValueError("En uzun NFR-02 isteğinin servis hatası WriteTimeout değil; risk metnini güncelleyin")
    son = ai_istatistik(NFR03_DUZ_CSV, NFR02_DUZ_CSV)
    return ["## Kalan riskler ve önerilen aksiyonlar (Adım 8-B, düzeltme sonrası güncel)", "",
            "* **R-27 (Risk_Analysis.xlsx; R-13 gerçekleşti) – kapandı:** NFR-02 ve NFR-03 hedefleri "
            "v1.1 ilk koşusunda karşılanmadı; BUG-011 düzeltmesinden sonra aynı setle yapılan tek "
            "koşuda karşılandı (\"Düzeltme sonrası ölçüm\" bölümü). Hülya Cerit BUG-011 retestini "
            "yaptı (Issue #27 yorumu, 12.12.2026 19:37: Retest Pass; PR #29 onayı); BUG-011 Closed, "
            "R-27 Kapandı. Kullanıcı etkisi değişmedi: kullanıcı onayı olmadan kayıt yapılmaz, "
            "metinle arama her zaman kullanılabilir (V-05).",
            f"* **R-28 – Gemini kota / servis dalgalanması (503/504):** düzeltme sonrası NFR-03 "
            f"koşusunda {_hata(son['n3_hata'])} servis hatası oldu (NFR-02 koşusunda "
            f"{_hata(son['n2_hata'])}). Ücretsiz katman kotası ve servis yükü sonucu koşudan koşuya "
            "değiştirebilir; NFR-03 marjı (hedef %70) bu hatalara duyarlıdır. Önerilen aksiyon: "
            "teslim öncesi ölçüm koşullarının (katman, saat) kayda geçirilmesi; hatalar §7.1 gereği "
            "tekrar denenmez.",
            "* **Önerilen aksiyon – Change Request:** gerekmedi; NFR-03 hedefi düzeltme sonrası "
            "ölçümde karşılandı (SRS NFR-03 notu yukarıda).",
            "* **İnceleme bulgusu (Adım 8-B) – düzeltildi:** fotoğrafın küçültülmeden gönderilmesi ve "
            "süre aşımı sonrası arka plan işi BUG-011 (Issue #27, PR #28) ile düzeltildi; 10 sn değeri "
            "ve 504 mesajı değişmedi. Retest Pass (Hülya Cerit, 12.12.2026); BUG-011 Closed.",
            f"* **Uzun süren istek (NFR-02, ilk koşu, `{uzun['dosya']}`):** Bir istek 10 sn zaman "
            f"aşımına rağmen {_sayi(Decimal(uzun['sure_sn']))} sn sürdü (WriteTimeout ile biten 504); "
            "nedeni doğrulanamadı. Düzeltme sonrası koşularda tekrarlanmadı (en yüksek "
            f"{_sayi(son['maks'])} sn NFR-02, {_sayi(son['n3_maks'])} sn NFR-03); tek koşuya "
            "dayandığı için risk listesinde izlenir.",
            "* **Ölçüm sınırı:** her ölçüm tek bilgisayardan, ücretsiz katmanda, tek seferde yapıldı; "
            "NFR-02 süresi tanıyıcı çağrısının süresidir (HTTP yükleme süresi dahil değildir).", ""]


def kaynaklar_bolumu() -> list[str]:
    etiket = _csv_oku(AI_SET / "etiketler.csv")
    wiki = [r for r in etiket if r["kaynak_turu"] == "Wikimedia Commons"]
    pexels = [r for r in etiket if r["kaynak_turu"] == "Pexels"]
    md = ["## Kaynaklar – AI test seti görselleri (ai_50)", "",
          f"Set `02_Test_Planning/Test_Data/ai_50/` ({len(etiket)} fotoğraf); dosya başına kaynak ve "
          "lisans `etiketler.csv` ve `kaynaklar.txt` dosyalarındadır.", "",
          "| Dosya | Yazar | Lisans | Kaynak |", "|---|---|---|---|"]
    for r in wiki:
        lisans, _, yazar = r["lisans"].partition(" (")
        md.append(f"| {r['dosya']} | {yazar.rstrip(')')} | {lisans} | {r['kaynak_url']} |")
    lisanslar = sorted({r["lisans"] for r in pexels})
    md += ["", f"- Diğer {len(pexels)} fotoğraf Pexels'tendir; lisans: {', '.join(lisanslar)} "
           "(https://www.pexels.com/license/). Her fotoğrafın Pexels sayfası `etiketler.csv` "
           "`kaynak_url` sütunundadır.", ""]
    if len(wiki) + len(pexels) != len(etiket):
        raise ValueError("etiketler.csv'de Wikimedia/Pexels dışında kaynak türü var")
    return md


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
    bolumler = {"nfr01": nfr01, "nfr08": nfr08, "radon": radon_bolumu, "ai_ref": ai_ref}
    for nfr, tcler, teknik, ek in NFR_SATIRLARI:
        md += [f"### {nfr} – {teknik}", ""]
        md += [f"- **{tc}** – {durum[tc]['Durum']}: {durum[tc]['Gerçek sonuç']}"
               + (f" Kanıt: `{durum[tc]['Kanıt']}`." if durum[tc]["Kanıt"] else "")
               for tc in tcler]
        md += [""] + (bolumler[ek]() if ek else [])
    md += ai_bolumu() + ai_duzeltme_bolumu() + kalan_risk_bolumu()
    md += kapsam_bolumu()
    md += ["## TC-N sonuçları (tam tablo)", "", *tc_tablosu(satirlar, "N"), ""]
    md += onceki_kosular(surum)
    md += kaynaklar_bolumu()
    return "\n".join(md)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--surum", required=True)
    parser.add_argument("--notlar", type=Path, default=DYN / "System_Test_Notlari.md",
                        help="sistem raporuna aynen eklenen gözlem metni (bulgular, sınırlar)")
    args = parser.parse_args()
    junit = DYN / "Test_Results" / f"junit_{args.surum}.xml"
    hatalar = sayim_tutarliligi(args.surum) + ai_tutarlilik(ai_istatistik(), ai_satirlari())
    hatalar += ai_tutarlilik(ai_istatistik(NFR03_DUZ_CSV, NFR02_DUZ_CSV), ai_satirlari(DUZ_SURUM, DUZ_TC))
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
