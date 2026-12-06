"""M5 ekranları – UI-01, UI-02, UI-04, NFR-05, NFR-06; FR-11, FR-12, BR-04, BR-05, BR-06,
AC-08.2, AC-08.3, UC-04 4a, UC-04 adım 7, V-31, V-32, V-33.

İki katman:

* Statik sözleşme: sayfalar sunulur, betiğin kullandığı öğe kimlikleri HTML'de vardır, betik
  HTML işlemez (NFR-06).
* Davranış: gerçek ``api.js``, ``hesap.js`` ve ``abonelik.js`` Node'da sahte DOM ile çalıştırılır
  (``tests/js/abonelik_senaryolari.js``): uzman listesi ve filtre, ödeme ekranı ve Vazgeç, dolu
  kontenjan, 409 mesajı, iptal onayı, oda özeti ve rol yönlendirmesi. Node yoksa yerelde atlanır;
  CI'da zorunludur.

360/1280 px görünüm tarayıcıda elle denenir (TC-S-19, PR açıklaması).
"""

import json
import os
import re
import shutil
import subprocess
from functools import cache
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration

APP_DIR = Path(__file__).resolve().parents[2]
SCENARIOS = APP_DIR / "tests" / "js" / "abonelik_senaryolari.js"
JS_DIR = APP_DIR / "src" / "fitdenge" / "static" / "js"
SCRIPT = (JS_DIR / "abonelik.js").read_text(encoding="utf-8")

PAGE_IDS = {
    "/uzmanlar": ["type", "liste-hata", "bos-liste", "uzman-listesi", "uzman-sablonu"],
    "/uzmanlar/7": [
        "uzman-adi",
        "onay-rozeti",
        "profil-hata",
        "profil-bilgileri",
        "kontenjan-dolu",
        "abone-ol",
        "odeme-paneli",
        "odeme-uzman",
        "odeme-tutari",
        "odeme-formu",
        "vazgec",
    ],
    "/aboneliklerim": [
        "iptal-sonuc",
        "abonelik-hata",
        "bos-abonelik",
        "abonelik-listesi",
        "abonelik-sablonu",
    ],
    "/oda/3": ["oda-hata", "oda-uyari", "oda-bilgileri", "oda-not"],
}


