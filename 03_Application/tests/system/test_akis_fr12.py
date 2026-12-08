"""Sistem akışları: abone olma → oda → Danışanlarım → mesaj; iptal → salt okunur oda – TC-S-09,
TC-S-11; FR-12, FR-13, BR-05, BR-06, UI-02, AC-08.1, AC-10.2, UC-04 adım 1-7, V-02, V-31,
V-35, V-41 (Test_Design §5).

M6: TC-S-09'da iki taraf odada mesajlaşır (zaman sırası); TC-S-11'de iptal sonrası odaya mesaj
gönderilmez (409, V-41).
"""

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.conftest import T0
from tests.factories import (
    EXPERT_EMAIL,
    add_subscription,
    approved_expert,
    fill_clients,
    login,
    make_user,
    register,
    subscribe,
)

pytestmark = pytest.mark.system


def test_tc_s_09_kullanici_diyetisyene_abone_olur_odaya(
    client: TestClient, db_session: Session
) -> None:
    expert = approved_expert(db_session, full_name="Ayla Diyetisyen")
    fill_clients(db_session, expert, 12)
    # 1. UC-04 adım 1-3: kullanıcı listeden uzmanı seçer, profili görür.
    assert register(client).status_code == 201
    assert [e["id"] for e in client.get("/experts").json()["experts"]] == [expert.id]
    profile = client.get(f"/experts/{expert.id}").json()
    assert (profile["monthlyFee"], profile["activeClients"]) == ("750.00", 12)
    # 2. UC-04 adım 4-6: simüle ödeme onayı → ACTIVE, bitiş başlangıç + 30 gün (AC-08.1, V-02).
    created = subscribe(client, expert.id)
    assert created.status_code == 201
    body = created.json()
    assert body["status"] == "ACTIVE"
    assert (body["startedAt"], body["endsAt"]) == (
        "2026-12-08T10:00:00+03:00",
        "2027-01-07T10:00:00+03:00",
    )
    # 3. UC-04 adım 7: odaya yönlendirme; oda açık (V-31).
    assert client.get(f"/oda/{body['roomId']}").status_code == 200
    room = client.get(f"/rooms/{body['roomId']}").json()
    assert (room["subscription"]["id"], room["subscription"]["readOnly"]) == (body["id"], False)
    assert client.get("/me/subscriptions").json()["subscriptions"][0]["id"] == body["id"]
    # 4. Uzman "Danışanlarım"da danışanı ve odasını görür; kontenjan 13/20.
    client.cookies.clear()
    assert login(client, EXPERT_EMAIL).status_code == 200
    clients = client.get("/experts/me/clients").json()["clients"]
    assert len(clients) == 13
    mine = [c for c in clients if c["fullName"] == "Ayşe Deneme"]
    assert [c["roomId"] for c in mine] == [body["roomId"]]
    assert client.get(f"/rooms/{body['roomId']}").status_code == 200
    # 5. FR-13: iki taraf mesajlaşır; mesajlar zaman sırasında.
    messages = f"/rooms/{body['roomId']}/messages"
    assert client.post(messages, json={"body": "Hoş geldiniz"}).status_code == 201
    client.cookies.clear()
    assert login(client, "ayse@ornek.com").status_code == 200
    assert client.post(messages, json={"body": "Teşekkürler"}).status_code == 201
    listed = client.get(messages).json()["messages"]
    assert [(m["sender"]["fullName"], m["body"]) for m in listed] == [
        ("Ayla Diyetisyen", "Hoş geldiniz"),
        ("Ayşe Deneme", "Teşekkürler"),
    ]


def test_tc_s_11_abonelik_5_gun_once_basladi(client: TestClient, db_session: Session) -> None:
    expert = approved_expert(db_session)
    user = make_user(db_session, "ayse@ornek.com")
    subscription = add_subscription(db_session, user, expert, started_at=T0 - timedelta(days=5))
    assert login(client, "ayse@ornek.com").status_code == 200
    # 1. İptal: 72 saat geçtiği için iade 0 (AC-10.2, BR-06).
    cancelled = client.post(f"/subscriptions/{subscription.id}/cancel")
    assert cancelled.status_code == 200
    body = cancelled.json()
    assert (body["status"], body["refundAmount"], body["readOnly"]) == ("CANCELLED", "0.00", True)
    assert body["cancelledAt"] == "2026-12-08T10:00:00+03:00"
    # 2. Oda salt okunur (BR-05, V-31); uzman da aynı durumu görür.
    room = client.get(f"/rooms/{body['roomId']}").json()
    assert room["notice"] == "Abonelik iptal edildi; oda salt okunur."
    client.cookies.clear()
    assert login(client, EXPERT_EMAIL).status_code == 200
    assert client.get(f"/rooms/{body['roomId']}").json()["subscription"]["readOnly"] is True
    assert client.get("/experts/me/clients").json()["clients"] == []
    # 3. Odaya mesaj gönderilmez (BR-05, V-41); oda okunabilir kalır.
    for email in (EXPERT_EMAIL, "ayse@ornek.com"):
        client.cookies.clear()
        assert login(client, email).status_code == 200
        response = client.post(f"/rooms/{body['roomId']}/messages", json={"body": "Merhaba"})
        assert response.status_code == 409
        assert response.json()["message"] == "Abonelik iptal edildi; oda salt okunur."
    assert client.get(f"/rooms/{body['roomId']}/messages").json()["messages"] == []
