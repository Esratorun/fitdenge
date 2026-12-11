"""M6 özel oda ekranı – UI-01, UI-04, NFR-05, NFR-06; FR-13, FR-14, FR-15, FR-16, BR-05, BR-08,
AC-09.1..AC-09.4, V-31, V-35, V-37, V-38, V-40, V-41.

İki katman:

* Statik sözleşme: ``/oda/{id}`` sunulur, betiğin kullandığı kimlikler HTML'de vardır, betik HTML
  işlemez (NFR-06).
* Davranış: gerçek ``oda.html``'in ağacı sahte DOM'a kurulur ve gerçek ``api.js``, ``hesap.js``,
  ``oda.js`` Node'da çalıştırılır (``tests/js/oda_senaryolari.js``): danışan / uzman, ACTIVE /
  EXPIRED / CANCELLED oda, 403, program formu, işaret, mesaj, yoklama (V-35) ve günlük özet.
  Node yoksa yerelde atlanır; CI'da zorunludur.

360/1280 px görünüm tarayıcıda elle denenir (TC-S-19, PR açıklaması).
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
SCENARIOS = APP_DIR / "tests" / "js" / "oda_senaryolari.js"
STATIC = APP_DIR / "src" / "fitdenge" / "static"
JS_DIR = STATIC / "js"
PAGE = STATIC / "pages" / "oda.html"
SCRIPT = (JS_DIR / "oda.js").read_text(encoding="utf-8")

IDS = [
    "oda-hata",
    "oda-uyari",
    "oda-bilgileri",
    "oda-sekmeler",
    "kayitlar-baglantisi",
    "sekme-program",
    "program-hata",
    "bos-program",
    "program-ozet",
    "program-gunleri",
    "program-duzenle",
    "program-formu",
    "gunleri-olustur",
    "gun-alanlari",
    "program-vazgec",
    "sekme-mesajlar",
    "mesaj-hata",
    "bos-mesaj",
    "mesaj-listesi",
    "mesaj-formu",
    "ozet-formu",
    "ozet-notu",
    "sekme-kayitlar",
    "kayit-formu",
    "kayit-tarihi",
    "kayit-hata",
    "kayit-pencere",
    "kayit-ozet",
    "kayit-ogun-baslik",
    "kayit-ogunler",
    "kayit-egzersiz-baslik",
    "kayit-egzersizler",
]
READ_ONLY = {
    "EXPIRED": "Abonelik sona erdi; oda salt okunur.",
    "CANCELLED": "Abonelik iptal edildi; oda salt okunur.",
}


# --------------------------------------------------------------------------- statik sözleşme
def test_ui02_oda_sayfasi_sunulur_ve_betik_kimlikleri_var(client: TestClient) -> None:
    response = client.get("/oda/3")
    assert response.status_code == 200
    html = response.text
    for element_id in IDS:
        assert f'id="{element_id}"' in html, element_id
        assert f'"{element_id}"' in SCRIPT, element_id
    assert "/static/js/oda.js" in html and 'data-page="korumali"' in html
    assert "/static/js/abonelik.js" not in html


def test_nfr06_oda_betigi_html_islemez() -> None:
    assert "innerHTML" not in SCRIPT and "insertAdjacentHTML" not in SCRIPT


def test_fr13_v37_v40_form_sinirlari_html_de() -> None:
    """FR-13 1000, V-40 500 karakter sınırı alanlarda; sunucu yine doğrular."""
    html = PAGE.read_text(encoding="utf-8")
    assert 'name="body" rows="3" maxlength="1000"' in html
    assert 'name="note" rows="2" maxlength="500"' in html
    assert "Bugünü uzmanıma gönder" in html  # AC-09.3


def test_ui01_oda_css_uzun_metni_kirar() -> None:
    """UI-01: mesaj ve madde metinleri 360 px'te taşmaz (``overflow-wrap: anywhere``)."""
    css = (STATIC / "css" / "app.css").read_text(encoding="utf-8")
    block = css[css.index(".program-day,\n.message,\n.summary-card {") :]
    assert "overflow-wrap: anywhere;" in block[: block.index("}")]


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
            pytest.fail("CI'da Node bulunamadı; M6 arayüz senaryoları çalıştırılamadı")
        pytest.skip("Node kurulu değil (yalnızca yerelde atlanır)")
    return _scenarios(node)[name]


