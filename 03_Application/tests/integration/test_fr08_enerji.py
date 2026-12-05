"""FR-08 enerji dengesi – AC-05.2, BR-12, V-23, UC-02 adım 6, 6a (SRS 5.2 /energy-balance)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import add_meal, add_workout, register

pytestmark = pytest.mark.integration


@pytest.fixture
def oturum(client: TestClient, foods: None, mets: None) -> TestClient:
    assert register(client).status_code == 201
    return client


def test_ac05_2_alinan_1800_yakilan_280_net_1520(oturum: TestClient, db_session: Session) -> None:
    """AC-05.2: Tavuk döner 900 g (1800.0 kcal) ve 30 dk koşu (280) → net 1520.0."""
    assert add_meal(oturum, db_session, "Tavuk döner", quantityG=900).status_code == 201
    assert add_workout(oturum).status_code == 201
    balance = oturum.get("/energy-balance").json()
    assert {k: balance[k] for k in ("date", "intakeKcal", "burnedKcal", "netKcal")} == {
        "date": "2026-12-08",
        "intakeKcal": "1800.0",
        "burnedKcal": 280,
        "netKcal": "1520.0",
    }


def test_v23_son_7_gun_tarih_secici_dun_iken_bile_bugunu_kapsar(
    oturum: TestClient, db_session: Session
) -> None:
    """V-23: tarih seçici dün (07.12) iken liste yine bugün−6 … bugün (02.12–08.12) olur;
    seçilen günün değerleri yalnızca üst alandadır."""
    add_meal(oturum, db_session, entryDate="2026-12-08")  # bugün 260.0
    add_workout(oturum, entryDate="2026-12-07", burnedKcal=300)  # dün
    add_workout(oturum, entryDate="2026-12-01")  # bugün−7: listede yok
    balance = oturum.get("/energy-balance", params={"date": "2026-12-07"}).json()
    assert (balance["date"], balance["intakeKcal"], balance["netKcal"]) == (
        "2026-12-07",
        "0.0",
        "-300.0",
    )
    days = balance["lastDays"]
    assert [d["date"] for d in days] == [f"2026-12-0{n}" for n in range(8, 1, -1)]
    assert days[0] == {
        "date": "2026-12-08",
        "intakeKcal": "260.0",
        "burnedKcal": 0,
        "netKcal": "260.0",
    }
    assert days[1]["netKcal"] == "-300.0"
    assert all(d["burnedKcal"] == 0 for d in days[2:])
    # Seçili gün listenin dışında (bugün−7) olsa da liste aynıdır.
    other = oturum.get("/energy-balance", params={"date": "2026-12-01"}).json()
    assert other["lastDays"] == days
    assert other["burnedKcal"] == 280
