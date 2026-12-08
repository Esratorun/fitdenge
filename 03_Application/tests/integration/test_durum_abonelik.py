"""Abonelik durum geçişleri – FR-12, FR-13, FR-14, BR-05, BR-06, AC-09.4, AC-10.1, AC-10.3,
SRS 6.3, V-02, V-11, V-30, V-41 (Test_Design §4.1).

ACTIVE → CANCELLED (danışan iptali) veya ACTIVE → EXPIRED (bitiş anı). CANCELLED ve EXPIRED son
durumdur: iptal 409 ve kayıtlar değişmez; yeniden abone olmak yeni kayıt oluşturur.
"""

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.core.clock import FixedClock
from fitdenge.models import SubscriptionStatus
from tests.conftest import T0
from tests.factories import (
    CLIENT_EMAIL,
    EXPERT_EMAIL,
    approved_expert,
    item_statuses,
    login_as,
    login_client,
    program_body,
    put_program,
    room_rows,
    subscribe,
    subscription_rows,
)

pytestmark = pytest.mark.integration


@pytest.fixture
def active(client: TestClient, db_session: Session) -> dict:  # type: ignore[type-arg]
    """T0'da danışanın diyetisyene ACTIVE aboneliği (750 TL)."""
    expert = approved_expert(db_session)
    login_client(client, db_session)
    response = subscribe(client, expert.id)
    assert response.status_code == 201
    return response.json()


def _snapshot(db: Session) -> list[tuple]:  # type: ignore[type-arg]
    return [(s.status, s.cancelled_at, s.refund_amount, s.ends_at) for s in subscription_rows(db)]


