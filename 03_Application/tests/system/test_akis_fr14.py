"""Sistem akışı: program → işaret → günlük özet → yanıt – TC-S-10; FR-14, FR-15, FR-16, AC-09.1,
AC-09.2, AC-09.3, UC-05, V-12, V-38, V-40 (Test_Design §5).

Uzman 7 günlük, günde 3 maddelik program atar ve günceller; danışan programı gün gün görür,
işaretler, "Bugünü uzmanıma gönder" ile günlük özet gönderir; uzman danışanın günlük
kayıtlarını ve uyum yüzdesini görür, karta yanıt yazar.
"""

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.conftest import T0
from tests.factories import (
    CLIENT_EMAIL,
    EXPERT_EMAIL,
    add_meal,
    item_ids,
    login_as,
    program_body,
    put_program,
    room_setup,
)

pytestmark = pytest.mark.system

TODAY = T0.date()


def test_tc_s_10_uzman_7_gunluk_gunde_3(
    client: TestClient, db_session: Session, foods: None
) -> None:
    room = room_setup(db_session)
    base = f"/rooms/{room.room_id}"
    # 1. FR-14 (UC-05 1): uzman 7 günlük, günde 3 maddelik program atar.
    login_as(client, EXPERT_EMAIL)
    body = program_body(TODAY, TODAY + timedelta(days=6))
    assert put_program(client, room.room_id, body).status_code == 200
    # 2. UC-05 1a: uzman programı günceller (bugünün 3. maddesi değişir).
    body["days"][0]["items"][2] = "Akşam 20 dk esneme"
    assert put_program(client, room.room_id, body).status_code == 200
    # 3. AC-09.1: danışan programı gün gün ve güncel haliyle görür.
    login_as(client, CLIENT_EMAIL)
    program = client.get(f"{base}/program").json()["program"]
    assert [d["date"] for d in program["days"]] == [
        (TODAY + timedelta(days=n)).isoformat() for n in range(7)
    ]
    assert [i["description"] for i in program["days"][0]["items"]] == [
        "08.12 madde 1",
        "08.12 madde 2",
        "Akşam 20 dk esneme",
    ]
    # 4. FR-16: danışan bugünün maddelerini işaretler (2 Tamamlandı, 1 Atlandı → %67).
    ids = item_ids(client, room.room_id, TODAY)
    for item_id, status in zip(ids, ["COMPLETED", "COMPLETED", "SKIPPED"], strict=True):
        assert client.put(f"/program-items/{item_id}/status", json={"status": status}).is_success
    # 5. AC-09.3: öğün kaydı ve "Bugünü uzmanıma gönder".
    assert add_meal(client, db_session).status_code == 201
    card = client.post(f"{base}/daily-summary", json={"note": "Esnemeyi atladım"})
    assert card.status_code == 201
    # 6. AC-09.2: uzman danışanın bugünkü kayıtlarını ve uyum yüzdesini görür.
    login_as(client, EXPERT_EMAIL)
    logs = client.get(f"{base}/client-logs").json()
    assert (logs["inWindow"], logs["energy"]["intakeKcal"], logs["adherencePercent"]) == (
        True,
        "260.0",
        67,
    )
    assert client.get(f"{base}/program").json()["program"]["days"][0]["adherencePercent"] == 67
    # 7. AC-09.3: kart odada; uzman yanıtlar, danışan yanıtı kartın altında görür.
    reply = {"body": "Yarın esnemeyi sabaha alalım", "replyToCardId": card.json()["id"]}
    assert client.post(f"{base}/messages", json=reply).status_code == 201
    login_as(client, CLIENT_EMAIL)
    room_view = client.get(f"{base}/messages").json()
    [shown] = room_view["cards"]
    assert (shown["kcalIn"], shown["note"]) == ("260.0", "Esnemeyi atladım")
    assert [(m["body"], m["replyToCardId"]) for m in room_view["messages"]] == [
        ("Yarın esnemeyi sabaha alalım", shown["id"])
    ]
