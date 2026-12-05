"""M3 ekranları (statik) – UI-01, UI-03, UI-04; FR-06, FR-07, FR-08, NFR-06, V-22, V-23.

Tarayıcıdaki davranış (360/1280 px, dokunuş, Geri Al, öneri, son 7 gün) elle denenir
(TC-S-16, TC-S-17); burada sunulan HTML/JS sözleşmesi denetlenir.
"""

import re

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _names(html: str) -> set[str]:
    return set(re.findall(r'name="([A-Za-z]+)"', html))


def test_ui03_bugun_panelinde_su_karti_enerji_dengesi_ve_egzersiz_listesi(
    client: TestClient,
) -> None:
    html = client.get("/bugun").text
    for marker in ('id="su-icilen"', 'id="su-yuzde"', 'id="su-geri-al"', 'href="/su-hedefi"'):
        assert marker in html
    for key in ("intakeKcal", "burnedKcal", "netKcal"):
        assert f'data-enerji="{key}"' in html
    assert 'href="/son-7-gun"' in html
    assert 'id="egzersizler"' in html and 'id="egzersiz-ekle"' in html
    assert "/static/js/takip.js" in html


def test_ui04_su_hedefi_alan_adlari_api_alanlariyla_ayni(client: TestClient) -> None:
    assert {"dailyGoalMl", "glassSizeMl"} <= _names(client.get("/su-hedefi").text)


def test_ui04_egzersiz_formu_alan_adlari_ve_turler(client: TestClient) -> None:
    html = client.get("/egzersiz").text
    assert {"workoutType", "entryDate", "durationMin", "burnedKcal"} <= _names(html)
    for value, label in [
        ("WALKING", "Yürüyüş"),
        ("RUNNING", "Koşu"),
        ("CYCLING", "Bisiklet"),
        ("FITNESS", "Fitness"),
        ("SWIMMING", "Yüzme"),
        ("OTHER", "Diğer"),
    ]:
        assert f'<option value="{value}">{label}</option>' in html
    assert 'id="oneri"' in html


def test_fr08_son_7_gun_tablosu(client: TestClient) -> None:
    html = client.get("/son-7-gun").text
    assert 'id="son-gunler"' in html and 'class="day-table"' in html


def test_v22_ve_nfr06_takip_betigi(client: TestClient) -> None:
    """V-22: hedef yoksa "Su hedefinizi belirleyin"; NFR-06: metinler HTML olarak işlenmez."""
    script = client.get("/static/js/takip.js").text
    assert 'var NO_GOAL = "Su hedefinizi belirleyin";' in script
    assert "innerHTML" not in script