def test_tc_i_42_active_abonelik_iptal_edilir_s(
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """AC-10.1: S + 48 saat → CANCELLED, %100 iade kaydı; oda salt okunur: readOnly ve odaya
    mesaj yazma denemesi 409, mesaj oluşmaz (BR-05, V-41)."""
    fixed_clock.advance(timedelta(hours=48))
    response = client.post(f"/subscriptions/{active['id']}/cancel")
    assert response.status_code == 200
    body = response.json()
    assert (body["status"], body["refundAmount"], body["readOnly"]) == ("CANCELLED", "750.00", True)
    assert body["cancelledAt"] == "2026-12-10T10:00:00+03:00"
    room = client.get(f"/rooms/{active['roomId']}").json()
    assert room["subscription"]["readOnly"] is True
    assert room["notice"] == "Abonelik iptal edildi; oda salt okunur."
    write = client.post(f"/rooms/{active['roomId']}/messages", json={"body": "Merhaba"})
    assert write.status_code == 409
    assert write.json() == {
        "code": "ROOM_READ_ONLY",
        "message": "Abonelik iptal edildi; oda salt okunur.",
        "fieldErrors": {},
    }
    assert room_rows(db_session)["messages"] == 0


def test_tc_i_46_expired_aboneligin_odasina_mesaj_ve(
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """BR-05, AC-09.4, V-11, V-41: EXPIRED odaya mesaj ve günlük özet gönderilmez (409); "Abonelik
    sona erdi" uyarısı; kayıt oluşmaz."""
    fixed_clock.advance(timedelta(days=30))
    expected = {
        "code": "ROOM_READ_ONLY",
        "message": "Abonelik sona erdi; oda salt okunur.",
        "fieldErrors": {},
    }
    room_id = active["roomId"]
    for response in (
        client.post(f"/rooms/{room_id}/messages", json={"body": "Merhaba"}),
        client.post(f"/rooms/{room_id}/daily-summary", json={"note": "Bugün iyiydi"}),
    ):
        assert (response.status_code, response.json()) == (409, expected)
    assert room_rows(db_session) == {"messages": 0, "cards": 0, "programs": 0, "items": 0}
    assert client.get(f"/rooms/{room_id}").json()["notice"] == expected["message"]
    [row] = subscription_rows(db_session)
    assert row.status == SubscriptionStatus.EXPIRED


def test_tc_i_47_cancelled_aboneligin_odasinda_uzman_prog(
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """BR-05, FR-14, V-11, V-41: CANCELLED odada uzman program atayamaz / güncelleyemez (409);
    program değişmez."""
    room_id = active["roomId"]
    login_as(client, EXPERT_EMAIL)
    assert put_program(client, room_id, program_body(T0.date(), T0.date())).status_code == 200
    login_as(client, CLIENT_EMAIL)
    fixed_clock.advance(timedelta(hours=1))
    assert client.post(f"/subscriptions/{active['id']}/cancel").status_code == 200
    login_as(client, EXPERT_EMAIL)
    before = (room_rows(db_session), item_statuses(db_session))
    day = T0.date()
    for body in (program_body(day, day, 1), program_body(day, day + timedelta(days=3))):
        response = put_program(client, room_id, body)
        assert response.status_code == 409
        assert response.json()["code"] == "ROOM_READ_ONLY"
        assert response.json()["message"] == "Abonelik iptal edildi; oda salt okunur."
    assert (room_rows(db_session), item_statuses(db_session)) == before
    program = client.get(f"/rooms/{room_id}/program").json()["program"]
    assert [i["description"] for i in program["days"][0]["items"]] == [
        "08.12 madde 1",
        "08.12 madde 2",
        "08.12 madde 3",
    ]


def test_ac102_bes_gun_sonra_iptal_iade_sifir(
    client: TestClient,
    fixed_clock: FixedClock,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """AC-10.2: 5 gün sonra iptal → CANCELLED, iade 0."""
    fixed_clock.advance(timedelta(days=5))
    body = client.post(f"/subscriptions/{active['id']}/cancel").json()
    assert (body["status"], body["refundAmount"]) == ("CANCELLED", "0.00")


def test_tc_i_43_cancelled_aboneligi_tekrar_iptal(
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """AC-10.3, V-11: ikinci iptal 409; durum ve iade değişmez."""
    fixed_clock.advance(timedelta(hours=1))
    assert client.post(f"/subscriptions/{active['id']}/cancel").status_code == 200
    before = _snapshot(db_session)
    fixed_clock.advance(timedelta(days=4))  # iade oranı değişecek bir an
    response = client.post(f"/subscriptions/{active['id']}/cancel")
    assert response.status_code == 409
    assert response.json() == {
        "code": "SUBSCRIPTION_NOT_ACTIVE",
        "message": "Bu abonelik zaten iptal edilmiş veya sona ermiş",
        "fieldErrors": {},
    }
    assert _snapshot(db_session) == before


def test_tc_i_44_expired_aboneligi_iptal(
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """BR-05, V-02, V-30: bitiş anında iptal isteği önce süre dolumunu uygular → 409; kayıt
    EXPIRED kalır, iade yazılmaz."""
    fixed_clock.advance(timedelta(days=30))
    response = client.post(f"/subscriptions/{active['id']}/cancel")
    assert response.status_code == 409
    [row] = subscription_rows(db_session)
    assert (row.status, row.cancelled_at, row.refund_amount) == (
        SubscriptionStatus.EXPIRED,
        None,
        None,
    )
    before = _snapshot(db_session)
    assert client.post(f"/subscriptions/{active['id']}/cancel").status_code == 409
    assert _snapshot(db_session) == before


def test_v02_bitisten_bir_saniye_once_iptal_edilebilir(
    client: TestClient,
    fixed_clock: FixedClock,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """V-02: bitiş − 1 sn hâlâ ACTIVE; iptal %0 iadeyle yapılır."""
    fixed_clock.advance(timedelta(days=30) - timedelta(seconds=1))
    body = client.post(f"/subscriptions/{active['id']}/cancel").json()
    assert (body["status"], body["refundAmount"]) == ("CANCELLED", "0.00")


def test_tc_i_45_cancelled_sonrasi_ayni_uzmana_yeniden(
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """SRS 6.3: yeniden abone olmak yeni kayıt oluşturur; eski kayıt CANCELLED kalır."""
    fixed_clock.advance(timedelta(hours=2))
    assert client.post(f"/subscriptions/{active['id']}/cancel").status_code == 200
    response = subscribe(client, active["expert"]["id"])
    assert response.status_code == 201
    assert response.json()["id"] != active["id"]
    assert response.json()["roomId"] != active["roomId"]
    rows = subscription_rows(db_session)
    assert [r.status for r in rows] == [SubscriptionStatus.CANCELLED, SubscriptionStatus.ACTIVE]
    assert rows[1].started_at == T0 + timedelta(hours=2)


def test_iptal_sahibi_olmayan_danisan_403_olmayan_404(
    client: TestClient,
    db_session: Session,
    active: dict,  # type: ignore[type-arg]
) -> None:
    """NFR-05: başkasının aboneliğini iptal 403; olmayan abonelik 404; kayıt değişmez."""
    before = _snapshot(db_session)
    login_client(client, db_session, "baska@ornek.com")
    assert client.post(f"/subscriptions/{active['id']}/cancel").status_code == 403
    assert client.post("/subscriptions/9999/cancel").status_code == 404
    assert _snapshot(db_session) == before