def _visible(out: dict[str, Any]) -> set[str]:
    return {key for key, hidden in out["gizli"].items() if not hidden}


def test_ac091_danisan_programi_gun_gun_ve_isaret_dugmeleri() -> None:
    """AC-09.1, FR-16, BR-08: gün gün maddeler ve uyum yüzdesi; danışan yalnızca işaretlenebilir
    günlerde (bugün..bugün−7) Tamamlandı / Atlandı görür; mevcut durumun düğmesi pasif."""
    out = _run("danisanAktif")
    assert out["programOzet"] == "Diyet programı: 07.12.2026 – 09.12.2026"
    assert [d["baslik"] for d in out["program"]] == [
        "07.12.2026 Pazartesi · Uyum %50",
        "08.12.2026 Salı · Uyum %0",
        "09.12.2026 Çarşamba · Uyum %0",
    ]
    assert out["program"][0]["maddeler"][0] == {
        "metin": "Kahvaltıda yulaf",
        "durum": "Tamamlandı",
        "dugmeler": ["COMPLETED:pasif", "SKIPPED"],
    }
    assert out["program"][2]["maddeler"][0]["dugmeler"] == []  # gelecek gün
    assert out["isaretIstekleri"] == ['PUT /program-items/2/status {"status":"COMPLETED"}']
    assert out["isaretSonrasiProgramYuklendi"] == 2


def test_bug005_silinmis_maddeye_isaret_404_program_guncellendi_mesaji() -> None:
    """BUG-005, FR-16, UC-05 1a: eski sayfadaki düğmenin maddesi silinmişse (404) arayüz "Program
    güncellendi, sayfayı yenileyin" gösterir; başka madde işaretlenmez, düğme yeniden açılır."""
    out = _run("danisanAktif")
    assert out["silinmisMadde"] == {
        "hata": "Program güncellendi, sayfayı yenileyin",
        "dugmeAcik": True,
        "programYuklemesi": 2,
    }


def test_v31_danisan_gorunumu() -> None:
    """Danışan: program, mesajlar, mesaj ve özet formu; kayıtlar ve program düzenleme yok."""
    out = _run("danisanAktif")
    assert _visible(out) == {
        "oda-bilgileri",
        "oda-sekmeler",
        "sekme-program",
        "sekme-mesajlar",
        "mesaj-formu",
        "ozet-formu",
    }
    assert out["uzman"] == "Deniz Diyetisyen – Diyetisyen"


def test_fr13_zaman_cizelgesi_kart_ve_yanitlari() -> None:
    """FR-13, FR-15: mesajlar ve kartlar zaman sırasında; karta yanıt kartın altında; kart
    değerleri gösterilir; danışanda yanıt formu yok."""
    out = _run("danisanAktif")
    assert out["zamanCizelgesi"] == ["m10", "k5", "m12"]
    assert out["kartYanitlari"] == ["11"]
    assert out["kartYanitFormu"] == 0
    assert out["kartDegerleri"] == "Alınan: 1850.00 kcal · Yakılan: 300 kcal · Su: 2000 ml"


def test_nfr06_mesaj_ve_not_metin_olarak_yazilir() -> None:
    out = _run("danisanAktif")
    assert out["xss"] == {
        "metin": "Merhaba <b>uzman</b>",
        "cocukSayisi": 0,
        "kartNotu": "Akşam <i>tatlı</i> yedim",
    }


def test_v35_gonderilen_mesaj_hemen_eklenir_ve_yoklama() -> None:
    """V-35: gönderilen mesaj hemen eklenir; 10 sn'de bir yalnızca ``after=<son id>`` istenir."""
    out = _run("danisanAktif")
    assert out["ilkYoklama"] == {"bekleyen": 1, "gecikmeler": [10000]}
    assert out["mesajIstegi"] == [
        'POST /rooms/3/messages {"body":"Bugün <script>x</script> iyiydim"}'
    ]
    assert out["gonderimSonrasi"] == {"cizelge": ["m10", "k5", "m12", "m13"], "alan": ""}
    assert out["yoklamaSonrasi"] == {
        "cizelge": ["m10", "k5", "m12", "m13", "m14"],
        "istek": "GET /rooms/3/messages?after=13",
        "bekleyen": 1,
    }


