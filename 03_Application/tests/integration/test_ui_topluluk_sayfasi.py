"""M7 topluluk ekranı – UI-01, UI-02, UI-04, NFR-05, NFR-06; FR-17, FR-18, FR-19, BR-10,
AC-11.1..AC-11.4, UC-06 3a/3c, V-43, V-44, V-45, V-46, V-48.

İki katman:

* Statik sözleşme: ``/topluluk`` sunulur, betiğin kullandığı kimlikler HTML'de vardır, betik HTML
  işlemez (NFR-06).
* Davranış: gerçek ``topluluk.html``'in ağacı sahte DOM'a kurulur ve gerçek ``api.js``,
  ``hesap.js``, ``topluluk.js`` Node'da çalıştırılır (``tests/js/topluluk_senaryolari.js``).
  Node yoksa yerelde atlanır; CI'da zorunludur.

360/1280 px görünüm tarayıcıda elle denenir (PR açıklaması).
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
SCENARIOS = APP_DIR / "tests" / "js" / "topluluk_senaryolari.js"
STATIC = APP_DIR / "src" / "fitdenge" / "static"
JS_DIR = STATIC / "js"
PAGE = STATIC / "pages" / "topluluk.html"
SCRIPT = (JS_DIR / "topluluk.js").read_text(encoding="utf-8")

IDS = ["paylas-formu", "filtre-tumu", "filtre-takip", "akis-hata", "bos-akis", "akis", "daha-fazla"]


# --------------------------------------------------------------------------- statik sözleşme
def test_ui02_topluluk_sayfasi_sunulur_ve_betik_kimlikleri_var(client: TestClient) -> None:
    response = client.get("/topluluk")
    assert response.status_code == 200
    html = response.text
    for element_id in IDS:
        assert f'id="{element_id}"' in html, element_id
        assert f'"{element_id}"' in SCRIPT, element_id
    assert "/static/js/topluluk.js" in html and 'data-page="korumali"' in html
    # FR-17: alan adları API ile aynı (UI-04 hataları alanın yanında).
    for name in ('name="body"', 'name="image"', 'name="progressCard"'):
        assert name in html
    assert 'accept="image/jpeg,image/png"' in html
    # AC-11.2: 501 karakter tarayıcıda kesilmez; sunucu mesajı alanın yanında görünür.
    assert "maxlength" not in html


def test_nfr06_topluluk_betigi_html_islemez() -> None:
    assert "innerHTML" not in SCRIPT and "insertAdjacentHTML" not in SCRIPT


def test_ui01_topluluk_css_uzun_metni_ve_gorseli_sigdirir() -> None:
    """UI-01: gönderi metni kırılır, görsel kart genişliğini aşmaz (360 px)."""
    css = (STATIC / "css" / "app.css").read_text(encoding="utf-8")
    post = css[css.index(".post {") :]
    assert "overflow-wrap: anywhere;" in post[: post.index("}")]
    image = css[css.index(".post__image {") :]
    assert "max-width: 100%;" in image[: image.index("}")]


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
            pytest.fail("CI'da Node bulunamadı; M7 arayüz senaryoları çalıştırılamadı")
        pytest.skip("Node kurulu değil (yalnızca yerelde atlanır)")
    return _scenarios(node)[name]


def test_ac11_1_v43_akis_kart_gorsel_ve_daha_fazla_goster() -> None:
    """AC-11.1, V-43: en yeni üstte; kart ve görsel; "Daha fazla göster" imleçle devam eder."""
    out = _run("akis")
    assert out["ilkIstekler"] == ["GET /posts?filter=all"]
    assert out["kimlikler"] == [30, 29, 28]
    assert out["gorsel"] == ["/posts/30/image", "Gönderi görseli"]
    assert out["kart"] == ("Tarih08.12.2026Alınan260.0 kcalYakılan (egzersiz)280 kcalSu250 ml")
    assert out["ust"] == "Burak Deneme (Kullanıcı) · 08.12.2026 10:00"
    assert out["begeni"] == "Beğen (2)"
    assert out["dahaFazlaGizli"] is False
    assert out["ikinciIstek"] == "GET /posts?filter=all&before=28"
    assert out["tumKimlikler"] == [30, 29, 28, 5]
    assert out["sonrakiGizli"] is True


def test_tc_i_54_nfr06_gonderi_ve_yorum_metin_olarak_gosterilir() -> None:
    """NFR-06, TC-I-54: script / olay işleyicili metin aynen metindir; SCRIPT öğesi oluşmaz."""
    out = _run("akis")
    assert out["metin"] == "<script>alert(1)</script>"
    assert out["yorum"] == '<img src=x onerror="alert(1)">'
    assert "SCRIPT" not in out["etiketler"]
    assert out["etiketler"].count("IMG") == 1  # yalnızca gönderi görseli


def test_ac11_3_v45_ilk_tiklama_begenir_ikincisi_geri_alir() -> None:
    out = _run("begeni")
    assert out["once"] == "Beğen (0)"
    assert out["birinci"] == ["Beğenildi (1)", "true"]
    assert out["ikinci"] == ["Beğen (0)", "false"]
    assert out["istekler"] == ["POST /posts/30/like", "DELETE /posts/30/like"]


def test_ac11_4_v44_takip_ve_takip_ettiklerim_filtresi() -> None:
    out = _run("takip")
    assert out["takipDugmeleri"] == ["Takipten çık", "Takipten çık"]  # aynı yazarın iki gönderisi
    assert out["filtreIstegi"] == "GET /posts?filter=following"
    assert out["basili"] == ["false", "true"]
    assert out["kimlikler"] == [30]
    assert out["dahaFazlaGizli"] is True


def test_ac11_2_ui04_paylasim_hatalari_alanin_yaninda_ve_basarili_paylasim() -> None:
    """AC-11.2: "En fazla 500 karakter" metin alanının yanında; başarıda form temizlenir ve
    yeni gönderi akışın en üstünde (UC-06 3)."""
    out = _run("paylas")
    assert out["bosAkis"] is True
    assert out["hatalar"] == {
        "body": "En fazla 500 karakter",
        "image": "Görsel JPG veya PNG olmalı",
    }
    assert out["govde"] == [
        ["body", "Yeni", None],
        ["progressCard", "true", None],
        ["image", "<dosya>", "ogun.jpg"],
    ]
    assert out["hatalarSonra"] == {}
    assert out["formTemiz"] == ["", False]
    assert out["kimlikler"] == [31]
    assert out["bosAkisSonra"] is False


def test_bug007_uc06_3_takip_filtresinde_paylasim_tumu_filtresine_gecer() -> None:
    """BUG-007 (#19), UC-06 3, AC-11.4: "Takip Ettiklerim"deyken paylaşılan gönderi kişinin kendi
    gönderisi olduğu için o filtrede yer almaz; başarılı paylaşımdan sonra akış "Tümü"ye geçer ve
    yeni gönderi en üstte görünür."""
    out = _run("paylasTakipteyken")
    assert out["istekler"] == ["POST /posts", "GET /posts?filter=all"]
    assert out["ilk"] == 31
    assert out["basili"] == ["true", "false"]
    assert out["dahaFazlaGizli"] is False


def test_bug007_ui_secili_filtre_dugmesi_gorsel_olarak_ayrilir() -> None:
    """BUG-007 (#19), AC-11.4: seçili akış filtresi (aria-pressed="true") ayrı bir görünümle
    çizilir: dolu arka plan, beyaz yazı (seçili olmayan düğme beyaz zemin, yeşil yazı)."""
    css = (STATIC / "css" / "app.css").read_text(encoding="utf-8")
    selector = '.room-tabs [aria-pressed="true"] {'
    assert selector in css
    rule = css[css.index(selector) :]
    rule = rule[: rule.index("}")]
    assert "background: var(--color-primary);" in rule
    assert "color: #ffffff;" in rule
    html = PAGE.read_text(encoding="utf-8")
    assert 'class="room-tabs" role="group" aria-label="Akış filtresi"' in html


def test_uc06_3a_v48_silme_onay_sorusuyla() -> None:
    out = _run("sil")
    assert out["hayir"] == [1, [29]]  # Vazgeç: DELETE gönderilmez
    assert out["evet"] == ["DELETE /posts/29", [], True]


def test_uc06_3c_silme_reddi_mesaji_gosterilir() -> None:
    out = _run("silYasak")
    assert out == {
        "hata": "Yalnızca kendi gönderinizi silebilirsiniz",
        "gizli": False,
        "kimlikler": [29],
    }


def test_fr19_br10_yorum_hatasi_alanin_yaninda_ve_yorum_eklenir() -> None:
    out = _run("yorum")
    assert out["hata"] == {"body": "Yorum 1-300 karakter olmalı"}
    assert out["istek"] == {"request": "POST /posts/30/comments", "body": {"body": "Harika"}}
    assert out["yorumlar"] == ["Ayşe Deneme · 08.12.2026 11:00Harika"]
    assert (out["alan"], out["hataSonra"]) == ("", {})


def test_v46_menu_ve_yonlendirme() -> None:
    """V-46: danışan ve onaylı uzman menüde Topluluk görür; bekleyen uzman ve admin sayfayı
    açınca kendi hedef sayfasına gider."""
    assert "Topluluk" in _run("akis")["menu"]
    assert _run("onayliUzman") == {
        "yonlendirme": None,
        "menu": ["Danışanlarım", "Topluluk", "Profil", "Nasıl kullanılır"],
    }
    assert _run("bekleyenUzman")["yonlendirme"] == "/basvuru-durumu"
    assert _run("admin")["yonlendirme"] == "/bekleyen-basvurular"


def test_nfr05_oturumsuz_topluluk_uyari_yerine_giris_ekranina_gider() -> None:
    """Oturumsuz kullanıcı korumalı sayfada boş akış + "giriş yapmalısınız" uyarısı görmez; ortak
    401 denetimi (api.js) /giris'e yönlendirir (görsel iyileştirme, NFR-05)."""
    out = _run("oturumsuz")
    assert out["yonlendirme"] == "/giris"
    assert out["uyariGizli"] is True and out["uyari"] == ""
