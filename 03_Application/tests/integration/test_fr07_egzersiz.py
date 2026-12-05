"""FR-07 egzersiz günlüğü uç noktaları – AC-05.1, AC-05.3, BR-12, NFR-05, V-14, V-24, RR-07
(Test_Design §2.5; SRS 5.2 /workouts).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import add_workout, register, workout_count

pytestmark = pytest.mark.integration


@pytest.fixture
def oturum(client: TestClient, mets: None) -> TestClient:
    assert register(client).status_code == 201  # Ayşe, 70 kg
    return client


def test_ac05_1_oneri_ve_kayit_280(oturum: TestClient) -> None:
    """AC-05.1: 70 kg, 30 dk koşu → önerilen 280; kalori verilmezse önerilen kaydedilir."""
    estimate = oturum.get(
        "/workouts/estimate", params={"workoutType": "RUNNING", "durationMin": 30}
    )
    assert estimate.json() == {
        "workoutType": "RUNNING",
        "durationMin": 30,
        "met": "8.0",
        "weightKg": "70.0",
        "estimatedKcal": 280,
    }
    item = add_workout(oturum).json()
    assert (item["label"], item["estimatedKcal"], item["burnedKcal"]) == ("Koşu", 280, 280)
    assert (item["weightKgAtEntry"], item["metAtEntry"]) == ("70.0", "8.0")
    day = oturum.get("/workouts").json()
    assert (len(day["items"]), day["burnedKcal"]) == (1, 280)


def test_ac05_3_sure_601_kaydedilmez(oturum: TestClient, db_session: Session) -> None:
    """AC-05.3: kayıtta ve öneri isteğinde 601 dk → 400, "Süre 1-600 dakika arasında olmalı"."""
    message = {"durationMin": "Süre 1-600 dakika arasında olmalı"}
    assert add_workout(oturum, durationMin=601).json()["fieldErrors"] == message
    response = oturum.get(
        "/workouts/estimate", params={"workoutType": "RUNNING", "durationMin": 601}
    )
    assert (response.status_code, response.json()["fieldErrors"]) == (400, message)
    assert workout_count(db_session) == 0


def test_fr07_kullanici_oneriyi_degistirir(oturum: TestClient) -> None:
    """V-14: önerilen 280 yerine 300 kaydedilir; önerilen değer de saklanır."""
    item = add_workout(oturum, burnedKcal=300).json()
    assert (item["estimatedKcal"], item["burnedKcal"]) == (280, 300)


def test_fr07_kilo_degisince_gecmis_kayit_yeniden_hesaplanmaz(oturum: TestClient) -> None:
    """FR-07, RR-07: profil kilosu 70 → 80; eski kayıt 280 / 70.0 kg kalır, yeni kayıt 320."""
    old = add_workout(oturum, entryDate="2026-12-07").json()
    assert oturum.put("/me", json={"heightCm": 175, "weightKg": 80}).status_code == 200
    assert oturum.get(f"/workouts/{old['id']}").json() == old
    new = add_workout(oturum).json()
    assert (new["weightKgAtEntry"], new["burnedKcal"]) == ("80.0", 320)
    day = oturum.get("/workouts", params={"date": "2026-12-07"}).json()
    assert [(i["burnedKcal"], i["weightKgAtEntry"]) for i in day["items"]] == [(280, "70.0")]


def test_v24_duzenlemede_saklanan_kilo_kullanilir(oturum: TestClient) -> None:
    """V-24: profil kilosu değiştikten sonra düzenlenen eski kayıt eski kiloyla (70 kg)
    hesaplanır; tür değişirse MET yeni türün Ek A değeri olur ve saklanır."""
    old = add_workout(oturum, entryDate="2026-12-07").json()
    oturum.put("/me", json={"heightCm": 175, "weightKg": 80})
    params = {"workoutType": "WALKING", "durationMin": 60, "workoutId": old["id"]}
    estimate = oturum.get("/workouts/estimate", params=params).json()
    assert (estimate["weightKg"], estimate["met"], estimate["estimatedKcal"]) == (
        "70.0",
        "3.5",
        245,
    )
    body = {"workoutType": "WALKING", "durationMin": 60}
    edited = oturum.put(f"/workouts/{old['id']}", json=body).json()
    assert edited["entryDate"] == "2026-12-07"  # Tarih verilmezse değişmez.
    assert (edited["weightKgAtEntry"], edited["metAtEntry"]) == ("70.0", "3.5")
    assert (edited["estimatedKcal"], edited["burnedKcal"]) == (245, 245)
    # Profil kilosuyla (80 kg) hesaplansaydı 280 olurdu.
    new_estimate = oturum.get("/workouts/estimate", params=body)
    assert new_estimate.json()["estimatedKcal"] == 280
    edited = oturum.put(f"/workouts/{old['id']}", json={**body, "burnedKcal": 200}).json()
    assert (edited["estimatedKcal"], edited["burnedKcal"]) == (245, 200)


def test_fr07_silme_ve_olmayan_kayit(oturum: TestClient, db_session: Session) -> None:
    item = add_workout(oturum).json()
    assert oturum.delete(f"/workouts/{item['id']}").status_code == 204
    assert workout_count(db_session) == 0
    for response in (
        oturum.get(f"/workouts/{item['id']}"),
        oturum.put(f"/workouts/{item['id']}", json={"workoutType": "RUNNING", "durationMin": 1}),
        oturum.delete(f"/workouts/{item['id']}"),
        oturum.get(
            "/workouts/estimate",
            params={"workoutType": "RUNNING", "durationMin": 1, "workoutId": item["id"]},
        ),
    ):
        assert response.status_code == 404
        assert response.json()["message"] == "Egzersiz kaydı bulunamadı"
