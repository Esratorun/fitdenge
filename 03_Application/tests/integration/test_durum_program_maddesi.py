"""Program maddesi işareti API'si – TC-I-53; FR-16, BR-08, NFR-05, SRS 6.3, V-11, V-12
(Test_Design §4.3).

``PUT /program-items/{id}/status``: yalnızca odanın danışanı işaretler (uzman ve diğerleri 403,
olmayan madde 404). Geçiş kuralları birim testlerindedir (TC-U-98..TC-U-104); burada API biçimi
(HTTP kodu, {code, message, fieldErrors}) ve kaydın değişmediği doğrulanır.
"""

from datetime import timedelta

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
    make_user,
    program_body,
    put_program,
    room_setup,
)

pytestmark = pytest.mark.integration

TODAY = T0.date()
FORBIDDEN = {"code": "FORBIDDEN", "message": "Bu işlem için yetkiniz yok.", "fieldErrors": {}}


@pytest.fixture
def room(client: TestClient, db_session: Session) -> RoomSetup:
    """T0'da bugün..bugün+1 için günde 3 maddelik program; oturum danışanda."""
    setup = room_setup(db_session)
    login_as(client, EXPERT_EMAIL)
    body = program_body(TODAY, TODAY + timedelta(days=1))
    assert put_program(client, setup.room_id, body).status_code == 200
    login_as(client, CLIENT_EMAIL)
    return setup


def _mark(client: TestClient, item_id: int, status: str):  # type: ignore[no-untyped-def]
    return client.put(f"/program-items/{item_id}/status", json={"status": status})


def test_tc_i_53_uzman_danisanin_maddesini_isaretlemeye_c(
    client: TestClient, db_session: Session, room: RoomSetup
) -> None:
    """FR-16, NFR-05: uzman danışanın maddesini işaretleyemez → 403; durum değişmez."""
    [item_id, *_] = item_ids(client, room.room_id, TODAY)
    login_as(client, EXPERT_EMAIL)
    before = item_statuses(db_session)
    response = _mark(client, item_id, "COMPLETED")
    assert (response.status_code, response.json()) == (403, FORBIDDEN)
    assert item_statuses(db_session) == before


def test_fr16_danisan_isaretler_ve_gunun_uyum_yuzdesi_doner(
    client: TestClient, room: RoomSetup
) -> None:
    """FR-16, V-12: işaret sonrası günün uyum yüzdesi döner (1/3 → %33, 2/3 → %67)."""
    ids = item_ids(client, room.room_id, TODAY)
    first = _mark(client, ids[0], "COMPLETED")
    assert first.status_code == 200
    body = first.json()
    assert (body["item"]["status"], body["date"], body["adherencePercent"]) == (
        "COMPLETED",
        "2026-12-08",
        33,
    )
    assert body["item"]["statusUpdatedAt"] == "2026-12-08T10:00:00+03:00"
    assert _mark(client, ids[1], "SKIPPED").json()["adherencePercent"] == 33
    assert _mark(client, ids[1], "COMPLETED").json()["adherencePercent"] == 67


def test_v11_bekliyor_durumuna_geri_alma_409(
    client: TestClient, db_session: Session, room: RoomSetup
) -> None:
    [item_id, *_] = item_ids(client, room.room_id, TODAY)
    _mark(client, item_id, "COMPLETED")
    before = item_statuses(db_session)
    response = _mark(client, item_id, "PENDING")
    assert (response.status_code, response.json()) == (
        409,
        {
            "code": "ITEM_STATUS_INVALID",
            "message": "Madde Bekliyor durumuna geri alınamaz",
            "fieldErrors": {},
        },
    )
    assert item_statuses(db_session) == before


def test_br08_gelecek_gun_ve_7_gunden_eski_madde_400(
    client: TestClient, db_session: Session, room: RoomSetup, fixed_clock: FixedClock
) -> None:
    """BR-08: yarının maddesi 400 (AC-05.4 mesajı); 8 gün sonra bugünün maddesi 400."""
    [tomorrow, *_] = item_ids(client, room.room_id, TODAY + timedelta(days=1))
    [today_item, *_] = item_ids(client, room.room_id, TODAY)
    future = _mark(client, tomorrow, "COMPLETED")
    assert (future.status_code, future.json()["fieldErrors"]) == (
        400,
        {"status": "Gelecek tarihe kayıt girilemez"},
    )
    fixed_clock.advance(timedelta(days=7))  # bugün−7: hâlâ işaretlenir
    assert _mark(client, today_item, "SKIPPED").status_code == 200
    fixed_clock.advance(timedelta(days=1))  # bugün−8
    before = item_statuses(db_session)
    old = _mark(client, today_item, "COMPLETED")
    assert (old.status_code, old.json()["message"]) == (
        400,
        "7 günden eski kayıt düzenlenemez veya silinemez",
    )
    assert item_statuses(db_session) == before


def test_fr16_odanin_tarafi_olmayan_403_olmayan_madde_404(
    client: TestClient, db_session: Session, room: RoomSetup
) -> None:
    [item_id, *_] = item_ids(client, room.room_id, TODAY)
    make_user(db_session, "yabanci@ornek.com")
    login_as(client, "yabanci@ornek.com")
    assert _mark(client, item_id, "COMPLETED").status_code == 403
    assert _mark(client, 9999, "COMPLETED").status_code == 404


@pytest.mark.parametrize("status", ["DONE", "", None])
def test_fr16_gecersiz_durum_degeri_400(
    client: TestClient, db_session: Session, room: RoomSetup, status: str | None
) -> None:
    [item_id, *_] = item_ids(client, room.room_id, TODAY)
    before = item_statuses(db_session)
    response = _mark(client, item_id, status)  # type: ignore[arg-type]
    assert response.status_code == 400
    assert "status" in response.json()["fieldErrors"]
    assert item_statuses(db_session) == before
