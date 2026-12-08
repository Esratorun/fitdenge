"""M4 ekranları – UI-01, UI-02, UI-04, NFR-05, NFR-06; FR-09, FR-10, V-04, V-25, V-26.

İki katman:

* Statik sözleşme: sunulan HTML'deki alan adları API alanlarıyla (``fieldErrors`` anahtarları)
  aynıdır; M1 yer tutucu metinleri kalkmıştır; betik HTML işlemez.
* Davranış: gerçek ``api.js``, ``hesap.js`` ve ``uzman.js`` Node'da sahte DOM ile çalıştırılır
  (``tests/js/uzman_senaryolari.js``): rol sayfası yönlendirmesi (UI-02, V-04; PR #3 notu 4),
  uzman kaydının multipart gövdesi (FR-09) ve Başvuru durumu ekranı (AC-06.1, UC-03 4a, AC-06.3,
  V-25). Node yoksa yerelde atlanır; CI'da zorunludur.

360/1280 px, belge yükleme ve admin kararları tarayıcıda elle denenir (TC-S-17, PR açıklaması).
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
SCENARIOS = APP_DIR / "tests" / "js" / "uzman_senaryolari.js"
JS_DIR = APP_DIR / "src" / "fitdenge" / "static" / "js"


def _names(html: str) -> set[str]:
    return set(re.findall(r'name="([A-Za-z]+)"', html))


# --------------------------------------------------------------------------- statik sözleşme
def test_fr09_kayit_formunda_uzman_alanlari_ve_belge_secimi(client: TestClient) -> None:
    html = client.get("/kayit").text
    assert {"specialtyDescription", "bio", "monthlyFee", "documents"} <= _names(html)
    assert 'id="uzman-alanlari" hidden' in html  # Yalnızca uzman rolü seçilince görünür.
    assert 'type="file" multiple' in html
    assert 'accept=".pdf,.jpg,.jpeg,.png,' in html  # BR-09 türleri
    assert 'step="0.01"' in html  # V-28: en fazla iki ondalık
    assert "/static/js/uzman.js" in html


@pytest.mark.parametrize(
    ("path", "placeholder"),
    [
        ("/basvuru-durumu", "uzman doğrulama modülüyle burada gösterilecek"),
        ("/danisanlarim", "abonelik modülüyle eklenecek"),
        ("/bekleyen-basvurular", "içerik ilgili modülde eklenecek"),
    ],
)
def test_ui02_m1_yer_tutuculari_gercek_icerikle_degisti(
    client: TestClient, path: str, placeholder: str
) -> None:
    html = client.get(path).text
    assert placeholder not in html
    assert 'data-uzman="' in html and "/static/js/uzman.js" in html


def test_v04_basvuru_durumu_ekrani(client: TestClient) -> None:
    html = client.get("/basvuru-durumu").text
    for key in ("status", "submittedAt", "decidedAt", "rejectionReason", "reapplyDate"):
        assert f'data-durum="{key}"' in html
    assert 'href="/yeniden-basvuru">Yeniden başvur</a>' in html  # V-25


def test_v25_yeniden_basvuru_formu_hesap_bilgisi_istemez(client: TestClient) -> None:
    names = _names(client.get("/yeniden-basvuru").text) - {"viewport"}  # meta etiketi
    assert names == {"specialtyDescription", "bio", "monthlyFee", "documents"}


def test_fr10_bekleyen_basvurular_onay_ret_ve_gerekce(client: TestClient) -> None:
    html = client.get("/bekleyen-basvurular").text
    assert 'data-karar="approve">Onayla</button>' in html
    assert 'data-karar="reject">Reddet</button>' in html
    assert 'name="reason"' in html  # fieldErrors["reason"] alanın yanında (V-29)
    assert ">Bekleyen başvuru yok<" in html


def test_v04_danisanlarim_rozet_ve_bos_liste(client: TestClient) -> None:
    html = client.get("/danisanlarim").text
    assert ">Onaylı Uzman<" in html
    assert ">Henüz aktif danışanınız yok<" in html


def test_v26_profilde_uzman_bolumu_ve_ucret_formu(client: TestClient) -> None:
    html = client.get("/profil").text
    assert 'id="uzman-bolumu"' in html and 'id="ucret-formu"' in html
    assert ">Onaylı Uzman<" in html
    assert 'name="monthlyFee"' in html


def test_nfr06_uzman_betigi_html_islemez_ve_belgeyi_yeni_sekmede_acar(client: TestClient) -> None:
    script = client.get("/static/js/uzman.js").text
    assert "innerHTML" not in script
    assert 'link.target = "_blank"' in script and 'link.rel = "noopener"' in script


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
            pytest.fail("CI'da Node bulunamadı; M4 arayüz senaryoları çalıştırılamadı")
        pytest.skip("Node kurulu değil (yalnızca yerelde atlanır)")
    return _scenarios(node)[name]


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("kullaniciBekleyenBasvurular", "/bugun"),
        ("kullaniciDanisanlarim", "/bugun"),
        ("kullaniciYenidenBasvuru", "/bugun"),
        ("bekleyenUzmanDanisanlarim", "/basvuru-durumu"),
        ("bekleyenUzmanBekleyenBasvurular", "/basvuru-durumu"),
        ("bekleyenUzmanBasvuruDurumu", None),
        ("bekleyenUzmanYenidenBasvuru", None),
        ("onayliUzmanBasvuruDurumu", "/danisanlarim"),
        ("onayliUzmanDanisanlarim", None),
        ("adminDanisanlarim", "/bekleyen-basvurular"),
        ("adminBugun", "/bekleyen-basvurular"),
        ("adminYenidenBasvuru", "/bekleyen-basvurular"),
    ],
)
def test_ui02_v04_rol_sayfasi_yonlendirmesi(case: str, expected: str | None) -> None:
    """Başka role ait hedef sayfa açılınca kendi hedef sayfasına gidilir (None: kalır)."""
    assert _run("yonlendirme")[case] == expected


def test_fr09_uzman_kaydi_multipart_alanlar_ve_belgeler() -> None:
    result = _run("kayitUzman")
    assert result["uzmanAlanlariGizli"] is False
    assert result["multipart"] is True
    assert result["govde"] == [
        ["fullName", "Deniz Deneme"],
        ["role", "DIETITIAN"],
        ["specialtyDescription", "Spor beslenmesi"],
        ["bio", "Özgeçmiş metni"],
        ["monthlyFee", "750.50"],
        ["kvkkConsent", "true"],
        ["documents", "dosya:diploma.pdf"],
        ["documents", "dosya:sertifika.png"],
    ]
    assert result["gidilen"] == "/basvuru-durumu"


def test_fr01_kullanici_kaydi_json_ve_uzman_alanlari_gonderilmez() -> None:
    result = _run("kayitKullanici")
    assert result["uzmanAlanlariGizli"] is True
    assert result["multipart"] is False
    assert result["govde"] == {"fullName": "Deniz Deneme", "role": "USER", "kvkkConsent": True}
    assert result["gidilen"] == "/bugun"


def test_ac061_bekleyen_basvuru_incelemede() -> None:
    result = _run("basvuruDurumu")["bekleyen"]
    assert result["mesaj"] == "Başvurunuz incelemede"
    assert result["alanlar"]["status"] == "İncelemede"
    # 23:30 Istanbul anı aynı gün gösterilir (V-08; API +03:00 döner).
    assert result["alanlar"]["submittedAt"] == "01.12.2026"
    assert result["yenidenBasvurBaglantisi"] is False


def test_uc03_4a_ac063_ret_gerekcesi_tarih_ve_engel() -> None:
    result = _run("basvuruDurumu")["reddedilenErken"]
    assert result["alanlar"]["rejectionReason"] == "Belge okunaklı değil."
    assert result["alanlar"]["reapplyDate"] == "15.12.2026"
    assert result["engel"] == "Yeniden başvuru 15.12.2026 tarihinden itibaren yapılabilir"
    assert result["yenidenBasvurBaglantisi"] is False


def test_v25_kosullar_saglaninca_yeniden_basvur_baglantisi() -> None:
    result = _run("basvuruDurumu")["reddedilenUygun"]
    assert result["engel"] is None
    assert result["yenidenBasvurBaglantisi"] is True
    assert result["alanlar"]["applicationCount"] == "2 / 3"


def test_br07_hak_bitince_neden_gosterilir_baglanti_yok() -> None:
    result = _run("basvuruDurumu")["hakBitti"]
    assert result["engel"] == "En fazla 3 başvuru yapılabilir; başvuru hakkınız bitti"
    assert result["yenidenBasvurBaglantisi"] is False
    assert result["alanlar"]["applicationCount"] == "3 / 3"


@pytest.mark.parametrize(
    ("case", "hidden", "target"),
    [
        ("bekleyen", True, "/basvuru-durumu"),
        ("onayli", True, "/basvuru-durumu"),
        ("reddedilenErken", True, "/basvuru-durumu"),  # PR #12 onay notu 3, AC-06.3
        ("hakBitti", True, "/basvuru-durumu"),  # PR #12 onay notu 3, BR-07 (3/3)
        ("reddedilenUygun", False, None),
    ],
)
def test_br07_yeniden_basvuru_formu_engel_varken_gosterilmez(
    case: str, hidden: bool, target: str | None
) -> None:
    """PR #9 notu 4, PR #12 onay notu 3, BR-07, SRS 6.3, AC-06.3: bekleyen/onaylı uzmanda ve
    BR-07'yi sağlamayan (ret + 7 gün dolmamış, 3/3 hak bitmiş) reddedilmiş uzmanda form gizli kalır
    ve Başvuru durumu ekranına gidilir; koşul sağlanan reddedilmiş uzmanda form görünür."""
    result = _run("yenidenBasvuru")[case]
    assert (result["formGizli"], result["gidilen"]) == (hidden, target)
    if not hidden:
        assert result["ucret"] == "750.00"


def test_br07_yeniden_basvuru_sayfasinda_form_baslangicta_gizli(client: TestClient) -> None:
    """PR #9 notu 4: form betik engel olmadığını görene kadar gizlidir."""
    assert (
        '<form id="yeniden-basvuru-formu" novalidate hidden>' in client.get("/yeniden-basvuru").text
    )


def test_v31_danisanlarim_satirinda_odaya_baglanti() -> None:
    """M5: Danışanlarım ACTIVE aboneleri tarih aralığı ve oda bağlantısıyla gösterir (V-31)."""
    rows = _run("danisanlarim")
    assert len(rows) == 1
    assert rows[0]["metin"].startswith("Ayşe Deneme – ")
    assert rows[0]["metin"].endswith("Odaya git")
    assert rows[0]["oda"] == "/oda/9"
