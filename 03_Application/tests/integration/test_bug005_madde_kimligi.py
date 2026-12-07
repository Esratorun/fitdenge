"""BUG-005 (Issue #15, PR #13 notu 2) – program güncellenince eski sayfadan işaret başka maddeyi
değiştiriyordu: FR-14, FR-16, UC-05 1a, V-38.

Kural (V-38 ek açıklaması): güncellemede eşleşen maddeler (aynı gün + aynı metin) yerinde kalır,
kimlikleri değişmez; yeni maddeler yeni kimlik alır; kaldırılan maddenin kimliği hiçbir zaman başka
bir maddeye geçmez (``program_items`` AUTOINCREMENT, migration 0005). Silinmiş maddeyi işaretleme
isteği 404 "Program maddesi bulunamadı" döner ve hiçbir maddeyi değiştirmez; gün içi sıra istekteki
sıradır.

Ön koşul: abonelik 01.12.2026 başladı; T0 = 08.12.2026 10:00 (bugün).
"""

from datetime import timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from seed.oda_demo import PROGRAM_ITEMS
from tests.conftest import T0
from tests.factories import (
    CLIENT_EMAIL,
    EXPERT_EMAIL,
    RoomSetup,
    item_statuses,
    login_as,
    put_program,
    room_setup,
)

pytestmark = pytest.mark.integration

TODAY = T0.date()
BREAKFAST, LUNCH, WATER = PROGRAM_ITEMS  # seed --demo metinleri (Hülya'nın tarayıcı denemesi)


@pytest.fixture
def room(db_session: Session) -> RoomSetup:
    return room_setup(db_session)


def _body(days: dict[int, list[str]]) -> dict[str, Any]:
    dates = [TODAY + timedelta(days=offset) for offset in sorted(days)]
    return {
        "startDate": dates[0].isoformat(),
        "endDate": dates[-1].isoformat(),
        "days": [{"date": d.isoformat(), "items": days[(d - TODAY).days]} for d in dates],
    }


def _today_items(client: TestClient, room_id: int) -> list[dict[str, Any]]:
    program = client.get(f"/rooms/{room_id}/program").json()["program"]
    [day] = [d for d in program["days"] if d["date"] == TODAY.isoformat()]
    items: list[dict[str, Any]] = day["items"]
    return items


def _mark(client: TestClient, item_id: int, status: str = "COMPLETED") -> Any:
    return client.put(f"/program-items/{item_id}/status", json={"status": status})


def test_bug005_tarayici_senaryosu_eski_sayfadan_isaret_dogru_maddeyi_degistirir(
    client: TestClient, db_session: Session, room: RoomSetup
) -> None:
    """Hülya'nın senaryosu: 3 günlük program, bugünün ilk maddesi Tamamlandı. Uzman bugünün ilk
    maddesini kaldırır; danışan sayfayı yenilemeden "Öğlen sebze yemeği ve yoğurt" → Tamamlandı.
    Öğlen işaretlenmeli, "Gün içinde 2 L su" Bekliyor kalmalı."""
    login_as(client, EXPERT_EMAIL)
    full = list(PROGRAM_ITEMS)
    assert put_program(client, room.room_id, _body({0: full, 1: full, 2: full})).status_code == 200
    login_as(client, CLIENT_EMAIL)
    stale = {i["description"]: i["id"] for i in _today_items(client, room.room_id)}  # eski sayfa
    assert _mark(client, stale[BREAKFAST]).status_code == 200
    login_as(client, EXPERT_EMAIL)
    rest = [LUNCH, WATER]
    assert put_program(client, room.room_id, _body({0: rest, 1: full, 2: full})).status_code == 200
    login_as(client, CLIENT_EMAIL)
    response = _mark(client, stale[LUNCH])  # eski sayfadaki "Öğlen" düğmesi
    assert response.status_code == 200
    assert response.json()["item"]["description"] == LUNCH
    assert [(i["description"], i["status"]) for i in _today_items(client, room.room_id)] == [
        (LUNCH, "COMPLETED"),
        (WATER, "PENDING"),
    ]
    assert _mark(client, stale[WATER], "SKIPPED").json()["item"]["description"] == WATER


def test_bug005_kaldirilan_maddeyi_isaretleme_404_ve_hicbir_madde_degismez(
    client: TestClient, db_session: Session, room: RoomSetup
) -> None:
    """Silinmiş maddenin kimliğiyle işaret: 404 ``NOT_FOUND`` "Program maddesi bulunamadı"; kimlik
    sonraki güncellemede eklenen maddeye geçmez (kaldırılan madde en büyük kimlikli olsa bile:
    önce "c" kaldırılır, ayrı bir güncellemede "d" eklenir)."""
    login_as(client, EXPERT_EMAIL)
    assert put_program(client, room.room_id, _body({0: ["a", "b", "c"]})).status_code == 200
    login_as(client, CLIENT_EMAIL)
    old = {i["description"]: i["id"] for i in _today_items(client, room.room_id)}
    login_as(client, EXPERT_EMAIL)
    assert put_program(client, room.room_id, _body({0: ["a", "b"]})).status_code == 200
    assert put_program(client, room.room_id, _body({0: ["a", "b", "d"]})).status_code == 200
    login_as(client, CLIENT_EMAIL)
    new = {i["description"]: i["id"] for i in _today_items(client, room.room_id)}
    assert (new["a"], new["b"]) == (old["a"], old["b"])  # eşleşen maddeler yerinde
    assert new["d"] not in old.values()  # yeni madde yeni kimlik; "c"nin kimliği kullanılmaz
    before = item_statuses(db_session)
    response = _mark(client, old["c"])
    assert response.status_code == 404
    assert response.json() == {
        "code": "NOT_FOUND",
        "message": "Program maddesi bulunamadı",
        "fieldErrors": {},
    }
    assert item_statuses(db_session) == before


def test_bug005_gun_ici_sira_istekteki_sira_ve_isaretler_tasinir(
    client: TestClient, room: RoomSetup
) -> None:
    """V-38: [A, B, C] → [A, X, B]: A ve B kimliğini ve işaretini korur, X yeni (Bekliyor), C
    silinir; gösterim sırası istekteki sıradır."""
    login_as(client, EXPERT_EMAIL)
    assert put_program(client, room.room_id, _body({0: ["A", "B", "C"]})).status_code == 200
    login_as(client, CLIENT_EMAIL)
    old = {i["description"]: i["id"] for i in _today_items(client, room.room_id)}
    _mark(client, old["B"], "SKIPPED")
    login_as(client, EXPERT_EMAIL)
    assert put_program(client, room.room_id, _body({0: ["A", "X", "B"]})).status_code == 200
    items = _today_items(client, room.room_id)
    assert [(i["description"], i["status"]) for i in items] == [
        ("A", "PENDING"),
        ("X", "PENDING"),
        ("B", "SKIPPED"),
    ]
    assert (items[0]["id"], items[2]["id"]) == (old["A"], old["B"])
    assert items[1]["id"] > max(old.values())
