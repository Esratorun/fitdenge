"""Test yürütme kaydını (``yurutme_kaydi.csv``) gerçek araç çıktısından üretir – yönerge 3.3.

``Test_Cases.xlsx`` "Yurutme_Kaydi" sayfası ve RTM "Sonuç / Bug ID / Retest / Kanıt" sütunları
bu dosyadan okunur (``build_test_cases.py``, ``build_rtm.py``). Hiçbir sonuç elle uydurulmaz:

* Otomatik TC: Test_Cases "Planlanan test" sütunundaki her pytest testi JUnit XML'de aranır.
  Hepsi geçtiyse **Pass**, biri başarısız/hatalıysa **Fail**, hiçbiri koşmadıysa **Not Run**
  (parametreli testlerin her örneği sayılır).
* Komutla/script'le veya elle yürütülen TC (NFR ölçümleri, tarayıcı testleri): sonuç
  ``yurutme_manuel.csv``'deki satırdan gelir (o satırın kanıtı araç çıktısı dosyasıdır).
* İkisinde de olmayan TC: **Not Run**.

Aynı TC'nin farklı sürüm/commit'teki yürütmesi ayrı satırdır; aynı (TC, sürüm, commit)
yeniden üretilirse yalnızca o satırlar değişir, eski satırlar korunur.

Kullanım (depo kökünden, tam koşudan sonra)::

    .venv\\Scripts\\python 02_Test_Planning/source/build_yurutme_kaydi.py --surum v1.0-aday \\
        --commit <sha> --tarih 12.12.2026 --junit 05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml

Kısmi yeniden yürütme (``--kismi``, BUG-011 düzeltmesi sonrası ölçüm gibi): yalnızca
``yurutme_manuel.csv``'de o sürüm ve commit için satırı olan TC'ler yazılır; JUnit gerekmez.
Kısmi sürüm Test_Cases Ozet'ine girmez (Ozet son tam koşunun sürümünü sayar, ``ozet_surumu``);
RTM sonucu her TC'nin en son yürütmesinden okunduğu için kısmi satırlar RTM'ye yansır::

    .venv\\Scripts\\python 02_Test_Planning/source/build_yurutme_kaydi.py --kismi \\
        --surum "v1.2-aday (1a32241, BUG-011 düzeltmesi)" --commit 1a32241 --tarih 12.12.2026
"""

from __future__ import annotations

import argparse
import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import tc_source

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KAYIT = HERE / "yurutme_kaydi.csv"
MANUEL = HERE / "yurutme_manuel.csv"
SUTUNLAR = ["TC ID", "Sürüm", "Commit SHA", "Tarih", "Yürüten", "Gerçek sonuç", "Durum", "Kanıt",
            "Bug ID", "Not"]
DURUMLAR = ("Pass", "Fail", "Blocked", "Not Run")


def junit_sonuclari(yol: Path) -> dict[str, list[str]]:
    """``tests/x/test_y.py::test_z`` → her örneğin sonucu (passed / failed / skipped)."""
    sonuc: dict[str, list[str]] = {}
    for case in ET.parse(yol).getroot().iter("testcase"):
        dosya = case.get("classname", "").replace(".", "/") + ".py"
        ad = case.get("name", "").split("[", 1)[0]
        if case.find("failure") is not None or case.find("error") is not None:
            durum = "failed"
        elif case.find("skipped") is not None:
            durum = "skipped"
        else:
            durum = "passed"
        sonuc.setdefault(f"{dosya}::{ad}", []).append(durum)
    return sonuc


