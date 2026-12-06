"""BR-04 kontenjan sınırı – FR-11, FR-12, AC-08.2, V-33 (Test_Design §2.6).

BVA: 18 → 19. danışan, 19 → 20. danışan (kontenjan dolu görünür), 20 → 21. deneme 409.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import (
    active_total,
    approved_expert,
    fill_clients,
    login_client,
    subscribe,
)

pytestmark = pytest.mark.integration


def _card(client: TestClient, expert_id: int) -> dict:  # type: ignore[type-arg]
    return client.get(f"/experts/{expert_id}").json()


def test_tc_i_19_uzmanin_18_aktif_danisani_var(client: TestClient, db_session: Session) -> None:
    expert = approved_expert(db_session)
    fill_clients(db_session, expert, 18)
    login_client(client, db_session)
    response = subscribe(client, expert.id)
    assert response.status_code == 201 and response.json()["status"] == "ACTIVE"
    assert active_total(db_session, expert) == 19
    card = _card(client, expert.id)
    assert (card["activeClients"], card["isFull"]) == (19, False)


def test_tc_i_20_uzmanin_19_aktif_danisani_var(client: TestClient, db_session: Session) -> None:
    """20. danışan kabul edilir; ardından liste ve profil "kontenjan dolu" gösterir (V-33)."""
    expert = approved_expert(db_session)
    fill_clients(db_session, expert, 19)
    login_client(client, db_session)
    assert _card(client, expert.id)["isFull"] is False
    response = subscribe(client, expert.id)
    assert response.status_code == 201 and response.json()["status"] == "ACTIVE"
    card = _card(client, expert.id)
    assert (card["activeClients"], card["capacity"], card["isFull"]) == (20, 20, True)
    listed = client.get("/experts").json()["experts"]
    assert [e["isFull"] for e in listed] == [True]


def test_tc_i_21_uzmanin_20_aktif_danisani_var(client: TestClient, db_session: Session) -> None:
    """AC-08.2: 21. deneme 409 "Kontenjan dolu"; aktif sayı 20 kalır."""
    expert = approved_expert(db_session)
    fill_clients(db_session, expert, 20)
    login_client(client, db_session)
    response = subscribe(client, expert.id)
    assert response.status_code == 409
    assert response.json()["message"] == "Kontenjan dolu"
    assert active_total(db_session, expert) == 20
