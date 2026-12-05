"""Sistem akışları – TC-S-01, TC-S-03; FR-01, FR-02, FR-07, BR-12, UI-02, AC-01.1, RR-07
(Test_Design §5).
"""

import pytest
from fastapi.testclient import TestClient

from tests.factories import add_workout, login, register

pytestmark = pytest.mark.system

# AC-01.1: geçerli ad, kayıtlı olmayan e-posta, "Denge2026", 175 cm, 70 kg, Kullanıcı, KVKK.
# T0 = 08.12.2026'da 20 yaşında: doğum 15.06.2006.
AC_01_1 = {
    "fullName": "Elif Örnek",
    "email": "elif@ornek.com",
    "password": "Denge2026",
    "birthDate": "2006-06-15",
    "heightCm": 175,
    "weightKg": 70,
    "role": "USER",
    "kvkkConsent": True,
}


def test_tc_s_01_20_yasinda_kisi_ac_01(client: TestClient) -> None:
    # 1. Kayıt: hesap oluşur, oturum otomatik açılır ve "Bugün" paneline yönlenir
    #    (V-19; AC-01.1, UI-02).
    response = client.post("/auth/register", json=AC_01_1)
    assert response.status_code == 201
    assert response.json()["homePath"] == "/bugun"
    page = client.get(response.json()["homePath"])
    assert page.status_code == 200
    assert "<h1>Bugün</h1>" in page.text
    assert client.get("/me").json()["email"] == "elif@ornek.com"
    # 2. Çıkış: korumalı istekler 401 (FR-02, NFR-05).
    assert client.post("/auth/logout").status_code == 204
    assert client.get("/me").status_code == 401
    assert client.put("/me", json={"heightCm": 176, "weightKg": 71}).status_code == 401
    # 3. Tekrar giriş: yine "Bugün" (UI-02).
    response = login(client, "elif@ornek.com", "Denge2026")
    assert response.status_code == 200
    assert response.json()["homePath"] == "/bugun"
    assert client.get("/me").status_code == 200


def test_tc_s_03_profilde_boy_ve_kilo_guncellenir(client: TestClient, mets: None) -> None:
    """Önceki gün egzersiz kaydı varken profilde boy ve kilo güncellenir: profil değişir;
    geçmiş egzersizin kalorisi ve saklanan kilosu değişmez; yeni kayıt yeni kiloyla hesaplanır
    (FR-07, RR-07)."""
    assert register(client).status_code == 201  # Ayşe: 175 cm, 70 kg
    old = add_workout(client, entryDate="2026-12-07").json()
    assert (old["weightKgAtEntry"], old["burnedKcal"]) == ("70.0", 280)
    # 1. Profil güncellenir.
    response = client.put("/me", json={"heightCm": 180, "weightKg": 80})
    assert response.status_code == 200
    me = client.get("/me").json()
    assert (me["heightCm"], me["weightKg"]) == (180, "80.0")
    # 2. Geçmiş kayıt yeniden hesaplanmaz.
    assert client.get(f"/workouts/{old['id']}").json() == old
    balance = client.get("/energy-balance").json()["lastDays"]
    assert balance[1] == {
        "date": "2026-12-07",
        "intakeKcal": "0.0",
        "burnedKcal": 280,
        "netKcal": "-280.0",
    }
    # 3. Yeni kayıt yeni kiloyla: 8.0 × 80 × 0.5 = 320.
    new = add_workout(client).json()
    assert (new["weightKgAtEntry"], new["estimatedKcal"], new["burnedKcal"]) == ("80.0", 320, 320)
