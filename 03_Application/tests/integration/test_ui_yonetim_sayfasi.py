"""FR-20 admin kullanıcı yönetimi ekranı – UI-01, UI-02, UI-04, NFR-05, NFR-06; V-49, V-50.

İki katman:

* Statik sözleşme: ``/yonetim`` sunulur, betiğin kullandığı kimlikler HTML'de vardır, V-50 notu
  birebir görünür, betik HTML işlemez (NFR-06).
* Davranış: gerçek ``yonetim.html``'in ağacı sahte DOM'a kurulur ve gerçek ``api.js``,
  ``hesap.js``, ``yonetim.js`` Node'da çalıştırılır (``tests/js/yonetim_senaryolari.js``).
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
SCENARIOS = APP_DIR / "tests" / "js" / "yonetim_senaryolari.js"
STATIC = APP_DIR / "src" / "fitdenge" / "static"
JS_DIR = STATIC / "js"
PAGE = STATIC / "pages" / "yonetim.html"
SCRIPT = (JS_DIR / "yonetim.js").read_text(encoding="utf-8")

IDS = [
    "yeni-hesap",
    "filtre-formu",
    "liste-hata",
    "islem-sonuc",
    "bos-liste",
    "kullanici-listesi",
    "daha-fazla",
    "hesap-bolumu",
    "hesap-baslik",
    "hesap-formu",
    "uzman-alanlari",
    "sifre-bolumu",
    "sifre-formu",
]
V50_NOTE = "Şifreler güvenlik nedeniyle görüntülenemez, yalnızca yenisi atanabilir."


# --------------------------------------------------------------------------- statik sözleşme
def test_fr20_ui02_yonetim_sayfasi_sunulur_ve_betik_kimlikleri_var(client: TestClient) -> None:
    response = client.get("/yonetim")
    assert response.status_code == 200
    html = response.text
    for element_id in IDS:
        assert f'id="{element_id}"' in html, element_id
        assert f'"{element_id}"' in SCRIPT, element_id
    assert "/static/js/yonetim.js" in html and 'data-page="korumali"' in html
    # UI-04: alan adları API ile aynı; hatalar alanın yanında gösterilir.
    for name in (
        "fullName",
        "email",
        "password",
        "birthDate",
        "heightCm",
        "weightKg",
        "kvkkConsent",
        "specialtyDescription",
        "bio",
        "monthlyFee",
    ):
        assert f'name="{name}"' in html, name


def test_v50_sifre_notu_birebir_gorunur(client: TestClient) -> None:
    assert V50_NOTE in client.get("/yonetim").text


def test_fr20_nfr06_yonetim_betigi_html_islemez() -> None:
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
            pytest.fail("CI'da Node bulunamadı; FR-20 arayüz senaryoları çalıştırılamadı")
        pytest.skip("Node kurulu değil (yalnızca yerelde atlanır)")
    return _scenarios(node)[name]


def test_fr20_liste_rol_durum_tarih_ve_daha_fazla() -> None:
    out = _run("liste")
    assert out["ilk"] == [
        {
            "ad": "Ali <b>Veli</b>",
            "rol": "Danışan",
            "durum": "Aktif",
            "tarih": "04.12.2026",
            "islemGizli": False,
        },
        {
            "ad": "Can Koç",
            "rol": "Spor Koçu",
            "durum": "Aktif · onaylı uzman",
            "tarih": "03.12.2026",
            "islemGizli": False,
        },
        # V-50: pasif hesapta işlem düğmeleri yok.
        {
            "ad": "Pasif Kişi",
            "rol": "Danışan",
            "durum": "Pasif",
            "tarih": "02.12.2026",
            "islemGizli": True,
        },
    ]
    assert out["dahaFazlaGizli"] is False
    assert out["ikinci"][-1] == "İlk Kişi" and out["ikinciDahaFazlaGizli"] is True
    assert out["not"] == V50_NOTE


def test_fr20_arama_ve_filtre_sorgusu_ve_bos_liste_mesaji() -> None:
    out = _run("liste")
    assert out["filtreIstegi"] == "GET /admin/users?q=ali%20veli&role=COACH&status=PASSIVE"
    assert out["bos"] == {"liste": 0, "mesajGizli": False}


def test_fr20_ui02_menude_kullanici_yonetimi_yalniz_admin() -> None:
    menu = ["Bekleyen Başvurular", "Kullanıcı yönetimi", "Nasıl kullanılır"]
    assert _run("liste")["menu"] == menu
    # Admin dışı roller /yonetim'i açarsa kendi ana sayfasına yönlendirilir (NFR-05, UI-02).
    assert _run("yonlendirme") == {
        "USER": "/bugun",
        "DIETITIAN": "/danisanlarim",
        "COACH": "/basvuru-durumu",
    }


def test_fr20_v49_ekle_uzman_alanlari_alan_hatasi_ve_basari() -> None:
    out = _run("ekle")
    assert out["baslik"] == "Yeni hesap" and out["bolumGizli"] is False
    assert out["uzmanGizliBaslangic"] is True and out["uzmanGizliKocta"] is False
    assert out["ilkIstek"]["role"] == "COACH" and out["ilkIstek"]["kvkkConsent"] is True
    assert out["alanHatalari"] == {"bio": "Özgeçmiş 50-1000 karakter olmalı"}
    assert out["bolumAcik"] is True
    assert out["sonra"] == {"bolumGizli": True, "sonuc": "Hesap eklendi.", "listeYenilendi": 2}


def test_fr20_duzenle_rol_sifre_kvkk_gonderilmez_ve_eposta_cakismasi() -> None:
    out = _run("duzenle")
    assert out["baslik"] == "Hesabı düzenle – Can Koç"
    assert out["ucret"] == "600.00" and out["uzmanGizli"] is False
    assert out["yalnizEkleGizli"] == [True, True, True]
    assert not {"role", "password", "kvkkConsent"} & set(out["istek"])
    assert out["istek"]["email"] == "var@ornek.com"
    assert out["alanHatalari"] == {"email": "Bu e-posta zaten kayıtlı"}


def test_v50_sifre_atama_sifreyi_gostermez_ve_alani_temizler() -> None:
    out = _run("sifreVeSil")
    assert out["sifreIstegi"] == 'PUT /admin/users/4/password {"password":"Yeni2026sifre"}'
    assert out["sifreSonrasi"] == {
        "alan": "",
        "bolumGizli": True,
        "sonuc": "Yeni şifre atandı.",
        "sayfadaSifre": False,
    }


def test_fr20_v50_silme_onay_penceresi_ve_aktif_abonelik_reddi() -> None:
    out = _run("sifreVeSil")
    assert out["vazgecSorusu"] == (
        '"Can Koç" hesabı silinecek (pasife alınacak). Hesap giriş yapamaz; geçmiş kayıtlar '
        "korunur. Devam edilsin mi?"
    )
    assert out["vazgecSonrasiSilme"] is None
    assert out["cakisma"] == {
        "istek": "DELETE /admin/users/3",
        "hata": "Aktif aboneliği olan hesap silinemez",
        "hataGizli": False,
    }
    assert out["silindi"] == {"sonuc": "Hesap silindi (pasife alındı).", "hataGizli": True}
