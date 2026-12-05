"""FR-05 öğün kayıtları – AC-02.2, UC-01 5a/6a, BR-12, NFR-05, NFR-06, V-08 (SRS 5.2 /meal-items).

Uçtan uca akış TC-S-04'tedir (system/test_akis_fr03.py); burada uç noktaların tek tek davranışı.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import UserRole
from tests.factories import add_meal, food_id, login, make_user, meal_item_count, register

pytestmark = pytest.mark.integration


@pytest.fixture
def oturum(client: TestClient, foods: None) -> TestClient:
    assert register(client).status_code == 201
    return client


def _day(client: TestClient, day: str | None = None) -> dict:
    params = {"date": day} if day else None
    response = client.get("/meal-items", params=params)
    assert response.status_code == 200
    return response.json()


def test_fr05_bos_gun_dort_ogun_sifir_toplam(oturum: TestClient) -> None:
    body = _day(oturum)
    assert body["date"] == "2026-12-08"  # Varsayılan bugün (T0, Europe/Istanbul)
    assert [(m["mealType"], m["label"]) for m in body["meals"]] == [
        ("BREAKFAST", "Kahvaltı"),
        ("LUNCH", "Öğle"),
        ("DINNER", "Akşam"),
        ("SNACK", "Ara öğün"),
    ]
    zero = {"kcal": "0.0", "proteinG": "0.0", "carbG": "0.0", "fatG": "0.0"}
    assert body["totals"] == zero
    assert all(m["items"] == [] and m["totals"] == zero for m in body["meals"])


def test_fr05_ac_02_2_ogle_ogunune_eklenir_toplam_260_artar(
    oturum: TestClient, db_session: Session
) -> None:
    response = add_meal(oturum, db_session)
    assert response.status_code == 201
    item = response.json()
    assert item["mealType"] == "LUNCH" and item["foodName"] == "Pirinç pilavı"
    body = _day(oturum)
    lunch = body["meals"][1]
    assert [i["id"] for i in lunch["items"]] == [item["id"]]
    assert lunch["totals"]["kcal"] == body["totals"]["kcal"] == "260.0"
    assert body["meals"][0]["items"] == []


def test_fr05_tarih_verilmezse_bugun_ve_gecmis_gun_secilebilir(
    oturum: TestClient, db_session: Session
) -> None:
    body = {"foodId": food_id(db_session, "Elma"), "quantityG": 150, "mealType": "SNACK"}
    response = oturum.post("/meal-items", json=body)
    assert response.status_code == 201
    assert response.json()["entryDate"] == "2026-12-08"
    assert add_meal(oturum, db_session, entryDate="2026-12-03").status_code == 201  # UC-01 5a
    assert _day(oturum, "2026-12-03")["totals"]["kcal"] == "260.0"
    assert _day(oturum)["totals"]["kcal"] == "78.0"  # 52 × 150 / 100


def test_fr05_uc_01_6a_miktar_duzenlenir_ve_silinir_toplamlar_yeniden_hesaplanir(
    oturum: TestClient, db_session: Session
) -> None:
    item_id = add_meal(oturum, db_session).json()["id"]
    response = oturum.put(f"/meal-items/{item_id}", json={"quantityG": 100})
    assert response.status_code == 200
    assert (response.json()["kcal"], response.json()["quantityG"]) == ("130.0", 100)
    assert oturum.get(f"/meal-items/{item_id}").json()["kcal"] == "130.0"
    assert _day(oturum)["totals"]["kcal"] == "130.0"
    response = oturum.put(f"/meal-items/{item_id}", json={"quantityG": 2001})
    assert response.json()["fieldErrors"] == {"quantityG": "Miktar 1-2000 g arasında olmalı"}
    assert oturum.delete(f"/meal-items/{item_id}").status_code == 204
    assert _day(oturum)["totals"]["kcal"] == "0.0"
    assert meal_item_count(db_session) == 0
    assert oturum.get(f"/meal-items/{item_id}").status_code == 404


def test_fr05_gecersiz_besin_ve_ogun_400_kayit_yok(oturum: TestClient, db_session: Session) -> None:
    response = add_meal(oturum, db_session, foodId=999999)
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {"foodId": "Besin bulunamadı"}
    response = add_meal(oturum, db_session, mealType="BRUNCH")
    assert "mealType" in response.json()["fieldErrors"]
    response = add_meal(oturum, db_session, quantityG=2001)
    assert response.json()["fieldErrors"] == {"quantityG": "Miktar 1-2000 g arasında olmalı"}
    response = add_meal(oturum, db_session, quantityG=0, entryDate="2026-12-09")
    assert response.status_code == 400
    assert meal_item_count(db_session) == 0


def test_fr05_olmayan_kayit_404(oturum: TestClient) -> None:
    assert oturum.put("/meal-items/999", json={"quantityG": 10}).status_code == 404
    assert oturum.delete("/meal-items/999").status_code == 404


def test_fr05_gun_parametresi_gecersizse_400(oturum: TestClient) -> None:
    response = oturum.get("/meal-items", params={"date": "08.12.2026"})
    assert response.status_code == 400
    assert "date" in response.json()["fieldErrors"]


@pytest.mark.parametrize("role", [UserRole.DIETITIAN, UserRole.COACH, UserRole.ADMIN])
def test_nfr05_ogun_kaydi_yalnizca_kullanici_rolu(
    client: TestClient, db_session: Session, foods: None, role: UserRole
) -> None:
    make_user(db_session, "baska@ornek.com", role)
    assert login(client, "baska@ornek.com").status_code == 200
    assert client.get("/meal-items").status_code == 403
    assert add_meal(client, db_session).status_code == 403
    assert meal_item_count(db_session) == 0