@pytest.mark.parametrize(
    ("scenario", "timeline", "replies"),
    [
        ("yarisDanisan", ["k5", "m10", "m11", "m12"], []),
        ("yarisUzmanKartYaniti", ["k5", "m10", "m11"], ["12"]),
    ],
)
def test_bug006_gonderimden_once_gelen_karsi_taraf_mesaji_gorunur(
    scenario: str, timeline: list[str], replies: list[str]
) -> None:
    """BUG-006, FR-13, V-35, UC-05: A mesaj yazar (11), B yoklama gelmeden gönderir (12; mesaj
    formu ya da karta yanıt). Gönderimden sonra ``after=<son görülen id>`` (10) ile alınır: B'nin
    ekranında A'nın mesajı görünür, mesajlar sırayla ve tekrarsızdır; sonraki yoklama after=12."""
    out = _run(scenario)
    assert out["cizelge"] == timeline
    assert out["kartYanitlari"] == replies
    assert sorted(out["mesajKimlikleri"]) == ["10", "11", "12"]  # tekrarsız
    assert out["yoklamalar"] == [
        "GET /rooms/3/messages?after=0",
        "GET /rooms/3/messages?after=10",
        "GET /rooms/3/messages?after=12",
    ]
    assert out["hata"] is None


def test_v35_sekme_gizliyken_yoklama_durur() -> None:
    out = _run("danisanAktif")
    assert out["gizliyken"] == {"bekleyen": 0, "iptal": 1, "yeniIstek": 0}
    assert out["gorununce"] == {"istek": "GET /rooms/3/messages?after=14", "bekleyen": 1}


def test_v40_ikinci_ozet_mesaji_formda() -> None:
    """V-40: boş not gönderilmez (gövde ``{}``); 409 mesajı formda görünür (UI-04)."""
    out = _run("danisanAktif")
    assert out["ozetIstegi"] == ["POST /rooms/3/daily-summary {}"]
    assert out["ozetHatasi"] == {"alan": {}, "genel": "Bugünün özeti zaten gönderildi"}


def test_ac092_uzman_gorunumu_ve_danisan_kayitlari() -> None:
    """AC-09.2: uzman kayıtları salt okunur görür; işaret düğmesi yok; karta yanıt formu var."""
    out = _run("uzmanAktif")
    assert _visible(out) == {
        "oda-bilgileri",
        "oda-sekmeler",
        "kayitlar-baglantisi",
        "sekme-program",
        "sekme-mesajlar",
        "sekme-kayitlar",
        "mesaj-formu",
        "program-duzenle",
    }
    assert out["duzenleMetni"] == "Programı güncelle"
    assert all(m["dugmeler"] == [] for d in out["program"] for m in d["maddeler"])
    assert out["kartYanitFormu"] == 1
    assert out["kayitlar"] == {
        "ozet": ["190.00 kcal", "120 kcal", "70.00 kcal", "1500 ml", "%0"],
        "ogunler": ["Kahvaltı: Yulaf 50 g · 190.00 kcal"],
        "egzersizler": ["Yürüyüş 30 dk · 120 kcal"],
        "pencereGizli": True,
    }


def test_uc05_6b_pencere_disi_tarih_kayit_gostermez() -> None:
    out = _run("uzmanAktif")
    assert out["pencereDisi"] == {
        "pencere": "Bu tarih için kayıt gösterilmez (abonelik başlangıcından en fazla 7 gün "
        "önce: 24.11.2026).",
        "pencereGizli": False,
        "ozetGizli": True,
        "ogunler": 0,
    }


