"""FR-06 su takibi uç noktaları – AC-04.1, AC-04.2, AC-04.3, NFR-05, V-12, V-22
(Test_Design §2.4; SRS 5.2 /water-goal, /water-logs).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import add_water, make_user, register, water_log_count

pytestmark = pytest.mark.integration


@pytest.fixture
def oturum(client: TestClient) -> TestClient:
    assert register(client).status_code == 201
    return client


def test_ac04_3_hedef_499_kaydedilmez(oturum: TestClient) -> None:
    """AC-04.3: 499 → 400, mesaj alan yanında; hedef kaydedilmez."""
    response = oturum.put("/water-goal", json={"dailyGoalMl": 499})
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {
        "dailyGoalMl": "Su hedefi 500-5000 ml arasında olmalı"
    }
    assert oturum.get("/water-goal").json() == {"dailyGoalMl": None, "glassSizeMl": 250}


def test_ac04_1_ac04_2_dokunus_ve_geri_al(oturum: TestClient, db_session: Session) -> None:
    """AC-04.1: 1250 ml + bir dokunuş → 1500 ml, %75; AC-04.2: Geri Al → 1250 ml."""
    goal = oturum.put("/water-goal", json={"dailyGoalMl": 2000, "glassSizeMl": 250})
    assert goal.json() == {"dailyGoalMl": 2000, "glassSizeMl": 250}
    for _ in range(5):
        assert add_water(oturum).status_code == 201
    log = add_water(oturum).json()
    assert log == {"id": log["id"], "entryDate": "2026-12-08", "amountMl": 250}
    day = oturum.get("/water-logs").json()
    assert (day["consumedMl"], day["progressPercent"], day["dailyGoalMl"]) == (1500, 75, 2000)
    assert oturum.get(f"/water-logs/{log['id']}").json() == log
    assert oturum.delete(f"/water-logs/{log['id']}").status_code == 204
    day = oturum.get("/water-logs", params={"date": "2026-12-08"}).json()
    assert (day["consumedMl"], day["progressPercent"]) == (1250, 63)
    assert water_log_count(db_session) == 5


def test_v22_hedef_yokken_dokunus_kaydedilir_yuzde_gosterilmez(oturum: TestClient) -> None:
    """V-22: hedef belirlenmemişken dokunuş kaydedilir; yüzde hesaplanmaz (boş)."""
    assert add_water(oturum).status_code == 201
    day = oturum.get("/water-logs").json()
    assert (day["dailyGoalMl"], day["consumedMl"], day["progressPercent"]) == (None, 250, None)


def test_fr06_bardak_degisince_gecmis_kayit_degismez(oturum: TestClient) -> None:
    """Kayıt miktarı kayıtla saklanır: bardak 500 yapılınca önceki 250 ml kayıt aynı kalır."""
    oturum.put("/water-goal", json={"dailyGoalMl": 2000})
    add_water(oturum)
    oturum.put("/water-goal", json={"dailyGoalMl": 2000, "glassSizeMl": 500})
    add_water(oturum)
    day = oturum.get("/water-logs").json()
    assert [log["amountMl"] for log in day["logs"]] == [250, 500]
    assert (day["consumedMl"], day["progressPercent"]) == (750, 38)


def test_fr06_olmayan_kayit_404_baska_rol_403(
    oturum: TestClient, client: TestClient, db_session: Session
) -> None:
    """Olmayan kayıt 404; su takibi yalnızca Kullanıcı rolüne açıktır (NFR-05)."""
    assert oturum.get("/water-logs/999").status_code == 404
    assert oturum.delete("/water-logs/999").status_code == 404
    from fitdenge.models import UserRole
    from tests.factories import login

    make_user(db_session, "uzman@ornek.com", role=UserRole.DIETITIAN)
    client.post("/auth/logout")
    assert login(client, "uzman@ornek.com").status_code == 200
    assert client.get("/water-goal").status_code == 403
    assert add_water(client).status_code == 403
