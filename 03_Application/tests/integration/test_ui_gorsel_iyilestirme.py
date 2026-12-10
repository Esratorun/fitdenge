"""Görsel iyileştirme (v1.0 öncesi) – yeni arayüz davranışları. UI-01, UI-02, UI-03, UI-04, NFR-06;
FR-06, FR-10, FR-11, FR-17, BR-06.

İşlev ve API değişmedi; yalnızca görünüm ve istemci tarafı davranış. Davranışlar gerçek betiklerle
Node'da sahte DOM üzerinde denenir (``tests/js/gorsel_senaryolari.js``); Node yoksa yerelde atlanır,
CI'da zorunludur. 360/1280 px görünümü tarayıcıda elle denenir (PR açıklaması).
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
SCENARIOS = APP_DIR / "tests" / "js" / "gorsel_senaryolari.js"
STATIC = APP_DIR / "src" / "fitdenge" / "static"
JS_DIR = STATIC / "js"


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


def _run(name: str) -> Any:
    node = shutil.which("node")
    if node is None:
        if os.environ.get("CI"):
            pytest.fail("CI'da Node bulunamadı; görsel iyileştirme senaryoları çalıştırılamadı")
        pytest.skip("Node kurulu değil (yalnızca yerelde atlanır)")
    return _scenarios(node)[name]


# --------------------------------------------------------------------------- statik sözleşme
def test_ui02_nasil_kullanilir_sayfasi_herkese_acik_ve_uc_gorev(client: TestClient) -> None:
    response = client.get("/nasil-kullanilir")
    assert response.status_code == 200
    for step in ("1. Besin ekle", "2. Su iç, hedef belirle", "3. Uzmana abone ol"):
        assert step in response.text
    assert 'data-page="nasil-kullanilir"' in response.text


def test_ui02_tanitim_sayfasi_giris_kayit_ve_destek_adresi(client: TestClient) -> None:
    html = client.get("/").text
    assert 'href="/giris"' in html and 'href="/kayit"' in html
    assert "Destek:" in html and "destek@fitdenge.test" in html


def test_ui03_fotograf_dugmesi_her_yerde_fotografla_besin_ekle(client: TestClient) -> None:
    for path in ("/bugun", "/fotograf-tara"):
        text = client.get(path).text
        assert "Fotoğrafla Besin Ekle" in text
        assert "Fotoğrafı Tara" not in text


def test_gorsel_besin_ekle_ogun_secimi_ustte_ve_ogune_ekle_adaylarin_ustunde(
    client: TestClient,
) -> None:
    html = client.get("/besin-ekle").text
    assert html.index('id="mealType"') < html.index('id="q"')
    photo = client.get("/fotograf-tara").text
    assert photo.index("Öğüne ekle") < photo.index('<fieldset class="candidates">')


def test_nfr06_onay_penceresi_ve_yeni_betikler_html_islemez() -> None:
    for name in (
        "api.js",
        "abonelik.js",
        "topluluk.js",
        "uzman.js",
        "hesap.js",
        "oda.js",
        "takip.js",
    ):
        script = (JS_DIR / name).read_text(encoding="utf-8")
        assert "innerHTML" not in script and "insertAdjacentHTML" not in script, name
        assert "window.confirm(" not in script and "alert(" not in script, name


def test_ui01_menu_yan_cubuk_ve_hamburger_kurallari_ortak_css_de() -> None:
    css = (STATIC / "css" / "app.css").read_text(encoding="utf-8")
    assert "body.has-sidebar" in css and ".nav-toggle" in css and "@media (min-width: 900px)" in css
    for page in STATIC.glob("pages/*.html"):
        assert 'id="menu-dugmesi"' in page.read_text(encoding="utf-8"), page.name


# --------------------------------------------------------------------------- davranış (Node)
def test_gorsel_onay_penceresi_esc_odak_ve_metin_olarak_soru() -> None:
    out = _run("onayPenceresi")
    assert out["soru"] == "Silinsin mi? <b>x</b>"  # textContent; HTML işlenmez (NFR-06)
    assert (out["rol"], out["varsayilanOdak"]) == ("dialog", "hayir")
    assert (out["escSonucu"], out["pencereKapandi"], out["odakGeriDondu"]) == (False, True, True)
    assert (out["evetSonucu"], out["arkaPlanSonucu"]) == (True, False)


def test_gorsel_kayit_sifre_tekrar_eslesmezse_gonderilmez() -> None:
    out = _run("kayitSifreTekrar")
    assert out["mesaj"] == "Şifreler eşleşmiyor" and out["alanYaninda"] is True
    assert out["istekMismatch"] == []
    assert out["eslesinceTemiz"] is True
    assert out["istekEslesince"] == ["POST /auth/register"] and out["gidilen"] == "/bugun"


def test_fr11_gorsel_uzman_siralama_ve_dolu_gizle_istemci_tarafinda() -> None:
    out = _run("uzmanSiralama")
    assert out["varsayilan"] == ["Orta Uzman", "Ucuz Uzman", "Pahalı Uzman"]
    assert out["artan"] == ["Ucuz Uzman", "Orta Uzman", "Pahalı Uzman"]
    assert out["azalan"] == ["Pahalı Uzman", "Orta Uzman", "Ucuz Uzman"]
    assert out["doluGizli"] == ["Pahalı Uzman", "Orta Uzman"]  # Ucuz Uzman 20/20 dolu
    assert out["avatar"] == "OU" and out["istekSayisi"] == 1


def test_br06_gorsel_abonelik_filtresi_tumu_aktif_ve_durum_rozeti() -> None:
    out = _run("abonelikFiltre")
    assert (out["tumu"], out["aktif"], out["tumuTekrar"]) == (2, 1, 2)
    assert out["basili"] == ["false", "true"] and out["rozet"] == "badge badge--active"


def test_fr06_gorsel_su_hedefi_kaydedilince_bugune_doner() -> None:
    out = _run("suHedefi")
    assert out["istekler"] == ["GET /water-goal", "PUT /water-goal"]
    assert out["gidilen"] == "/bugun?bildirim=su-hedefi"


def test_bugun_bildirimi_sabit_metin_ve_baska_anahtarlar_yok_sayilir() -> None:
    script = (JS_DIR / "takip.js").read_text(encoding="utf-8")
    assert '"su-hedefi": "Su hedefi kaydedildi."' in script
    assert "hasOwnProperty.call(NOTICES, key)" in script  # keyfi metin gösterilmez
    assert 'id="bildirim"' in (STATIC / "pages" / "bugun.html").read_text(encoding="utf-8")


def test_fr10_gorsel_yonetici_sayilari_bekleyen_ve_oturum_kararlari() -> None:
    out = _run("yoneticiSayilari")
    assert out["ilk"] == ["3", "0", "0"]
    assert out["sonra"] == ["1", "1", "1"]
