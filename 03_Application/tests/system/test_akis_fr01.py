"""Sistem akışı: kayıt → çıkış → giriş – TC-S-01; FR-01, FR-02, UI-02, AC-01.1 (Test_Design §5).

TC-S-03 (profil güncellemesi + geçmiş egzersiz kaydı) egzersiz kaydına (FR-07, M3) bağlıdır;
M3 adımında bu dosyaya eklenecek.
"""

import pytest
from fastapi.testclient import TestClient

from tests.factories import login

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
