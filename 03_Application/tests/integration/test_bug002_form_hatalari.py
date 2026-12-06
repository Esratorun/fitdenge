"""BUG-002 (Issue #8) regresyon testleri – UI-04, FR-07, FR-03, AC-05.3, AC-02.3.

PR #7 incelemesinde bulundu: egzersiz formunda gecikmeli (debounce) kalori tahmini isteği
formdaki tüm alan hatalarını siliyordu; gönderimden gelen kalori/tarih hatası birkaç yüz ms
sonra kayboluyordu. Aynı kalıp Besin Ekle önizlemesinde de vardı (tarih hatası miktar
değişince siliniyordu). Gerçek ``api.js``, ``takip.js`` ve ``kalori.js`` Node'da en küçük sahte
DOM ile (``tests/js/sahte_dom.js``) çalıştırılır; senaryolar ``tests/js/bug002_senaryolari.js``.
Düzeltme öncesi kodda iki test de kırmızıdır. Node yoksa yerelde atlanır; CI'da (``CI`` ortam
değişkeni) Node zorunludur.
"""

import json
import os
import shutil
import subprocess
from functools import cache
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.integration

APP_DIR = Path(__file__).resolve().parents[2]
SCENARIOS = APP_DIR / "tests" / "js" / "bug002_senaryolari.js"
JS_DIR = APP_DIR / "src" / "fitdenge" / "static" / "js"
KCAL_ERROR = "Kalori 0-3000 kcal arasında olmalı"
DURATION_ERROR = "Süre 1-600 dakika arasında olmalı"
DATE_ERROR = "En fazla 7 gün öncesine kadar kayıt girilebilir"
QUANTITY_ERROR = "Miktar 1-2000 g arasında olmalı"


@cache
def _scenarios(node: str) -> dict[str, Any]:
    result = subprocess.run(
        [node, str(SCENARIOS), str(JS_DIR)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def _run(name: str) -> dict[str, Any]:
    node = shutil.which("node")
    if node is None:
        if os.environ.get("CI"):
            pytest.fail("CI'da Node bulunamadı; BUG-002 regresyon testi çalıştırılamadı")
        pytest.skip("Node kurulu değil (yalnızca yerelde atlanır)")
    return _scenarios(node)[name]


def test_ui04_bug002_egzersiz_tahmini_gonderim_hatalarini_silmez() -> None:
    steps = _run("egzersiz")
    assert steps["gonderimSonrasi"] == {"burnedKcal": KCAL_ERROR}
    # Tür değişince tahmin yenilenir, kalori hatası yerinde kalır (BUG-002).
    assert steps["turDegisinceTahminSonrasi"] == {"burnedKcal": KCAL_ERROR}
    assert str(steps["oneri"]).startswith("Önerilen: 274 kcal")
    # AC-05.3: süre hatası süre alanının yanında; kalori hatası da korunur.
    assert steps["sureHatasiSonrasi"] == {"durationMin": DURATION_ERROR, "burnedKcal": KCAL_ERROR}
    assert steps["sureAlaniIsaretli"] == "true"
    assert steps["kaloriAlaniIsaretli"] == "true"
    # Süre düzelince yalnızca tahminin kendi (süre) mesajı silinir.
    assert steps["sureDuzelinceSonrasi"] == {"burnedKcal": KCAL_ERROR}
    assert steps["sureAlaniIsaretliSonra"] is None


def test_ui04_bug002_besin_onizlemesi_gonderim_hatalarini_silmez() -> None:
    steps = _run("besinEkle")
    assert steps["gonderimSonrasi"] == {"entryDate": DATE_ERROR}
    # Miktar değişince önizleme yenilenir, tarih hatası yerinde kalır (BUG-002).
    assert steps["miktarDegisinceOnizlemeSonrasi"] == {"entryDate": DATE_ERROR}
    # AC-02.3: miktar hatası miktar alanının yanında; tarih hatası korunur.
    assert steps["miktarHatasiSonrasi"] == {"quantityG": QUANTITY_ERROR, "entryDate": DATE_ERROR}
    # Alan dışı önizleme hatası genel mesajdır; alan hataları korunur, düzelince yalnızca o silinir.
    assert "Besin bulunamadı" in steps["genelOnizlemeHatasi"]
    assert steps["genelHataSonrasiAlanlar"] == {"entryDate": DATE_ERROR}
    assert "Besin bulunamadı" not in steps["onizlemeDuzelinceGenel"]
    assert steps["onizlemeDuzelinceAlanlar"] == {"entryDate": DATE_ERROR}
