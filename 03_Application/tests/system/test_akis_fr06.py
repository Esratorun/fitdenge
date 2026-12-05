"""Sistem akışı: su hedefi → dokunuşlar → Geri Al – TC-S-06; FR-06, AC-04.1, AC-04.2, V-12
(Test_Design §5).
"""

import pytest
from fastapi.testclient import TestClient

from tests.factories import add_water, register

pytestmark = pytest.mark.system


def test_tc_s_06_su_hedefi_2000_bardak_250(client: TestClient) -> None:
    assert register(client).status_code == 201
    # 1. Hedef ve bardak ayarlanır.
    goal = client.put("/water-goal", json={"dailyGoalMl": 2000, "glassSizeMl": 250})
    assert goal.json() == {"dailyGoalMl": 2000, "glassSizeMl": 250}
    # 2. Beş dokunuş: 1250 ml, 62.5 → %63 (half-up).
    for _ in range(5):
        add_water(client)
    day = client.get("/water-logs").json()
    assert (day["consumedMl"], day["progressPercent"]) == (1250, 63)
    # 3. AC-04.1: bir dokunuş daha → 1500 ml, %75.
    last = add_water(client).json()
    day = client.get("/water-logs").json()
    assert (day["consumedMl"], day["progressPercent"]) == (1500, 75)
    assert day["logs"][-1]["id"] == last["id"]
    # 4. AC-04.2: Geri Al günün son kaydını siler → 1250 ml, %63.
    assert client.delete(f"/water-logs/{last['id']}").status_code == 204
    day = client.get("/water-logs").json()
    assert (day["consumedMl"], day["progressPercent"], len(day["logs"])) == (1250, 63, 5)