# --------------------------------------------------------------------------- statik sözleşme
@pytest.mark.parametrize("path", list(PAGE_IDS))
def test_ui02_m5_sayfalari_sunulur_ve_betik_kimlikleri_var(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    html = response.text
    for element_id in PAGE_IDS[path]:
        assert f'id="{element_id}"' in html, element_id
        assert f'"{element_id}"' in SCRIPT, element_id
    assert "/static/js/abonelik.js" in html and 'data-page="korumali"' in html


def test_fr11_v15_filtre_uzman_turudur(client: TestClient) -> None:
    html = client.get("/uzmanlar").text
    assert re.findall(r'<option value="([A-Z]*)">', html) == ["", "DIETITIAN", "COACH"]
    assert "Onaylı Uzman" in html  # FR-10 rozeti kartta


def test_ac082_kontenjan_dolu_metni_ve_odeme_simulasyonu(client: TestClient) -> None:
    html = client.get("/uzmanlar/7").text
    assert '<p class="form-error" id="kontenjan-dolu" hidden>Kontenjan dolu</p>' in html
    assert 'id="abone-ol" hidden>Abone Ol</button>' in html
    assert 'id="vazgec">Vazgeç</button>' in html  # UC-04 4a
    assert "kart bilgisi istenmez" in html  # simüle ödeme; ödeme verisi toplanmaz


def test_nfr06_abonelik_betigi_html_islemez() -> None:
    assert "innerHTML" not in SCRIPT and "insertAdjacentHTML" not in SCRIPT


# --------------------------------------------------------------------------- davranış (Node)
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
            pytest.fail("CI'da Node bulunamadı; M5 arayüz senaryoları çalıştırılamadı")
        pytest.skip("Node kurulu değil (yalnızca yerelde atlanır)")
    return _scenarios(node)[name]


def test_fr11_v33_liste_kartlari_ve_filtre() -> None:
    out = _run("liste")
    first, second = out["kartlar"]
    assert (first["role"], first["monthlyFee"]) == ("Diyetisyen", "750.00 TL")
    assert first["capacity"] == "12/20 aktif danışan"
    assert (second["role"], second["capacity"]) == ("Spor Koçu", "Kontenjan dolu")
    assert [first["href"], second["href"]] == ["/uzmanlar/1", "/uzmanlar/2"]
    assert out["istekler"] == ["GET /experts", "GET /experts?type=COACH"]
    assert (out["bosListeGizliIlk"], out["filtreSonrasiKart"], out["bosListeGizliFiltre"]) == (
        True,
        0,
        False,
    )


def test_uc04_4a_vazgec_istek_gondermez() -> None:
    out = _run("profil")["vazgec"]
    assert out["panelGizli"] == {"abone0": False, "vazgec1": True}
    assert out["istekler"] == ["GET /experts/7"]
    assert (out["gidilen"], out["tutar"], out["rozetGizli"]) == (None, "750.00 TL", False)


def test_uc04_adim7_odeme_onayi_odaya_yonlendirir() -> None:
    out = _run("profil")["onay"]
    assert out["istekler"] == ["GET /experts/7", 'POST /subscriptions {"expertId":7}']
    assert out["gidilen"] == "/oda/3"


def test_ac082_kontenjan_doluysa_abone_ol_pasif() -> None:
    out = _run("profil")["dolu"]
    assert (out["aboneOlPasif"], out["kontenjanDoluGizli"]) == (True, False)
    assert out["kontenjan"] == "Kontenjan dolu"
    assert out["panelGizli"] == {"abone0": True}
    assert out["istekler"] == ["GET /experts/7"]


def test_ac083_409_mesaji_odeme_ekraninda_gosterilir() -> None:
    out = _run("profil")["cakisma"]
    assert out["hatalar"] == ["Aynı anda tek diyetisyen aboneliğiniz olabilir"]
    assert out["gidilen"] is None


QUESTION = (
    "Aboneliği iptal etmek istediğinize emin misiniz? "
    "İlk 72 saat içinde %100, sonrasında %0 iade yapılır."
)


def test_br06_iptal_onayi_verilmezse_istek_gitmez() -> None:
    out = _run("iptalVazgec")
    assert out["once"] == {
        "durum": "Aktif",
        "baslangic": "08.12.2026 10:00",
        "bitis": "07.01.2027 10:00",
        "iade": "–",
        "oda": "/oda/3",
        "iptalGizli": False,
    }
    assert (out["sorular"], out["istekler"]) == ([QUESTION], [])
    assert out["sonraDurum"] == "Aktif"


def test_br06_iptal_onaylaninca_iade_ve_guncel_durum() -> None:
    out = _run("iptalOnay")
    assert out["istekler"] == ["POST /subscriptions/5/cancel"]
    assert out["sonuc"] == "Abonelik iptal edildi. İade tutarı: 750.00 TL"
    assert (out["sonraDurum"], out["sonraIptalGizli"]) == ("İptal edildi", True)


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        (
            "odaAktif",
            (False, True, "", "Mesajlaşma ve program bir sonraki sürümde eklenecek.", None),
        ),
        ("odaIptal", (False, False, "Abonelik iptal edildi; oda salt okunur.", "", None)),
        ("odaYasak", (True, True, "", "", "Bu işlem için yetkiniz yok.")),
    ],
)
def test_v31_oda_ozeti_ve_salt_okunur_uyari(case: str, expected: tuple[Any, ...]) -> None:
    out = _run(case)
    assert (out["bilgilerGizli"], out["uyariGizli"], out["uyari"], out["not"], out["hata"]) == (
        expected
    )


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("kullaniciUzmanlar", None),
        ("kullaniciProfil", None),
        ("kullaniciAboneliklerim", None),
        ("kullaniciOda", None),
        ("uzmanUzmanlar", "/danisanlarim"),
        ("uzmanProfil", "/danisanlarim"),
        ("uzmanAboneliklerim", "/danisanlarim"),
        ("uzmanOda", None),
        ("adminUzmanlar", "/bekleyen-basvurular"),
        ("adminOda", "/bekleyen-basvurular"),
    ],
)
def test_v31_v32_rol_sayfasi_yonlendirmesi(case: str, expected: str | None) -> None:
    assert _run("yonlendirme")[case] == expected


@pytest.mark.parametrize(
    ("path", "attr"), [("/uzmanlar", "data-kart"), ("/uzmanlar/7", "data-profil")]
)
def test_v15_liste_ve_profilde_uzman_turu_etiketi(client: TestClient, path: str, attr: str) -> None:
    """PR #12 onay notu 5, V-15, FR-09, V-27: tür "Uzman türü"; "Uzmanlık alanı" FR-09'daki serbest
    metnin (kayıt ve yeniden başvuru formundaki ``specialtyDescription``) etiketidir."""
    html = client.get(path).text
    assert f'<dt>Uzman türü</dt><dd {attr}="role">' in html
    assert f'<dt>Uzmanlık alanı</dt><dd {attr}="specialtyDescription">' in html
    for form in ("/kayit", "/yeniden-basvuru"):
        assert '<label for="specialtyDescription">Uzmanlık alanı</label>' in client.get(form).text


def test_v31_hidden_niteligi_display_kurallarini_ezer(client: TestClient) -> None:
    """PR #12 onay notu 6: 403/404'te ``#oda-bilgileri`` (``.profile-list``, grid) gizli kalır;
    genel ``[hidden]`` kuralı ``display`` kuralı olan öğelerde de geçerlidir."""
    css = client.get("/static/css/app.css").text
    assert re.search(r"\[hidden\]\s*\{\s*display:\s*none\s*!important;\s*\}", css)
    assert '<dl class="profile-list" id="oda-bilgileri" hidden>' in client.get("/oda/1").text