def test_v38_program_formu_bugunden_acilir() -> None:
    """V-36/V-38 (BUG-004): form mevcut programla dolar ama bugünden başlar (istek yalnızca bugün
    ve sonrasını tanımlar, geçmiş günler sunucuda korunur); tarih sınırları bugün ve abonelik
    bitiş günü."""
    out = _run("uzmanAktif")
    assert {k: out["form"][k] for k in ("gizli", "baslangic", "bitis", "min", "max")} == {
        "gizli": False,
        "baslangic": "2026-12-08",
        "bitis": "2026-12-09",
        "min": "2026-12-08",
        "max": "2026-12-31",
    }
    assert out["form"]["gunler"] == [
        {"ad": "days.0.items", "gun": "2026-12-08", "deger": "30 dk yürüyüş", "salt": False},
        {"ad": "days.1.items", "gun": "2026-12-09", "deger": "Sebze çorbası", "salt": False},
    ]


def test_bug004_bitmis_programda_form_bugunden_yeni_program_gibi_acilir() -> None:
    """BUG-004, V-38: program 03.12'de bitti (bugün 08.12); form 08..14 (7 gün) açılır, geçmiş ve
    boş gün alanı yoktur; istek yalnızca bugün ve sonrasını gönderir."""
    out = _run("bitmisProgram")
    assert (out["formBaslangic"], out["formBitis"], out["saltOkunur"]) == (
        "2026-12-08",
        "2026-12-14",
        0,
    )
    days = [f"2026-12-{d:02d}" for d in range(8, 15)]
    assert out["gunler"] == days
    assert out["istek"] == {
        "startDate": "2026-12-08",
        "endDate": "2026-12-14",
        "days": [{"date": d, "items": ["Yeni madde"]} for d in days],
    }
    assert out["formGizli"] is True


def test_v37_ui04_satirlar_madde_hata_gun_alaninin_yaninda() -> None:
    """V-37: her satır bir madde (boş satırlar atılır, kırpılır); ``days.1.items.0`` hatası günün
    alanının yanında (UI-04); başarıda form kapanır."""
    out = _run("uzmanAktif")
    sent = json.loads(out["ilkKayit"]["istek"].split(" ", 2)[2])
    assert sent["days"][1] == {"date": "2026-12-09", "items": ["30 dk yürüyüş", "Esneme"]}
    assert out["ilkKayit"]["hatalar"] == {
        "alan": {"days.1.items": "Madde 1-200 karakter olmalı"},
        "genel": "Gönderilen bilgiler geçersiz.",
    }
    assert out["ilkKayit"]["formGizli"] is False
    assert out["ikinciKayit"] == {
        "formGizli": True,
        "duzenleGizli": False,
        "hatalar": {"alan": {}, "genel": None},
    }


def test_fr14_gunleri_yeniden_olusturma_ve_vazgec() -> None:
    out = _run("uzmanAktif")
    assert out["yenidenOlustur"] == [
        "2026-12-08=30 dk yürüyüş",
        "2026-12-09=Yeni madde",
        "2026-12-10=",
    ]
    assert out["vazgec"] == {"formGizli": True, "duzenleGizli": False}


def test_ac093_uzman_karta_yanit_yazar() -> None:
    out = _run("uzmanAktif")
    assert out["yanit"] == {
        "hata": None,
        "istek": ['POST /rooms/3/messages {"body":"Devam","replyToCardId":5}'],
        "kartYanitlari": ["11", "13"],
    }


def test_ac091_bos_oda_ve_varsayilan_program_araligi() -> None:
    """Program ve mesaj yoksa boş durum metni; yeni program formu bugünden 7 gün."""
    assert _run("bosOda") == {
        "bosProgramGizli": False,
        "bosMesajGizli": False,
        "formBaslangic": "2026-12-08",
        "formBitis": "2026-12-14",
        "gunSayisi": 7,
    }


