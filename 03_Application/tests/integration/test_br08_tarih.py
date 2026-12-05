"""BR-08 uç nokta testleri – TC-I-22 (öğün kısmı), TC-I-23; FR-05, V-08, AC-05.4 (Test_Design §2.8).

TC-I-22 kısmi – kalan kısım M3 (Test_Design §0.5): bu adımda yalnızca öğün uç noktası
(``POST /meal-items``); su ve egzersiz uç noktaları M3'te aynı teste eklenecek.
"""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import MealItem
from tests.factories import add_meal, meal_item_count, register

pytestmark = pytest.mark.integration

BUGUN_EKSI_8 = "2026-11-30"
BUGUN_ARTI_1 = "2026-12-09"


@pytest.fixture
def oturum(client: TestClient, foods: None) -> TestClient:
    assert register(client).status_code == 201
    return client


def test_tc_i_22_ogun_su_ve_egzersiz_uc(oturum: TestClient, db_session: Session) -> None:
    """Öğün: bugün−8 ve bugün+1 → R-400 (alan: entryDate); kayıt yok."""
    response = add_meal(oturum, db_session, entryDate=BUGUN_ARTI_1)
    assert response.status_code == 400
    assert response.json()["message"] == "Gelecek tarihe kayıt girilemez"
    assert response.json()["fieldErrors"] == {"entryDate": "Gelecek tarihe kayıt girilemez"}
    response = add_meal(oturum, db_session, entryDate=BUGUN_EKSI_8)
    assert response.status_code == 400
    assert set(response.json()["fieldErrors"]) == {"entryDate"}
    assert meal_item_count(db_session) == 0
    # Sınırlar: bugün ve bugün−7 kabul (UC-01 5a).
    assert add_meal(oturum, db_session, entryDate="2026-12-08").status_code == 201
    assert add_meal(oturum, db_session, entryDate="2026-12-01").status_code == 201
    assert meal_item_count(db_session) == 2


def test_tc_i_23_bugun8_tarihli_mevcut_ogun_kaydini(
    oturum: TestClient, db_session: Session
) -> None:
    """Bugün−8 tarihli mevcut kayıt düzenlenemez ve silinemez; kayıt değişmez."""
    item_id = add_meal(oturum, db_session, entryDate="2026-12-08").json()["id"]
    # Kayıt 8 gün önce girilmiş gibi tarihi veritabanında geriye alınır (saat sabit, T0).
    item = db_session.get_one(MealItem, item_id)
    item.entry_date = date(2026, 11, 30)
    db_session.commit()
    response = oturum.put(f"/meal-items/{item_id}", json={"quantityG": 100})
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {
        "entryDate": "7 günden eski kayıt düzenlenemez veya silinemez"
    }
    assert oturum.delete(f"/meal-items/{item_id}").status_code == 400
    db_session.expire_all()
    item = db_session.get_one(MealItem, item_id)
    assert (item.quantity_g, str(item.kcal)) == (200, "260.0")
    assert meal_item_count(db_session) == 1
