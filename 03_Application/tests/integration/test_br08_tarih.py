"""BR-08 uç nokta testleri – TC-I-22, TC-I-23; FR-05, FR-06, FR-07, V-08, AC-05.4
(Test_Design §2.8).

TC-I-22: öğün (``POST /meal-items``), su (``POST /water-logs``) ve egzersiz (``POST /workouts``)
uç noktaları. M3 ek testleri: 7 günden eski su ve egzersiz kaydı düzenlenemez / silinemez.
"""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import MealItem, WaterLog, Workout
from tests.factories import (
    add_meal,
    add_water,
    add_workout,
    meal_item_count,
    register,
    water_log_count,
    workout_count,
)

pytestmark = pytest.mark.integration

BUGUN_EKSI_8 = "2026-11-30"
BUGUN_ARTI_1 = "2026-12-09"


@pytest.fixture
def oturum(client: TestClient, foods: None, mets: None) -> TestClient:
    assert register(client).status_code == 201
    return client


def test_tc_i_22_ogun_su_ve_egzersiz_uc(oturum: TestClient, db_session: Session) -> None:
    """Öğün, su ve egzersiz: bugün−8 ve bugün+1 → R-400 (alan: entryDate); kayıt yok."""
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
    # Su (FR-06) ve egzersiz (FR-07): aynı kural, aynı mesaj ve alan.
    for send in (lambda d: add_water(oturum, d), lambda d: add_workout(oturum, entryDate=d)):
        response = send(BUGUN_ARTI_1)
        assert response.status_code == 400
        assert response.json()["fieldErrors"] == {"entryDate": "Gelecek tarihe kayıt girilemez"}
        response = send(BUGUN_EKSI_8)
        assert response.status_code == 400
        assert response.json()["fieldErrors"] == {
            "entryDate": "En fazla 7 gün öncesine kadar kayıt girilebilir"
        }
    assert (water_log_count(db_session), workout_count(db_session)) == (0, 0)
    for send in (lambda d: add_water(oturum, d), lambda d: add_workout(oturum, entryDate=d)):
        assert send("2026-12-08").status_code == 201
        assert send("2026-12-01").status_code == 201
    assert (water_log_count(db_session), workout_count(db_session)) == (2, 2)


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


def test_br08_yedi_gunden_eski_su_ve_egzersiz_kaydi_duzenlenemez_silinemez(
    oturum: TestClient, db_session: Session
) -> None:
    """BR-08 (V-08): bugün−8 tarihli su kaydı geri alınamaz; egzersiz düzenlenemez, silinemez;
    mevcut kayıt bugün+1'e taşınamaz."""
    water_id = add_water(oturum).json()["id"]
    workout_id = add_workout(oturum).json()["id"]
    response = oturum.put(
        f"/workouts/{workout_id}",
        json={"workoutType": "RUNNING", "durationMin": 30, "entryDate": BUGUN_ARTI_1},
    )
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {"entryDate": "Gelecek tarihe kayıt girilemez"}
    db_session.get_one(WaterLog, water_id).entry_date = date(2026, 11, 30)
    db_session.get_one(Workout, workout_id).entry_date = date(2026, 11, 30)
    db_session.commit()
    locked = {"entryDate": "7 günden eski kayıt düzenlenemez veya silinemez"}
    assert oturum.delete(f"/water-logs/{water_id}").json()["fieldErrors"] == locked
    response = oturum.put(
        f"/workouts/{workout_id}",
        json={"workoutType": "WALKING", "durationMin": 10, "entryDate": "2026-12-08"},
    )
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == locked
    assert oturum.delete(f"/workouts/{workout_id}").status_code == 400
    db_session.expire_all()
    workout = db_session.get_one(Workout, workout_id)
    assert (workout.workout_type.value, workout.duration_min, workout.burned_kcal) == (
        "RUNNING",
        30,
        280,
    )
    assert (water_log_count(db_session), workout_count(db_session)) == (1, 1)
