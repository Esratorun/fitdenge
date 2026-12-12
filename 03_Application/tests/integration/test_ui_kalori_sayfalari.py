"""M2 ekranları (statik) – UI-01, UI-03, UI-04; FR-03, FR-04, FR-05, BR-11, AC-02.4, AC-03.3.

Tarayıcıdaki davranış (360/1280 px, düğmelerin kaydırmadan görünmesi, alan yanında hata)
TC-S-15, TC-S-16 ve TC-S-17 ile elle doğrulanır; burada sunulan HTML/JS sözleşmesi denetlenir.
"""

import re

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _names(html: str) -> set[str]:
    return set(re.findall(r'name="([A-Za-z]+)"', html))


def test_ui03_bugun_panelinde_besin_ekle_ve_fotografi_tara_ilk_bolumde(client: TestClient) -> None:
    html = client.get("/bugun").text
    main = html.split('<main class="container app-main" id="app-main">', 1)[1]
    actions = main.split("</section>", 1)[0]  # Ana içerikteki ilk bölüm
    assert 'href="/besin-ekle">Besin Ekle</a>' in actions
    assert 'href="/fotograf-tara">Fotoğrafı Tara</a>' in actions  # UI-03, BUG-009
    # M3: FR-06 tek dokunuş su düğmesi de ilk bölümde (UI-03; TC-S-16 elle doğrulanır).
    assert '<button class="button quick-actions__button" id="su-ekle" type="button">' in actions
    assert 'id="ogunler"' in main and 'id="gunluk-toplam"' in main
    assert '<input id="gun" name="date" type="date">' in main
    assert "/static/js/kalori.js" in html


def test_ui04_besin_ekle_alan_adlari_api_alanlariyla_ayni(client: TestClient) -> None:
    html = client.get("/besin-ekle").text
    assert {"q", "foodId", "quantityG", "mealType", "entryDate"} <= _names(html)
    for value, label in [
        ("BREAKFAST", "Kahvaltı"),
        ("LUNCH", "Öğle"),
        ("DINNER", "Akşam"),
        ("SNACK", "Ara öğün"),
    ]:
        assert f'<option value="{value}">{label}</option>' in html


def test_fr04_fotograf_secici_kamera_ve_galeri_jpg_png(client: TestClient) -> None:
    html = client.get("/fotograf-tara").text
    assert (
        '<input id="photo" name="photo" type="file" accept="image/jpeg,image/png"\n'
        '                 capture="environment">'
    ) in html
    assert {"photo", "foodId", "quantityG", "mealType", "entryDate"} <= _names(html)
    assert 'href="/besin-ekle">Metinle ara</a>' in html  # AC-03.3 yönlendirme


def test_ui04_aday_secilmeden_onay_mesaji_aday_listesinin_ustunde_genel_uyari_alaninda(
    client: TestClient,
) -> None:
    """BR-11, UI-04 (PR #5 onay notu 6): "Önce bir besin seçin" ilk adayın radyo düğmesine
    bağlanmaz; formun başına eklenen genel uyarı alanında (.form-error), aday listesinin üstünde."""
    script = client.get("/static/js/kalori.js").text
    assert 'var PICK_FIRST = "Önce bir besin seçin";' in script
    assert "FitDenge.showFieldErrors(form, {}, PICK_FIRST);" in script
    assert "{ aday: PICK_FIRST }" not in script
    api = client.get("/static/js/api.js").text
    assert 'node.className = "form-error";' in api
    assert "form.insertBefore(node, form.firstChild);" in api
    html = client.get("/fotograf-tara").text
    form = html[html.index('<form id="onay-formu"') :]
    # Formun ilk öğesi aday listesi; genel uyarı bu listenin önüne eklenir.
    assert form.index('<fieldset class="candidates">') < form.index('name="foodId"')


def test_ac_02_4_ipucu_metni_ve_arama_iki_karakterden_once_yapilmaz(client: TestClient) -> None:
    script = client.get("/static/js/kalori.js").text
    assert 'var SEARCH_HINT = "En az 2 karakter girin";' in script
    assert "if (text.length < 2)" in script
    # Değerler sunucuda hesaplanır (BR-12); önizleme uç noktası kullanılır.
    assert "/nutrition?quantityG=" in script
    assert "/food-recognition" in script and "/meal-items" in script