@pytest.mark.parametrize(
    ("case", "status", "label", "refund"),
    [
        ("danisanSuresiDoldu", "EXPIRED", "Süresi doldu", "–"),
        ("uzmanIptal", "CANCELLED", "İptal edildi", "0.00 TL"),
    ],
)
def test_v41_salt_okunur_odada_formlar_gizli_okuma_acik(
    case: str, status: str, label: str, refund: str
) -> None:
    """BR-05, AC-09.4, V-41: uyarı görünür; mesaj, özet, program ve yanıt formları ile işaret
    düğmeleri yok; mesajlar ve program okunur; yoklama yok."""
    out = _run(case)
    assert (out["uyari"], out["durum"], out["iade"]) == (READ_ONLY[status], label, refund)
    visible = _visible(out)
    assert {"oda-uyari", "sekme-program", "sekme-mesajlar"} <= visible
    assert not visible & {"mesaj-formu", "ozet-formu", "program-duzenle"}
    assert (out["isaretDugmesi"], out["kartYanitFormu"], out["yoklama"]) == (0, 0, 0)
    assert (out["cizelge"], out["gunSayisi"]) == (["m10", "k5", "m12"], 3)


def test_ac094_iptal_odada_uzman_kayitlari_goremez() -> None:
    out = _run("uzmanIptal")
    assert out["kayitHata"] == "Abonelik aktif değil; danışan kayıtları görüntülenemez"
    assert out["kayitOzetGizli"] is True


def test_nfr05_baska_kullanicinin_odasi_yalniz_hata() -> None:
    """V-31, NFR-05: 403'te yalnızca hata görünür; başka istek ve yoklama yapılmaz."""
    out = _run("yasak")
    assert _visible(out) == {"oda-hata"}
    assert out["hata"] == "Bu işlem için yetkiniz yok."
    assert (out["istekler"], out["yoklama"]) == (["GET /rooms/3"], 0)


def test_gorsel_oda_sekmeleri_ve_sohbet_balonlari() -> None:
    """Görsel iyileştirme (UI-01): "Mesajlar" açılır, "Program" sekmesi onu gizleyip programı açar;
    danışanın kendi mesajı sağda (message--own), uzmanınki solda."""
    out = _run("sekmeler")
    assert out["once"] == {"mesajlar": False, "program": True}
    assert out["sonra"] == {"mesajlar": True, "program": False}
    assert out["balonlar"] == {"10": "sag", "11": "sol", "12": "sol"}


@pytest.mark.parametrize("scenario", ["bug008Diyetisyen", "bug008Koc"])
def test_bug008_yoklama_karta_yanit_taslagini_ve_odagi_korur(scenario: str) -> None:
    """BUG-008, FR-15, AC-09.3, V-35: uzman (diyetisyen / koç) karta yanıt yazarken 10 sn
    yoklaması gelir. Yanıt kutusu aynı öğe kalır; yarım taslak ve odak korunur; mesaj kutusu, özet
    notu ve açık program formu silinmez. Yoklamanın getirdiği yeni mesaj, karta yanıt ve yeni kart
    yine görünür (yeni kartın kendi yanıt formu vardır)."""
    out = _run(scenario)
    assert out["yanitKutusuAyni"] is True
    assert out["yanitTaslagi"] == "Yarım yanıt"
    assert out["odakTaslakta"] is True
    assert out["mesajKutusu"] == "Yarım mesaj"
    assert out["programFormuAcik"] is True
    assert out["programTaslagi"] == "Taslak madde"
    assert out["cizelge"] == ["m10", "k5", "m12", "m13", "k6"]
    assert out["kart5Yanitlari"] == ["11", "14"]
    assert out["kart6YanitFormu"] == 1
    assert out["yoklamalar"] == [
        "GET /rooms/3/messages?after=0",
        "GET /rooms/3/messages?after=12",
        "GET /rooms/3/messages?after=13",
    ]


def test_bug008_danisan_yoklamada_mesaj_ve_ozet_taslagi_korunur() -> None:
    """BUG-008, FR-13, FR-15, V-35: danışanın yarım mesajı ve günlük özet notu yoklamada silinmez;
    yeni mesaj, uzmanın karta yanıtı ve yeni kart görünür (danışanda yanıt formu yoktur)."""
    out = _run("bug008Danisan")
    assert out["mesajKutusu"] == "Yarım mesaj"
    assert out["ozetNotu"] == "Yarım not"
    assert out["cizelge"] == ["m10", "k5", "m12", "m13", "k6"]
    assert out["kart5Yanitlari"] == ["11", "14"]
    assert out["kart6YanitFormu"] == 0
