"""Uçtan uca: fotoğraftan tanıma ve onay – TC-S-05; FR-04, BR-11, AC-03.2, UC-01 1a, 1a-4
(Test_Design §5). AI servisi MockFoodRecognizer."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.services.food_recognizer import MockFoodRecognizer
from tests.factories import jpeg_bytes, meal_item_count, register, upload

pytestmark = pytest.mark.system


def test_tc_s_05_fotografi_tara_mock_adaylar_aday(
    client: TestClient, db_session: Session, foods: None, recognizer: MockFoodRecognizer
) -> None:
    assert register(client).status_code == 201
    recognizer.candidates = MockFoodRecognizer(
        candidates=[("Mercimek çorbası", "0.82"), ("Ezogelin çorbası", "0.55")]
    ).candidates
    # 1. deneme: Fotoğrafı Tara → adaylar; aday seçilip 250 g onaylanır → kayıt oluşur.
    candidates = upload(client, jpeg_bytes()).json()["candidates"]
    assert [c["name"] for c in candidates] == ["Mercimek çorbası", "Ezogelin çorbası"]
    assert meal_item_count(db_session) == 0
    body = {"foodId": candidates[0]["foodId"], "quantityG": 250, "mealType": "LUNCH"}
    assert client.post("/meal-items", json=body).status_code == 201
    assert meal_item_count(db_session) == 1
    assert client.get("/meal-items").json()["totals"]["kcal"] == "180.0"
    # 2. deneme: adaylar gelir, kullanıcı onaylamadan kapatır (UC-01 1a-4) → kayıt yok.
    assert len(upload(client, jpeg_bytes()).json()["candidates"]) == 2
    assert meal_item_count(db_session) == 1
    assert client.get("/meal-items").json()["totals"]["kcal"] == "180.0"
    assert len(recognizer.calls) == 2