def otomatik_satir(case: dict, junit: dict[str, list[str]], kanit: str) -> tuple[str, str, str]:
    """(durum, gerçek sonuç, kanıt) – Planlanan test sütunundaki testlerden."""
    testler = [t for t in case["planned"].split("\n") if "::" in t]
    bulunan = {t: junit[t] for t in testler if t in junit}
    if not bulunan:
        return "Not Run", "Planlanan test(ler) JUnit kaydında yok", ""
    ornekler = [d for sonuclar in bulunan.values() for d in sonuclar]
    gecen, kalan, atlanan = (ornekler.count(d) for d in ("passed", "failed", "skipped"))
    eksik = [t for t in testler if t not in junit]
    metin = f"{len(bulunan)} test fonksiyonu, {len(ornekler)} örnek: {gecen} geçti"
    metin += f", {kalan} kaldı" if kalan else ""
    metin += f", {atlanan} atlandı" if atlanan else ""
    metin += f"; koşmayan: {', '.join(eksik)}" if eksik else ""
    if kalan:
        durum = "Fail"
    elif eksik or not gecen:  # planlanan testlerin bir kısmı koşmadı / hepsi atlandı
        durum = "Blocked"
    else:
        durum = "Pass"
    adlar = ", ".join(t.split("::")[1] for t in bulunan)
    return durum, metin, f"{kanit} ({adlar})"


def manuel_kayit(surum: str) -> list[dict[str, str]]:
    if not MANUEL.exists():
        return []
    with MANUEL.open(encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["Sürüm"] == surum]


def manuel_satirlar(surum: str, commit: str) -> dict[str, dict[str, str]]:
    """Bu koşuya ait manuel sonuçlar: Commit SHA boş ya da koşunun commit'i olan satırlar."""
    return {r["TC ID"]: r for r in manuel_kayit(surum) if r.get("Commit SHA") in ("", None, commit)}


def onceki_manuel(args: argparse.Namespace) -> list[dict[str, str]]:
    """Aynı sürümün daha önceki bir commit'indeki manuel yürütmeler (ör. hata bulunan ilk koşu).

    Düzeltmeden sonraki yeniden test bu koşunun satırıdır; böylece aynı TC'nin iki sonucu ayrı
    satırlarda kalır ve RTM "Retest" sütunu sonraki satırdan okunur.
    """
    satirlar = []
    for m in manuel_kayit(args.surum):
        if m.get("Commit SHA") in ("", None, args.commit):
            continue
        satirlar.append({"TC ID": m["TC ID"], "Sürüm": args.surum, "Commit SHA": m["Commit SHA"],
                         "Tarih": m["Tarih"] or args.tarih, "Yürüten": args.yuruten,
                         "Gerçek sonuç": m["Gerçek sonuç"], "Durum": m["Durum"],
                         "Kanıt": m["Kanıt"], "Bug ID": m["Bug ID"], "Not": m["Not"]})
    return satirlar


def eski_kayit() -> list[dict[str, str]]:
    if not KAYIT.exists():
        return []
    with KAYIT.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def kayit_oku() -> list[dict[str, str]]:
    """``build_test_cases`` / ``build_rtm`` için: tüm yürütme satırları (sürüm sırasıyla)."""
    return eski_kayit()


def son_satir_indisleri(satirlar: list[dict[str, str]]) -> set[int]:
    """Her (TC, sürüm) için kayıttaki en son satırın indisi (BUG-009 sonrası 24.1 bulgusu)."""
    son: dict[tuple[str, str], int] = {}
    for i, r in enumerate(satirlar):
        son[(r["TC ID"], r["Sürüm"])] = i
    return set(son.values())


def son_yurutmeler(surum: str) -> dict[str, dict[str, str]]:
    """TC → sürümdeki en son yürütme satırı. Özet sayımları yalnızca bunları sayar;
    aynı sürümün önceki commit'indeki (ör. hata bulunan) satır yeniden testle geçersizleşir."""
    return {r["TC ID"]: r for r in kayit_oku() if r["Sürüm"] == surum}


def ozet_surumu() -> str | None:
    """Ozet'in saydığı sürüm: kayıttaki tüm TC'leri içeren (tam koşu) en son sürüm."""
    tum = {c["id"] for c in tc_source.test_cases()}
    surumler: dict[str, set[str]] = {}
    for r in kayit_oku():
        surumler.setdefault(r["Sürüm"], set()).add(r["TC ID"])
    tam = [s for s, tcler in surumler.items() if tcler >= tum]
    return tam[-1] if tam else None


