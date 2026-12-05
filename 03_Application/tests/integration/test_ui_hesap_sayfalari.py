"""Hesap ekranları (statik) – UI-01, UI-02, UI-04, NFR-06; FR-01, FR-02, V-18.

Ekranların tarayıcıdaki davranışı (alan yanında Türkçe hata, 360/1280 px) TC-S-15 ve
TC-S-17 ile elle doğrulanır; burada sunulan HTML'in sözleşmesi denetlenir.
"""

import re

import pytest
from fastapi.testclient import TestClient

from fitdenge.api.pages import PAGES

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("path", sorted(PAGES))
def test_ui01_ui02_sayfalar_sunulur_ve_mobil_uyumlu(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    html = response.text
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in html
    assert 'lang="tr"' in html
    assert "/static/js/api.js" in html
    assert "/static/js/hesap.js" in html


def _field_names(html: str) -> set[str]:
    return set(re.findall(r'name="([A-Za-z]+)"', html))


def test_ui04_kayit_formu_alan_adlari_api_alanlariyla_ayni(client: TestClient) -> None:
    """fieldErrors anahtarı = form alanının name niteliği; hata alanın yanında çıkar."""
    html = client.get("/kayit").text
    assert {
        "fullName",
        "email",
        "password",
        "birthDate",
        "heightCm",
        "weightKg",
        "role",
        "kvkkConsent",
    } <= _field_names(html)
    assert "novalidate" in html  # Tarayıcının kendi dilindeki uyarılar yerine Türkçe mesajlar.
    assert 'type="checkbox"' in html
    for label in ("Kullanıcı", "Diyetisyen", "Spor Koçu"):
        assert f">{label}</option>" in html


def test_ui04_giris_ve_profil_formlari(client: TestClient) -> None:
    assert {"email", "password"} <= _field_names(client.get("/giris").text)
    assert {"heightCm", "weightKg"} <= _field_names(client.get("/profil").text)


def test_nfr06_hesap_betigi_html_islemez(client: TestClient) -> None:
    js = client.get("/static/js/hesap.js")
    assert js.status_code == 200
    assert "innerHTML" not in js.text
    assert "textContent" in js.text
    assert "homePath" in js.text  # UI-02 yönlendirmesi sunucudan gelir.


def test_ui04_alan_hatasi_alan_kapsayicisina_eklenir(client: TestClient) -> None:
    js = client.get("/static/js/api.js").text
    assert 'closest(".form-field")' in js


KVKK_SAMPLE_NOTICE = (
    "Bu metin ders projesi için örnektir; gerçek metin veri sorumlusu tarafından sağlanır."
)


def test_v18_kayit_formunda_aydinlatma_metni_baglantisi(client: TestClient) -> None:
    """Onay kutusunun yanında "Aydınlatma metni" bağlantısı; yeni sekmede açılır."""
    html = client.get("/kayit").text
    check_row = html[
        html.index('id="kvkkConsent"') : html.index("</div>", html.index('id="kvkkConsent"'))
    ]
    assert (
        '<a href="/kvkk-aydinlatma" target="_blank" rel="noopener">Aydınlatma metni</a>'
        in check_row
    )


def test_v18_aydinlatma_metni_sayfasi_ornek_uyarisi_en_ustte(client: TestClient) -> None:
    response = client.get("/kvkk-aydinlatma")
    assert response.status_code == 200
    html = response.text
    main = html[html.index("<main") :]
    assert KVKK_SAMPLE_NOTICE in main
    # Uyarı, sayfa içeriğinin en üstündedir: başlıktan ve metinden önce gelir.
    assert main.index(KVKK_SAMPLE_NOTICE) < main.index("<h1>") < main.index("<h2>")
    assert "<h1>KVKK aydınlatma metni</h1>" in main


def test_v18_aydinlatma_metni_oturumdan_bagimsiz_acilir(client: TestClient) -> None:
    """Sayfa betiği bu sayfada giriş ekranına veya ana sayfaya yönlendirmez."""
    js = client.get("/static/js/hesap.js").text
    branch = js[js.index('if (page === "kvkk-aydinlatma")') :]
    assert branch.index("return;") < branch.index("go(")
