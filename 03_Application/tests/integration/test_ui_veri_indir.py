"""FR-21 (CR-01) "Verilerimi indir" arayüzü – TC-I-71; UI-01, UI-04, NFR-05, NFR-06, V-56..V-60.

İki katman:

* Statik sözleşme: Profil sayfasında bölüm, alanlar ve düğme vardır; betik kimlikleri HTML'de
  bulunur, bölüm varsayılan gizlidir (yalnızca Kullanıcı rolünde açılır), betik HTML işlemez.
* Davranış: gerçek ``profil.html`` ağacı sahte DOM'a kurulur; gerçek ``api.js``,
  ``veri-indir.js``, ``hesap.js`` Node'da çalıştırılır (``tests/js/veri_indir_senaryolari.js``).
  Node yoksa yerelde atlanır; CI'da zorunludur.

360/1280 px görünüm tarayıcıda denenir (PR açıklaması).
"""

import json
import os
import shutil
import subprocess
from functools import cache
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration

APP_DIR = Path(__file__).resolve().parents[2]
SCENARIOS = APP_DIR / "tests" / "js" / "veri_indir_senaryolari.js"
STATIC = APP_DIR / "src" / "fitdenge" / "static"
JS_DIR = STATIC / "js"
PAGE = STATIC / "pages" / "profil.html"
SCRIPT = (JS_DIR / "veri-indir.js").read_text(encoding="utf-8")
IDS = ["veri-indir-bolumu", "veri-indir-formu", "veri-indir-sonuc"]
FILE_NAME = "fitdenge_verilerim_20261208.csv"


# --------------------------------------------------------------------------- statik sözleşme
def test_tc_i_71_profil_sayfasinda_bolum_ve_betik_kimlikleri(client: TestClient) -> None:
    """FR-21, UI-04: bölüm varsayılan gizli; tarih alanlarının adı API parametresiyle aynı."""
    html = client.get("/profil").text
    for element_id in IDS:
        assert f'id="{element_id}"' in html, element_id
        assert f'"{element_id}"' in SCRIPT, element_id
    assert 'id="veri-indir-bolumu" hidden' in html
    assert "<h2>Verilerimi indir</h2>" in html
    assert '<button class="button button--block" type="submit">Verilerimi indir</button>' in html
    assert 'name="startDate" type="date"' in html and 'name="endDate" type="date"' in html
    assert html.index("/static/js/veri-indir.js") < html.index("/static/js/hesap.js")


def test_tc_i_71_nfr06_betik_html_islemez() -> None:
    assert "innerHTML" not in SCRIPT and "insertAdjacentHTML" not in SCRIPT


# --------------------------------------------------------------------------- davranış (Node)
@cache
def _scenarios(node: str) -> dict[str, Any]:
    result = subprocess.run(
        [node, str(SCENARIOS), str(JS_DIR), str(PAGE)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def _run(name: str) -> Any:
    node = shutil.which("node")
    if node is None:
        if os.environ.get("CI"):
            pytest.fail("CI'da Node bulunamadı; FR-21 arayüz senaryoları çalıştırılamadı")
        pytest.skip("Node kurulu değil (yalnızca yerelde atlanır)")
    return _scenarios(node)[name]


def test_tc_i_71_danisan_tum_verisini_indirir() -> None:
    """FR-21: bölüm görünür; tarih yoksa sorgusuz istek; dosya sunucunun verdiği adla iner."""
    out = _run("tumu")
    assert out["bolumGizli"] is False
    assert out["istekler"] == ["/me/data-export"]
    assert out["indirilen"] == [{"href": "blob:fitdenge/1", "download": FILE_NAME}]
    assert out["iptal"] == ["blob:fitdenge/1"]
    assert (out["sonuc"], out["sinif"]) == ("Verileriniz indirildi.", "form-success")


def test_tc_i_71_v56_tarih_araligi_sorguya_eklenir() -> None:
    out = _run("aralik")
    assert out["istekler"] == ["/me/data-export?startDate=2026-12-01&endDate=2026-12-07"]
    assert len(out["indirilen"]) == 1


def test_tc_i_71_ui04_gecersiz_aralik_alanin_yaninda() -> None:
    """V-56, UI-04: 400 mesajı başlangıç alanının yanında; dosya inmez."""
    out = _run("gecersizAralik")
    assert out["alanHatalari"] == {"startDate": "Başlangıç tarihi bitiş tarihinden sonra olamaz"}
    assert out["indirilen"] == [] and out["sonuc"] == ""


def test_tc_i_71_v60_kayit_yoksa_bos_durum_mesaji() -> None:
    """V-60: 404 NO_RECORDS → mesaj düğmenin altında; dosya inmez."""
    out = _run("bos")
    assert (out["sonuc"], out["sinif"]) == (
        "Seçilen aralıkta indirilecek kayıt bulunamadı",
        "form-error",
    )
    assert out["indirilen"] == [] and out["alanHatalari"] == {}


def test_tc_i_71_nfr05_oturum_bitince_girise_yonlenir() -> None:
    out = _run("oturumBitti")
    assert out["yonlendirme"] == "/giris" and out["indirilen"] == []


def test_tc_i_71_uzman_profilinde_bolum_gorunmez() -> None:
    """FR-21: bölüm yalnızca Kullanıcı rolüne açılır; uzman için istek atılmaz."""
    assert _run("uzman") == {"bolumGizli": True, "istekler": []}
