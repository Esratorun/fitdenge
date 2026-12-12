"""NFR-02 / NFR-03 resmi ölçümlerinin ortak çekirdeği – TC-N-02, TC-N-05, Test_Design §7.1.

Giriş noktaları: ``tests/nfr/olc_ai_sure.py`` (NFR-02) ve ``tests/nfr/olc_ai_dogruluk.py``
(NFR-03). Ön deneme (TC-N-04, ``nfr03_on_deneme.py``) ile aynı yol kullanılır: gerçek
``GeminiFoodRecognizer`` → ``recognize_with_timeout`` (10 sn, V-05) → V-03 eşlemesi → BR-11.

§7.1 ölçüm kuralı (ölçümden önce yazıldı, sonuca göre değiştirilmez):
* her fotoğraf servise BİR kez gönderilir; 503/504 tekrar denenmez,
* NFR-03'te servis hatası isabetsiz, NFR-02'de 5 sn hedefini karşılamayan istek sayılır,
* servis hataları raporda ayrıca (dosya, kod, süre) listelenir.

Başlamadan ``nfr_etiket_dogrula.dogrula`` çalışır; set geçersizse servise istek gönderilmez
(çıkış kodu 2). AI anahtarı ``.env``'den okunur (``AI_SERVICE_API_KEY``), hiçbir yere yazılmaz.
"""

from __future__ import annotations

import logging
import sys
import time
from datetime import datetime
from decimal import Decimal
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))

from scripts.nfr03_on_deneme import (  # noqa: E402
    TZ,
    Row,
    ServiceErrors,
    foods_from_seed,
    percentile_nearest_rank,
    run_one,
    two,
    write_csv,
)
from scripts.nfr_etiket_dogrula import VARSAYILAN_SET, csv_oku, dogrula  # noqa: E402

SURE_HEDEF_SN = Decimal("5")  # NFR-02
SURE_HEDEF_ORAN = Decimal("90")  # NFR-02: isteklerin ≥ %90'ı
ISABET_HEDEF = Decimal("70")  # NFR-03


def servis_hatasi(row: Row) -> bool:
    """§7.1: 503 (servis hatası) veya 504 (zaman aşımı)."""
    return row.error.startswith(("503", "504"))


def olc(klasor: Path, yalniz_secili: bool, bekleme: int) -> tuple[list[Row], str, datetime]:
    """Seti doğrular ve fotoğrafları sırayla bir kez gönderir."""
    from fitdenge.config import get_settings
    from fitdenge.services.food_recognizer import build_food_recognizer

    hatalar = dogrula(klasor)
    if hatalar:
        raise SystemExit("Set geçersiz, ölçüm yapılmadı:\n- " + "\n- ".join(hatalar))
    settings = get_settings()
    foods, factory = foods_from_seed()
    recognizer = build_food_recognizer(settings, factory)
    if recognizer is None:
        raise SystemExit("AI_SERVICE_API_KEY tanımlı değil; ölçüm yapılamaz.")
    _sutunlar, satirlar = csv_oku(klasor)
    if yalniz_secili:
        satirlar = [s for s in satirlar if s["nfr02_secili"] == "evet"]
    errors = ServiceErrors()
    logging.getLogger("fitdenge.recognition.gemini").addHandler(errors)
    basla = datetime.now(TZ)
    rows: list[Row] = []
    for sira, satir in enumerate(satirlar):
        if sira:
            time.sleep(bekleme)
        row = run_one(
            recognizer,
            foods,
            klasor / satir["dosya"],
            satir["beklenen_besin"],
            settings.ai_timeout_seconds,
            errors,
        )
        print(
            f"{row.file}: süre={row.seconds} isabet={row.hit} hata={row.error or '-'}", flush=True
        )
        rows.append(row)
    return rows, settings.ai_model, basla


def sure_ozeti(rows: list[Row]) -> dict[str, object]:
    """NFR-02: ≤ 5 sn ve servis hatası olmayan istek oranı; p90 (nearest-rank)."""
    sureler = [r.seconds for r in rows]
    karsilayan = sum(1 for r in rows if r.seconds <= SURE_HEDEF_SN and not servis_hatasi(r))
    oran = two(Decimal(karsilayan) * 100 / len(rows))
    return {
        "istek": len(rows),
        "hedefi_karsilayan": karsilayan,
        "oran_yuzde": oran,
        "p90_sn": percentile_nearest_rank(sureler, 90),
        "min_sn": min(sureler),
        "maks_sn": max(sureler),
        "servis_hatasi": [r for r in rows if servis_hatasi(r)],
        "tuttu": oran >= SURE_HEDEF_ORAN,
    }


def isabet_ozeti(rows: list[Row]) -> dict[str, object]:
    """NFR-03: doğru besin ilk 3 aday arasında; servis hatası isabetsiz (paydada)."""
    isabet = sum(1 for r in rows if r.hit and not servis_hatasi(r))
    oran = two(Decimal(isabet) * 100 / len(rows))
    return {
        "foto": len(rows),
        "isabet": isabet,
        "oran_yuzde": oran,
        "servis_hatasi": [r for r in rows if servis_hatasi(r)],
        "tuttu": oran >= ISABET_HEDEF,
    }


def rapor_yaz(
    cikti: Path,
    baslik: str,
    ozet_satirlari: list[str],
    rows: list[Row],
    model: str,
    basla: datetime,
    bekleme: int,
) -> None:
    cikti.mkdir(parents=True, exist_ok=True)
    write_csv(rows, cikti / "sonuclar.csv")
    hatalar = [r for r in rows if servis_hatasi(r)]
    satir = [
        f"# {baslik}",
        "",
        f"- Tarih-saat (Europe/Istanbul): {basla:%d.%m.%Y %H:%M:%S}",
        f"- Model: `{model}`; zaman aşımı 10 sn (V-05); istekler arası {bekleme} sn",
        "- Kural: Test_Design §7.1 (tek deneme; 503/504 tekrar yok, başarısız sayılır)",
        "",
        "## Özet",
        "",
        *ozet_satirlari,
        "",
        "## Servis hataları (§7.1, ayrıca)",
        "",
    ]
    satir += [f"- {r.file}: {r.error} ({r.seconds} sn)" for r in hatalar] or ["- Yok"]
    satir += ["", "Fotoğraf başına sonuç: `sonuclar.csv`.", ""]
    (cikti / "rapor.md").write_text("\n".join(satir), encoding="utf-8", newline="\n")


__all__ = ["VARSAYILAN_SET", "isabet_ozeti", "olc", "rapor_yaz", "sure_ozeti"]
