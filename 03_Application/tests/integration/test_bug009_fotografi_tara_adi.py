"""BUG-009 (Issue #23) regresyon testi – UI-03, UC-01 adım 1, FR-04, TC-S-16.

SRS 5.1 UI-03 ve UC-01 düğmeyi "Fotoğrafı Tara" olarak adlandırır. PR #20'deki görsel
iyileştirmede düğme ve sayfa başlığı "Fotoğrafla Besin Ekle" olmuştu; eski arayüz testleri yeni
adı doğruladığı için sapma yakalanmadı (Adım 8-A, TC-S-16'da bulundu).
"""

from fastapi.testclient import TestClient


def test_bug009_ui03_bugun_ilk_bolumde_fotografi_tara_dugmesi(client: TestClient) -> None:
    html = client.get("/bugun").text
    main = html.split('<main class="container app-main" id="app-main">', 1)[1]
    actions = main.split("</section>", 1)[0]
    assert 'id="fotografi-tara" href="/fotograf-tara">Fotoğrafı Tara</a>' in actions
    assert "Fotoğrafla Besin Ekle" not in html


def test_bug009_uc01_fotograf_sayfasi_basligi_fotografi_tara(client: TestClient) -> None:
    html = client.get("/fotograf-tara").text
    assert "<title>Fotoğrafı Tara – FitDenge</title>" in html
    assert "<h1>Fotoğrafı Tara</h1>" in html
    assert "Fotoğrafla Besin Ekle" not in html
