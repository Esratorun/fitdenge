"""NFR-01 yük testi koşucusu – TC-N-01, V-35, V-51..V-54 (Adım 8-A).

Adımlar (tek komut):
1. Geçici klasörde yeni SQLite ölçüm veritabanı: migration'lar, normal seed (285 besin, MET,
   admin) ve yük seed'i (``nfr01_yuk_seed``: 1000 gönderi, 50 onaylı uzman, 20 yük kullanıcısı,
   20 ACTIVE oda). Demo veritabanı ve ``.env`` kullanılmaz (``olcum_ortami``).
2. Gerçek uvicorn süreci (tek süreç) bu veritabanıyla başlatılır.
3. Locust iki ayrı koşu yapar (V-52): ``AnaYuk`` (akış, uzman listesi, besin arama; 1–3 sn
   bekleme, V-51) ve ``OdaYoklama`` (10 sn'de bir ``?after=``). Her biri 20 kullanıcı, 5 dk.
4. Ham istek kayıtları (her istek bir satır), Locust CSV'leri ve log'u, sunucu log'u ve özet
   (``ozet.json``, ``rapor.md``) çıktı klasörüne yazılır. p95 ham sürelerden en yakın sıra
   yöntemiyle hesaplanır; Locust'un kendi %95 değeri karşılaştırma için yanında verilir.

Hedef (NFR-01): her uç noktada p95 ≤ 2000 ms ve hata oranı ≤ %1. Sonuç ne çıkarsa çıksın
olduğu gibi yazılır; hedef tutmazsa da çıkış kodu 0'dır (ölçüm başarılı, hedef ayrı raporlanır).

Kullanım (03_Application klasöründe)::

    ..\\.venv\\Scripts\\python.exe scripts\\nfr01_yuk_testi.py
    ..\\.venv\\Scripts\\python.exe scripts\\nfr01_yuk_testi.py --sure 30s   # kısa deneme
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import platform
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))

from scripts.olcum_ortami import (  # noqa: E402
    Sunucu,
    ayarlar,
    rastgele_parola,
    temel_seed,
    veritabani_kur,
)

REPO_DIR = APP_DIR.parent
VARSAYILAN_CIKTI = REPO_DIR / "05_Dynamic_Testing" / "NFR01_Yuk_Testi"
SENARYOLAR = {"ana": "AnaYuk", "oda": "OdaYoklama"}
GRUPLAR = {"ana": ["akis_listeleme", "uzman_listeleme", "besin_arama"], "oda": ["oda_yoklama"]}
P95_HEDEF_MS = 2000.0
HATA_HEDEF = 0.01


def simdi() -> str:
    from fitdenge.core.clock import ISTANBUL

    return datetime.now(ISTANBUL).isoformat(timespec="seconds")


def yuzdelik(degerler: list[float], yuzde: float) -> float:
    """En yakın sıra yöntemi (nearest-rank)."""
    sirali = sorted(degerler)
    return sirali[max(1, math.ceil(yuzde / 100 * len(sirali))) - 1]


def git_bilgisi() -> dict[str, str]:
    def calistir(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=REPO_DIR, capture_output=True, text=True, check=False
        ).stdout.strip()

    return {
        "commit": calistir("rev-parse", "--short", "HEAD"),
        "dal": calistir("branch", "--show-current"),
        "degisiklik_var": "evet"
        if calistir("status", "--porcelain", "--", "03_Application/src")
        else "hayır",
    }


def veri_hazirla(klasor: Path) -> tuple[Path, str, dict[str, int]]:
    from fitdenge.core.clock import SystemClock
    from fitdenge.db import create_db_engine, create_session_factory
    from scripts.nfr01_yuk_seed import yuk_verisi_yukle

    db_yolu = klasor / "yuk.db"
    parola = rastgele_parola()
    settings = ayarlar(klasor, db_yolu, parola)
    veritabani_kur(db_yolu)
    temel_seed(settings)
    engine = create_db_engine(settings.database_url)
    try:
        with create_session_factory(engine)() as session:
            sayilar = yuk_verisi_yukle(session, parola, SystemClock().now())
    finally:
        engine.dispose()
    return db_yolu, parola, sayilar


def locust_kos(
    senaryo: str, sunucu: Sunucu, parola: str, cikti: Path, args: argparse.Namespace
) -> dict[str, object]:
    import os

    ham = cikti / f"{senaryo}_ham.csv"
    env = dict(
        os.environ,
        YUK_PAROLA=parola,
        YUK_HAM_CSV=str(ham),
        PYTHONIOENCODING="utf-8",
        PYTHONUTF8="1",
    )  # locust pyproject.toml okur (cp1254 hatası)
    komut = [
        sys.executable,
        "-m",
        "locust",
        "-f",
        "tests/nfr/locustfile.py",
        "--headless",
        "-u",
        str(args.kullanici),
        "-r",
        str(args.hiz),
        "-t",
        args.sure,
        "--host",
        sunucu.url,
        "--csv",
        str(cikti / senaryo),
        "--only-summary",
        "--stop-timeout",
        "15",
        SENARYOLAR[senaryo],
    ]
    basla = simdi()
    with (cikti / f"{senaryo}_locust.log").open("w", encoding="utf-8") as log:
        sonuc = subprocess.run(
            komut, cwd=APP_DIR, env=env, stdout=log, stderr=subprocess.STDOUT, check=False
        )
    return {
        "baslangic": basla,
        "bitis": simdi(),
        "locust_cikis_kodu": sonuc.returncode,
        "komut": " ".join(komut[1:]).replace(sunucu.url, "<host>").replace(str(cikti), "<cikti>"),
    }


def locust_p95(cikti: Path, senaryo: str) -> dict[str, str]:
    yol = cikti / f"{senaryo}_stats.csv"
    if not yol.exists():
        return {}
    with yol.open(encoding="utf-8") as f:
        return {row["Name"]: row["95%"] for row in csv.DictReader(f)}


def ozetle(cikti: Path, senaryo: str) -> list[dict[str, object]]:
    satirlar: dict[str, list[dict[str, str]]] = {}
    if not (cikti / f"{senaryo}_ham.csv").exists():
        raise RuntimeError(f"Locust ham kayıt üretmedi; bkz. {cikti / (senaryo + '_locust.log')}")
    with (cikti / f"{senaryo}_ham.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            satirlar.setdefault(row["ad"], []).append(row)
    locust = locust_p95(cikti, senaryo)
    sonuc = []
    for ad in GRUPLAR[senaryo]:
        kayit = satirlar.get(ad, [])
        sureler = [float(r["sure_ms"]) for r in kayit]
        hatali = sum(1 for r in kayit if r["kod"] != "200" or r["hata"])
        n = len(kayit)
        p95 = yuzdelik(sureler, 95) if sureler else None
        oran = hatali / n if n else None
        sonuc.append(
            {
                "uc_nokta": ad,
                "istek": n,
                "hatali": hatali,
                "hata_orani_yuzde": None if oran is None else round(oran * 100, 3),
                "ortalama_ms": round(sum(sureler) / n, 1) if n else None,
                "p50_ms": round(yuzdelik(sureler, 50), 1) if n else None,
                "p95_ms": None if p95 is None else round(p95, 1),
                "maks_ms": round(max(sureler), 1) if n else None,
                "locust_p95_ms": locust.get(ad),
                "p95_hedef_tuttu": p95 is not None and p95 <= P95_HEDEF_MS,
                "hata_hedef_tuttu": oran is not None and oran <= HATA_HEDEF,
            }
        )
    return sonuc


def sunucu_log_incele(klasor: Path, cikti: Path) -> dict[str, int]:
    log = klasor / "logs" / "fitdenge.log"
    metin = log.read_text(encoding="utf-8") if log.exists() else ""
    shutil.copyfile(log, cikti / "sunucu_fitdenge.log") if log.exists() else None
    return {
        "satir": len(metin.splitlines()),
        "ERROR": metin.count(" ERROR "),
        "Traceback": metin.count("Traceback"),
    }


def rapor_yaz(cikti: Path, ozet: dict) -> None:
    satir = [
        "# NFR-01 yük testi – ham sonuç özeti (TC-N-01)",
        "",
        f"Üretim: `scripts/nfr01_yuk_testi.py`, {ozet['bitis']}. Sayılar araç çıktısıdır; "
        "elle değiştirilmez.",
        "",
        "| Alan | Değer |",
        "|---|---|",
    ]
    for anahtar in ("commit", "dal", "python", "locust", "sqlite", "isletim_sistemi", "islemci"):
        satir.append(f"| {anahtar} | {ozet['ortam'][anahtar]} |")
    satir += [
        f"| yük verisi | {json.dumps(ozet['veri'], ensure_ascii=False)} |",
        f"| sunucu | uvicorn tek süreç, 127.0.0.1, açılış {ozet['sunucu_acilis_sn']} sn |",
        f"| sunucu log | {json.dumps(ozet['sunucu_log'], ensure_ascii=False)} |",
        "",
    ]
    for senaryo, bilgi in ozet["kosular"].items():
        satir += [
            f"## {SENARYOLAR[senaryo]} ({bilgi['baslangic']} – {bilgi['bitis']})",
            "",
            f"Komut: `{bilgi['komut']}` · Locust çıkış kodu {bilgi['locust_cikis_kodu']}",
            "",
            "| Uç nokta | İstek | Hatalı | Hata % | Ort. ms | p50 ms | p95 ms | Maks ms | "
            "Locust %95 | p95 ≤ 2000 | Hata ≤ %1 |",
            "|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for r in bilgi["sonuc"]:
            satir.append(
                f"| {r['uc_nokta']} | {r['istek']} | {r['hatali']} | {r['hata_orani_yuzde']} "
                f"| {r['ortalama_ms']} | {r['p50_ms']} | {r['p95_ms']} | {r['maks_ms']} | "
                f"{r['locust_p95_ms']} | {'Evet' if r['p95_hedef_tuttu'] else 'Hayır'} | "
                f"{'Evet' if r['hata_hedef_tuttu'] else 'Hayır'} |"
            )
        satir.append("")
    (cikti / "rapor.md").write_text("\n".join(satir), encoding="utf-8")


def ortam_bilgisi() -> dict[str, str]:
    import locust

    return {
        **git_bilgisi(),
        "python": platform.python_version(),
        "locust": locust.__version__,
        "sqlite": sqlite3.sqlite_version,
        "isletim_sistemi": platform.platform(),
        "islemci": platform.processor() or platform.machine(),
    }


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="NFR-01 yük testi (TC-N-01)")
    parser.add_argument("--sure", default="5m")
    parser.add_argument("--kullanici", type=int, default=20)
    parser.add_argument("--hiz", type=int, default=5, help="saniyede başlatılan kullanıcı")
    parser.add_argument("--senaryo", choices=["ana", "oda", "hepsi"], default="hepsi")
    parser.add_argument("--port", type=int, default=8811)
    parser.add_argument("--cikti", type=Path, default=VARSAYILAN_CIKTI)
    parser.add_argument("--sakla", action="store_true", help="geçici veritabanını silme")
    args = parser.parse_args(argv)
    args.cikti.mkdir(parents=True, exist_ok=True)
    klasor = Path(tempfile.mkdtemp(prefix="fitdenge_nfr01_"))
    ozet: dict[str, object] = {"baslangic": simdi(), "ortam": ortam_bilgisi(), "kosular": {}}
    try:
        db_yolu, parola, ozet["veri"] = veri_hazirla(klasor)
        print("Yük verisi:", ozet["veri"])
        sunucu = Sunucu(klasor, db_yolu, parola, args.port)
        ozet["sunucu_acilis_sn"] = round(sunucu.baslat(), 1)
        try:
            senaryolar = ["ana", "oda"] if args.senaryo == "hepsi" else [args.senaryo]
            for senaryo in senaryolar:
                print(f"{SENARYOLAR[senaryo]} koşuyor ({args.sure})…", flush=True)
                bilgi = locust_kos(senaryo, sunucu, parola, args.cikti, args)
                bilgi["sonuc"] = ozetle(args.cikti, senaryo)
                ozet["kosular"][senaryo] = bilgi
        finally:
            sunucu.durdur()
        ozet["sunucu_log"] = sunucu_log_incele(klasor, args.cikti)
        ozet["bitis"] = simdi()
        ozet["parametreler"] = {"kullanici": args.kullanici, "hiz": args.hiz, "sure": args.sure}
        (args.cikti / "ozet.json").write_text(
            json.dumps(ozet, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        rapor_yaz(args.cikti, ozet)
        print((args.cikti / "rapor.md").read_text(encoding="utf-8"))
    finally:
        if not args.sakla:
            shutil.rmtree(klasor, ignore_errors=True)
        else:
            print("Geçici klasör:", klasor)
    return 0


if __name__ == "__main__":
    sys.exit(main())
