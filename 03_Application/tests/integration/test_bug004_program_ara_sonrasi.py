"""BUG-004 (Issue #14, PR #13 notu 1) – program bitip arada boş gün kalınca yeni program: FR-14,
FR-16, UC-05 1a, V-36, V-37, V-38.

V-38 ek açıklaması: bugünden önceki günler (eski programın geçmiş günleri ve aradaki boş günler)
olduğu gibi korunur ve kilitlidir; istek yalnızca bugün ve sonrasını tanımlar ve V-37 ("her gün
1-10 madde") yalnızca istekteki günlere uygulanır. 400 yalnızca istek geçmiş bir günü değiştirmeye
çalışırsa döner ("Bugünden önceki günler değiştirilemez").

Ön koşul: abonelik 01.12.2026 başladı (bitiş 31.12.2026); T0 = 08.12.2026 10:00.
"""

from datetime import date, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.core.clock import FixedClock
from tests.conftest import T0
from tests.factories import (
    CLIENT_EMAIL,
    EXPERT_EMAIL,
    RoomSetup,
    item_ids,
    item_statuses,
    login_as,
    program_body,
    put_program,
    room_setup,
)

pytestmark = pytest.mark.integration

TODAY = T0.date()  # 08.12.2026
PAST_LOCKED = "Bugünden önceki günler değiştirilemez"


@pytest.fixture
def ended(client: TestClient, db_session: Session, fixed_clock: FixedClock) -> dict[str, Any]:
    """08.12'de 08..10 programı atanır; danışan 08 ve 10'u işaretler; saat 14.12'ye alınır
    (11, 12, 13 boş: 3 boş gün)."""
    room = room_setup(db_session)
    login_as(client, EXPERT_EMAIL)
    body = program_body(TODAY, TODAY + timedelta(days=2))
    assert put_program(client, room.room_id, body).status_code == 200
    login_as(client, CLIENT_EMAIL)
    first_day = item_ids(client, room.room_id, TODAY)
    client.put(f"/program-items/{first_day[0]}/status", json={"status": "COMPLETED"})
    client.put(f"/program-items/{first_day[1]}/status", json={"status": "SKIPPED"})
    fixed_clock.advance(timedelta(days=2))
    [first, *_] = item_ids(client, room.room_id, TODAY + timedelta(days=2))
    client.put(f"/program-items/{first}/status", json={"status": "COMPLETED"})
    fixed_clock.advance(timedelta(days=4))  # bugün 14.12
    login_as(client, EXPERT_EMAIL)
    return {"room": room, "today": TODAY + timedelta(days=6)}


def _program(client: TestClient, room: RoomSetup) -> dict[str, Any]:
    program: dict[str, Any] = client.get(f"/rooms/{room.room_id}/program").json()["program"]
    return program


def _past_days(program: dict[str, Any], today: date) -> list[dict[str, Any]]:
    return [d for d in program["days"] if d["date"] < today.isoformat()]


def test_bug004_bitmis_program_ve_uc_bos_gun_sonrasi_yeni_program_kabul(
    client: TestClient, db_session: Session, ended: dict[str, Any]
) -> None:
    """BUG-004: eski program (08..10) bitti, 11-13 boş; 14..20 yeni program → 200. Eski günlerin
    işaretleri ve uyum yüzdeleri değişmez; boş günler boş kalır."""
    room, today = ended["room"], ended["today"]
    statuses_before = item_statuses(db_session)
    past_before = _past_days(_program(client, room), today)
    response = put_program(client, room.room_id, program_body(today, today + timedelta(days=6)))
    assert response.status_code == 200, response.json()
    program = response.json()["program"]
    assert (program["startDate"], program["endDate"]) == ("2026-12-08", "2026-12-20")
    assert [d["date"] for d in program["days"]] == [
        "2026-12-08",
        "2026-12-09",
        "2026-12-10",
        *[(today + timedelta(days=i)).isoformat() for i in range(7)],
    ]
    assert _past_days(program, today) == past_before  # işaretler ve uyum aynı
    assert [d["adherencePercent"] for d in past_before] == [33, 0, 33]
    assert item_statuses(db_session)[: len(statuses_before)] == statuses_before


@pytest.mark.parametrize(
    "start",
    [
        date(2026, 12, 13),  # aradaki boş geçmiş güne (13.12) madde eklemek
        date(2026, 12, 8),  # eski başlangıçla: 08-10 aynı ama 11-13 boş günlere madde eklemek
        date(2026, 12, 7),  # eski programdan önceki geçmiş güne madde eklemek
    ],
)
def test_bug004_gecmis_gunu_degistiren_istek_400_ve_dogru_mesaj(
    client: TestClient,
    db_session: Session,
    ended: dict[str, Any],
    start: date,
) -> None:
    """V-38: 400 yalnızca istek bir geçmiş günü değiştirirse; mesaj gerçek neden; kayıt değişmez."""
    room, today = ended["room"], ended["today"]
    before = (item_statuses(db_session), _program(client, room))
    body = program_body(start, today + timedelta(days=2))
    response = put_program(client, room.room_id, body)
    assert response.status_code == 400
    assert response.json() == {
        "code": "VALIDATION_ERROR",
        "message": PAST_LOCKED,
        "fieldErrors": {"days": PAST_LOCKED},
    }
    assert (item_statuses(db_session), _program(client, room)) == before
