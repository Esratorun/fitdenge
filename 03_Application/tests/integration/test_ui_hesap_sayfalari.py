"""Hesap ekranları (statik) – UI-01, UI-02, UI-04, NFR-06; FR-01, FR-02.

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
