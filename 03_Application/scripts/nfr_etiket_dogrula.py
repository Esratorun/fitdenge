"""NFR-02 / NFR-03 fotoğraf seti doğrulaması – TC-N-02, TC-N-05 (STP §11 "NFR-03 doğruluk seti").

Resmi ölçümlerden (``tests/nfr/olc_ai_sure.py``, ``tests/nfr/olc_ai_dogruluk.py``) ÖNCE çalışır;
ölçüm script'leri de başlamadan aynı denetimi yapar ve hata varsa servise hiç istek göndermez.

Set klasörü (varsayılan ``02_Test_Planning/Test_Data/ai_50``):

* ``etiketler.csv`` – sütunlar tam olarak ve bu sırayla:
  ``dosya, beklenen_besin, kaynak_turu, kaynak_url, lisans, nfr02_secili``
* fotoğraflar (JPG/PNG, ≤ 10 MB – FR-04),
* ``kaynaklar.txt`` – fotoğraf başına bir satır: ``<dosya> - <kaynak_turu> - <kaynak_url>``
  (ön deneme setindeki biçim; başlık ve boş satırlar serbest).

Denetimler:
1. Sütun adları ve sırası birebir.
2. Tam 50 satır (TC-N-05); her dosya klasörde var; klasörde CSV'de olmayan fotoğraf yok.
3. Tekrar yok: aynı dosya adı iki kez yok, aynı içerik (SHA-256) iki farklı adla yok.
4. En az 20 farklı ``beklenen_besin`` (TC-N-05).
5. Her ``beklenen_besin`` veritabanındaki bir besin adıyla BİREBİR aynı (büyük/küçük harf,
   boşluk, Türkçe karakter dahil; seed ``FOODS`` – AS-02).
6. ``nfr02_secili`` yalnızca ``evet`` / ``hayır``; tam 30 ``evet`` (TC-N-02).
7. ``kaynak_turu`` ve ``lisans`` boş değil; ``kaynak_url`` http(s) adresi veya ekipçe çekilmiş
   fotoğrafta ``-``.
8. ``kaynaklar.txt`` ile tutarlı: her fotoğrafın satırı var, tür ve adres CSV ile aynı; fazladan
   fotoğraf satırı yok.
9. Dosya imzası JPG/PNG ve boyut ≤ 10.485.760 bayt (FR-04, V-09).

Kullanım (03_Application klasöründe)::

    ..\\.venv\\Scripts\\python.exe scripts\\nfr_etiket_dogrula.py [--set <klasör>]

Çıkış kodu: 0 geçerli, 1 hata listesi yazıldı.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))

VARSAYILAN_SET = APP_DIR.parent / "02_Test_Planning" / "Test_Data" / "ai_50"
SUTUNLAR = ["dosya", "beklenen_besin", "kaynak_turu", "kaynak_url", "lisans", "nfr02_secili"]
FOTO_SAYISI = 50
SECILI_SAYISI = 30
EN_AZ_BESIN = 20
MAKS_BAYT = 10 * 1024 * 1024
UZANTILAR = (".jpg", ".jpeg", ".png")
IMZALAR = (b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")
KAYNAK_SATIRI = re.compile(r"^(?P<dosya>[^\s]+?) - (?P<tur>.+?) - (?P<url>\S+)\s*$")


def seed_besin_adlari() -> set[str]:
    from seed.foods import FOODS

    return {ad for ad, *_ in FOODS}


def csv_oku(klasor: Path) -> tuple[list[str], list[dict[str, str]]]:
    with (klasor / "etiketler.csv").open(encoding="utf-8-sig", newline="") as f:
        okuyucu = csv.DictReader(f)
        return list(okuyucu.fieldnames or []), list(okuyucu)


def _kok(ad: str) -> str:
    return Path(ad).stem if Path(ad).suffix.lower() in UZANTILAR else ad


def kaynaklar_oku(klasor: Path) -> dict[str, tuple[str, str]]:
    yol = klasor / "kaynaklar.txt"
    satirlar: dict[str, tuple[str, str]] = {}
    if yol.exists():
        for satir in yol.read_text(encoding="utf-8").splitlines():
            eslesme = KAYNAK_SATIRI.match(satir.strip())
            if eslesme:
                satirlar[_kok(eslesme["dosya"])] = (eslesme["tur"].strip(), eslesme["url"])
    return satirlar


def _dosya_denetimi(klasor: Path, satirlar: list[dict[str, str]]) -> list[str]:
    hatalar = []
    adlar = [s["dosya"] for s in satirlar]
    hatalar += [f"Tekrar eden dosya adı: {ad}" for ad, n in Counter(adlar).items() if n > 1]
    fazla = sorted(
        p.name
        for p in klasor.iterdir()
        if p.suffix.lower() in UZANTILAR and p.name not in set(adlar)
    )
    hatalar += [f"Klasörde var, etiketler.csv'de yok: {ad}" for ad in fazla]
    ozetler: dict[str, str] = {}
    for ad in dict.fromkeys(adlar):
        yol = klasor / ad
        if not yol.is_file():
            hatalar.append(f"Dosya yok: {ad}")
            continue
        veri = yol.read_bytes()
        if not veri.startswith(IMZALAR):
            hatalar.append(f"JPG/PNG değil: {ad}")
        if len(veri) > MAKS_BAYT:
            hatalar.append(f"10 MB'tan büyük: {ad} ({len(veri)} bayt)")
        ozet = hashlib.sha256(veri).hexdigest()
        if ozet in ozetler:
            hatalar.append(f"Aynı içerik iki kez: {ozetler[ozet]} ve {ad}")
        ozetler.setdefault(ozet, ad)
    return hatalar


def _alan_denetimi(satirlar: list[dict[str, str]], besinler: set[str]) -> list[str]:
    hatalar = []
    for no, s in enumerate(satirlar, start=2):
        if s["beklenen_besin"] not in besinler:
            hatalar.append(
                f"Satır {no}: '{s['beklenen_besin']}' veritabanındaki adlarla birebir eşleşmiyor"
            )
        if s["nfr02_secili"] not in ("evet", "hayır"):
            hatalar.append(f"Satır {no}: nfr02_secili 'evet' veya 'hayır' olmalı")
        if not s["kaynak_turu"].strip() or not s["lisans"].strip():
            hatalar.append(f"Satır {no}: kaynak_turu ve lisans boş olamaz")
        if not (s["kaynak_url"].startswith(("http://", "https://")) or s["kaynak_url"] == "-"):
            hatalar.append(f"Satır {no}: kaynak_url http(s) adresi veya '-' olmalı")
    farkli = len({s["beklenen_besin"] for s in satirlar})
    if farkli < EN_AZ_BESIN:
        hatalar.append(f"Farklı besin sayısı {farkli} (en az {EN_AZ_BESIN})")
    secili = sum(s["nfr02_secili"] == "evet" for s in satirlar)
    if secili != SECILI_SAYISI:
        hatalar.append(f"nfr02_secili = evet sayısı {secili} (tam {SECILI_SAYISI} olmalı)")
    return hatalar


def _kaynak_denetimi(klasor: Path, satirlar: list[dict[str, str]]) -> list[str]:
    if not (klasor / "kaynaklar.txt").exists():
        return ["kaynaklar.txt yok"]
    kaynaklar = kaynaklar_oku(klasor)
    hatalar = []
    koklar = set()
    for s in satirlar:
        kok = _kok(s["dosya"])
        koklar.add(kok)
        if kok not in kaynaklar:
            hatalar.append(f"kaynaklar.txt'de satırı yok: {s['dosya']}")
        elif kaynaklar[kok] != (s["kaynak_turu"].strip(), s["kaynak_url"]):
            hatalar.append(f"kaynaklar.txt ile uyuşmuyor: {s['dosya']} {kaynaklar[kok]}")
    hatalar += [f"kaynaklar.txt'de fazladan satır: {k}" for k in sorted(set(kaynaklar) - koklar)]
    return hatalar


def dogrula(klasor: Path, besinler: set[str] | None = None) -> list[str]:
    """Hata listesi; boşsa set geçerlidir."""
    if not (klasor / "etiketler.csv").exists():
        return [f"etiketler.csv yok: {klasor}"]
    sutunlar, satirlar = csv_oku(klasor)
    if sutunlar != SUTUNLAR:
        return [f"Sütunlar {sutunlar}; beklenen {SUTUNLAR}"]
    hatalar = (
        []
        if len(satirlar) == FOTO_SAYISI
        else [f"Satır sayısı {len(satirlar)} (tam {FOTO_SAYISI} olmalı)"]
    )
    hatalar += _dosya_denetimi(klasor, satirlar)
    hatalar += _alan_denetimi(satirlar, seed_besin_adlari() if besinler is None else besinler)
    hatalar += _kaynak_denetimi(klasor, satirlar)
    return hatalar


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="NFR-02/NFR-03 fotoğraf seti doğrulaması")
    parser.add_argument("--set", type=Path, default=VARSAYILAN_SET)
    args = parser.parse_args(argv)
    hatalar = dogrula(args.set)
    if hatalar:
        print(f"Geçersiz set ({len(hatalar)} hata):\n- " + "\n- ".join(hatalar))
        return 1
    print(f"Geçerli: {args.set} ({FOTO_SAYISI} fotoğraf, {SECILI_SAYISI} NFR-02 seçili)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
