"""Uçtan uca: metinle öğün ekleme, düzenleme, silme – TC-S-04; FR-03, FR-05, AC-02.1, AC-02.2,
UC-01 normal akış ve 6a, BR-12 (Test_Design §5)."""

import pytest
from fastapi.testclient import TestClient

from tests.factories import register

pytestmark = pytest.mark.system


def _day(client: TestClient) -> dict:
    return client.get("/meal-items").json()


def test_tc_s_04_pil_arar_pirinc_pilavi_200(client: TestClient, foods: None) -> None:
    assert register(client).status_code == 201
    # UC-01 1-2: "pil" yazılır, eşleşen besinler listelenir.
    items = client.get("/foods", params={"q": "pil"}).json()["items"]
    pilav = next(item for item in items if item["name"] == "Pirinç pilavı")
    # UC-01 3-4: 200 g girilir; kayıttan önce AC-02.1 değerleri gösterilir.
    preview = client.get(f"/foods/{pilav['id']}/nutrition", params={"quantityG": 200}).json()
    assert (preview["kcal"], preview["proteinG"], preview["carbG"], preview["fatG"]) == (
        "260.0",
        "5.4",
        "56.0",
        "0.6",
    )
    assert _day(client)["totals"]["kcal"] == "0.0"
    # UC-01 5-6 (AC-02.2): Öğle öğününe eklenir; Öğle listesinde görünür, toplam +260.0.
    body = {"foodId": pilav["id"], "quantityG": 200, "mealType": "LUNCH", "entryDate": "2026-12-08"}
    created = client.post("/meal-items", json=body)
    assert created.status_code == 201
    day = _day(client)
    lunch = next(m for m in day["meals"] if m["mealType"] == "LUNCH")
    assert [i["foodName"] for i in lunch["items"]] == ["Pirinç pilavı"]
    expected = {"kcal": "260.0", "proteinG": "5.4", "carbG": "56.0", "fatG": "0.6"}
    assert lunch["totals"] == day["totals"] == expected
    # UC-01 6a: miktar 100 g yapılır → 130.0; öğün bazlı ve toplam makrolar yeniden hesaplanır.
    item_id = created.json()["id"]
    assert client.put(f"/meal-items/{item_id}", json={"quantityG": 100}).status_code == 200
    day = _day(client)
    expected = {"kcal": "130.0", "proteinG": "2.7", "carbG": "28.0", "fatG": "0.3"}
    assert day["meals"][1]["totals"] == day["totals"] == expected
    # UC-01 6a: silinir → toplamdan düşer.
    assert client.delete(f"/meal-items/{item_id}").status_code == 204
    day = _day(client)
    assert day["totals"]["kcal"] == "0.0"
    assert day["meals"][1]["items"] == []
