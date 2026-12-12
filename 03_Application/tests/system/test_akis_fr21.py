"""Sistem akışı: kayıt → öğün, su, egzersiz → "Verilerimi indir" – TC-S-20; FR-21 (CR-01), FR-01,
FR-03, FR-05, FR-06, FR-07, NFR-05, V-56..V-58 (Test_Design §5).

API dizisiyle yürütülür (AI servisi kullanılmaz). Excel uyumu (V-57) dosya baytlarından denetlenir:
UTF-8 BOM, ``;`` ayraç, ondalık virgül, GG.AA.YYYY.
"""

import csv
import io

import pytest
from fastapi.testclient import TestClient

from tests.factories import food_id, register

pytestmark = [pytest.mark.system, pytest.mark.usefixtures("foods", "mets")]


def test_tc_s_20_kayit_takip_ve_veri_indirme(client: TestClient, db_session) -> None:  # type: ignore[no-untyped-def]
    assert register(client).status_code == 201
    # 1. Takip kayıtları: Pirinç pilavı 200 g öğle (AC-02.2), iki bardak su, 30 dk koşu.
    meal = {"foodId": food_id(db_session, "Pirinç pilavı"), "quantityG": 200, "mealType": "LUNCH"}
    assert client.post("/meal-items", json=meal).status_code == 201
    assert client.put("/water-goal", json={"dailyGoalMl": 2000}).status_code == 200
    for _ in range(2):
        assert client.post("/water-logs", json={}).status_code == 201
    workout = client.post("/workouts", json={"workoutType": "RUNNING", "durationMin": 30}).json()
    # 2. Verilerimi indir (tarih yok → tüm kayıtlar).
    response = client.get("/me/data-export")
    assert response.status_code == 200
    assert response.headers["content-disposition"].endswith(
        'filename="fitdenge_verilerim_20261208.csv"'
    )
    assert response.content[:3] == b"\xef\xbb\xbf"
    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig")), delimiter=";"))
    assert [(r[0], r[1], r[3], r[4], r[6], r[8]) for r in rows[1:]] == [
        ("Öğün", "08.12.2026", "Öğle", "Pirinç pilavı", "", "260,0"),
        ("Su", "08.12.2026", "", "", "250", ""),
        ("Su", "08.12.2026", "", "", "250", ""),
        ("Egzersiz", "08.12.2026", "", "Koşu", "", str(workout["burnedKcal"])),
    ]
    # 3. Çıkıştan sonra indirme 401 (NFR-05).
    assert client.post("/auth/logout").status_code == 204
    assert client.get("/me/data-export").status_code == 401
