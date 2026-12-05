"""Sistem akışı: egzersiz → enerji dengesi → son 7 gün – TC-S-07; FR-07, FR-08, AC-05.1,
AC-05.2, UC-02 adım 3-6, 6a, V-23 (Test_Design §5).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import add_meal, add_workout, register

pytestmark = pytest.mark.system


def test_tc_s_07_70_kg_kullanici_30_dk(
    client: TestClient, db_session: Session, foods: None, mets: None
) -> None:
    assert register(client).status_code == 201  # 70 kg
    assert add_meal(client, db_session, "Tavuk döner", quantityG=900).status_code == 201
    # 1. UC-02 adım 4: önerilen 280 (AC-05.1).
    estimate = client.get(
        "/workouts/estimate", params={"workoutType": "RUNNING", "durationMin": 30}
    ).json()
    assert estimate["estimatedKcal"] == 280
    # 2. UC-02 adım 5: kullanıcı 300 yapar ve kaydeder.
    item = add_workout(client, burnedKcal=300).json()
    assert (item["estimatedKcal"], item["burnedKcal"]) == (280, 300)
    # 3. UC-02 adım 6: alınan 1800.0, yakılan 300, net 1500.0.
    balance = client.get("/energy-balance").json()
    assert (balance["intakeKcal"], balance["burnedKcal"], balance["netKcal"]) == (
        "1800.0",
        300,
        "1500.0",
    )
    # 4. UC-02 6a: son 7 günün net listesi (bugün−6 … bugün, en yeni önce).
    nets = [(d["date"], d["netKcal"]) for d in balance["lastDays"]]
    assert nets == [("2026-12-08", "1500.0")] + [(f"2026-12-0{n}", "0.0") for n in range(7, 1, -1)]