def kismi_yurutmeler() -> list[dict[str, str]]:
    """Ozet sürümünden sonra kaydedilen kısmi yeniden yürütme satırları (kayıt sırasıyla)."""
    satirlar = kayit_oku()
    surum = ozet_surumu()
    sonra = False
    cikti = []
    for r in satirlar:
        if r["Sürüm"] == surum:
            sonra = True
        elif sonra:
            cikti.append(r)
    return cikti


def seviye_sayimi(surum: str) -> dict[str, dict[str, int]]:
    """Seviye öneki (U/I/S/N/A) → durum → TC sayısı (her TC bir kez, en son yürütmesiyle)."""
    sayim = {p: dict.fromkeys(DURUMLAR, 0) for p in tc_source.LEVEL_NAMES}
    for tc, r in son_yurutmeler(surum).items():
        sayim[tc.split("-")[1]][r["Durum"]] += 1
    return sayim


def uret(args: argparse.Namespace) -> list[dict[str, str]]:
    manuel = manuel_satirlar(args.surum, args.commit)
    if args.kismi and not manuel:
        raise ValueError(f"--kismi: yurutme_manuel.csv'de {args.surum} / {args.commit} satırı yok")
    junit = {} if args.kismi else junit_sonuclari(REPO / args.junit)
    yeni = []
    for case in tc_source.test_cases():
        tc = case["id"]
        if args.kismi and tc not in manuel:
            continue
        satir = {"TC ID": tc, "Sürüm": args.surum, "Commit SHA": args.commit, "Tarih": args.tarih,
                 "Yürüten": args.yuruten, "Bug ID": "", "Not": case["note"] or ""}
        if tc in manuel:
            m = manuel[tc]
            satir.update({"Gerçek sonuç": m["Gerçek sonuç"], "Durum": m["Durum"],
                          "Kanıt": m["Kanıt"], "Bug ID": m["Bug ID"], "Not": m["Not"]})
            if m.get("Tarih"):
                satir["Tarih"] = m["Tarih"]
        elif case["automation"] == "Otomatik":
            durum, metin, kanit = otomatik_satir(case, junit, args.junit)
            satir.update({"Gerçek sonuç": metin, "Durum": durum, "Kanıt": kanit})
        else:
            satir.update({"Gerçek sonuç": "Yürütülmedi", "Durum": "Not Run", "Kanıt": ""})
        if satir["Durum"] not in DURUMLAR:
            raise ValueError(f"{tc}: geçersiz durum {satir['Durum']}")
        yeni.append(satir)
    onceki = onceki_manuel(args)
    yeniden = {(r["Sürüm"], r["Commit SHA"]) for r in onceki} | {(args.surum, args.commit)}
    korunan = [r for r in eski_kayit() if (r["Sürüm"], r["Commit SHA"]) not in yeniden]
    return korunan + onceki + yeni


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--surum", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--tarih", required=True)
    parser.add_argument("--junit", help="depo köküne göre JUnit XML yolu (tam koşuda zorunlu)")
    parser.add_argument("--kismi", action="store_true",
                        help="yalnızca yurutme_manuel.csv'deki TC'ler (kısmi yeniden yürütme)")
    parser.add_argument("--yuruten", default="Esra Torun (Claude Code)")
    args = parser.parse_args()
    if not args.kismi and not args.junit:
        parser.error("--junit tam koşuda zorunludur (kısmi yeniden yürütme için --kismi)")
    satirlar = uret(args)
    with KAYIT.open("w", encoding="utf-8", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=SUTUNLAR, lineterminator="\n")
        yazici.writeheader()
        yazici.writerows(satirlar)
    bu = [r for r in satirlar if (r["Sürüm"], r["Commit SHA"]) == (args.surum, args.commit)]
    sayim = {d: sum(r["Durum"] == d for r in bu) for d in DURUMLAR}
    print(f"{KAYIT.name}: {len(satirlar)} satır; {args.surum} {args.commit}: {sayim}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
