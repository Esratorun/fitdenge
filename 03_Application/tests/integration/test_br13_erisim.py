"""Uzmanın danışan kayıtlarına erişimi – TC-I-37..TC-I-41; BR-13, FR-15, NFR-05, AC-09.2,
AC-09.4, AC-09.5, UC-05 6a/6b, RR-06, V-08, V-41 (Test_Design §3.4 karar tablosu R1..R5).

Ön koşul: abonelik başlangıcı S = 01.12.2026 10:00; T0 = 08.12.2026 10:00. Kayıtlar
``GET /rooms/{id}/client-logs?date=`` ile, yalnızca odanın uzmanına, yalnızca ACTIVE abonelikte
ve S − 7 gün (24.11.2026) ile bugün arasındaki günler için döner. Kayıtlar salt okunurdur:
uzmanın danışan kaydını değiştirme/silme denemesi 403 (NFR-05).
"""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import MealItem, MealType, User, WaterLog
from tests.conftest import T0
from tests.factories import (
    CLIENT_EMAIL,
    EXPERT_EMAIL,
    approved_expert,
    food_id,
    login_as,
    make_user,
    meal_item_count,
    room_setup,
)

pytestmark = pytest.mark.integration

FORBIDDEN = {"code": "FORBIDDEN", "message": "Bu işlem için yetkiniz yok.", "fieldErrors": {}}
CLOSED = {
    "code": "CLIENT_LOGS_CLOSED",
    "message": "Abonelik aktif değil; danışan kayıtları görüntülenemez",
    "fieldErrors": {},
}
WINDOW_FIRST = date(2026, 11, 24)  # S − 7 gün
OUTSIDE = date(2026, 11, 23)  # S − 8 gün


def _meal(db: Session, user: User, day: date, grams: int = 200) -> MealItem:
    """Danışan kaydı doğrudan veritabanına (BR-08 penceresi dışındaki geçmiş günler için)."""
    item = MealItem(
        user_id=user.id,
        food_id=food_id(db, "Pirinç pilavı"),
        meal_type=MealType.LUNCH,
        entry_date=day,
        quantity_g=grams,
        kcal=Decimal("260.0"),
        protein_g=Decimal("4.6"),
        carb_g=Decimal("56.0"),
        fat_g=Decimal("0.6"),
        created_at=T0,
    )
    db.add(item)
    db.add(WaterLog(user_id=user.id, entry_date=day, amount_ml=250, created_at=T0))
    db.commit()
    return item


def _logs(client: TestClient, room_id: int, day: date):  # type: ignore[no-untyped-def]
    return client.get(f"/rooms/{room_id}/client-logs", params={"date": day.isoformat()})


def test_tc_i_37_r1_uzman_danisani_olmayan_kullanicinin(
    client: TestClient, db_session: Session, foods: None
) -> None:
    """R1: uzman, danışanı olmayan bir kullanıcının odasının kayıtlarını ister → 403."""
    other = room_setup(db_session)  # başka uzman + danışan
    _meal(db_session, other.client, date(2026, 12, 5))
    approved_expert(db_session, email="ikinci.uzman@ornek.com")
    login_as(client, "ikinci.uzman@ornek.com")
    response = _logs(client, other.room_id, date(2026, 12, 5))
    assert response.status_code == 403
    assert response.json() == FORBIDDEN
    assert "Pirinç" not in response.text


def test_tc_i_38_r2_abonelik_cancelled(
    client: TestClient, db_session: Session, foods: None
) -> None:
    """R2: abonelik CANCELLED → 403 (BR-13, RR-06); kayıt dönmez."""
    room = room_setup(db_session, status="CANCELLED")
    _meal(db_session, room.client, date(2026, 12, 5))
    login_as(client, EXPERT_EMAIL)
    response = _logs(client, room.room_id, date(2026, 12, 5))
    assert (response.status_code, response.json()) == (403, CLOSED)


def test_tc_i_39_r3_abonelik_expired(client: TestClient, db_session: Session, foods: None) -> None:
    """R3, AC-09.4: abonelik EXPIRED → 403; uzman kayıtları göremez. Süresi dolan ACTIVE kayıt
    istekten önce EXPIRED yapılır (V-30)."""
    room = room_setup(db_session, started_at=T0.replace(month=11, day=1))  # bitiş 01.12 < T0
    _meal(db_session, room.client, date(2026, 11, 20))
    login_as(client, EXPERT_EMAIL)
    response = _logs(client, room.room_id, date(2026, 11, 20))
    assert (response.status_code, response.json()) == (403, CLOSED)
    db_session.expire_all()
    assert room.subscription.status.value == "EXPIRED"


def test_tc_i_40_r4_active_kayitlar_24_11(
    client: TestClient, db_session: Session, foods: None
) -> None:
    """R4, AC-09.2: ACTIVE; 24.11.2026 (S − 7 gün) ve 05.12.2026 kayıtları döner; salt okunur:
    uzmanın kaydı değiştirme / silme denemesi 403, kayıt değişmez."""
    room = room_setup(db_session)
    first = _meal(db_session, room.client, WINDOW_FIRST)
    _meal(db_session, room.client, date(2026, 12, 5), grams=100)
    login_as(client, EXPERT_EMAIL)
    for day, grams in ((WINDOW_FIRST, 200), (date(2026, 12, 5), 100)):
        response = _logs(client, room.room_id, day)
        assert response.status_code == 200
        body = response.json()
        assert (body["date"], body["inWindow"], body["windowStart"]) == (
            day.isoformat(),
            True,
            "2026-11-24",
        )
        [lunch] = [m for m in body["meals"]["meals"] if m["mealType"] == "LUNCH"]
        assert [(i["foodName"], i["quantityG"]) for i in lunch["items"]] == [
            ("Pirinç pilavı", grams)
        ]
        assert body["water"]["consumedMl"] == 250
        assert body["energy"]["intakeKcal"] == "260.0"
    assert client.put(f"/meal-items/{first.id}", json={"quantityG": 1}).status_code == 403
    assert client.delete(f"/meal-items/{first.id}").status_code == 403
    db_session.expire_all()
    assert (db_session.get_one(MealItem, first.id).quantity_g, meal_item_count(db_session)) == (
        200,
        2,
    )


def test_tc_i_41_r5_active_kayit_23_11(
    client: TestClient, db_session: Session, foods: None
) -> None:
    """R5, UC-05 6b: S − 8 gün (23.11.2026) penceresi dışında; o kayıt dönmez."""
    room = room_setup(db_session)
    _meal(db_session, room.client, OUTSIDE)
    login_as(client, EXPERT_EMAIL)
    response = _logs(client, room.room_id, OUTSIDE)
    assert response.status_code == 200
    assert response.json() == {
        "date": "2026-11-23",
        "inWindow": False,
        "windowStart": "2026-11-24",
        "meals": None,
        "water": None,
        "workouts": None,
        "energy": None,
        "adherencePercent": None,
    }


def test_ac092_tarih_verilmezse_bugun_ve_uyum_yuzdesi(
    client: TestClient, db_session: Session, foods: None
) -> None:
    """AC-09.2: tarih verilmezse bugün; program yoksa uyum yüzdesi boş."""
    room = room_setup(db_session)
    _meal(db_session, room.client, T0.date())
    login_as(client, EXPERT_EMAIL)
    body = client.get(f"/rooms/{room.room_id}/client-logs").json()
    assert (body["date"], body["inWindow"], body["adherencePercent"]) == ("2026-12-08", True, None)


def test_br13_danisan_kendi_odasinin_kayit_ucunu_kullanamaz(
    client: TestClient, db_session: Session
) -> None:
    """FR-15: kayıt görünümü uzmana aittir; danışan 403. Olmayan oda 404."""
    room = room_setup(db_session)
    login_as(client, CLIENT_EMAIL)
    assert _logs(client, room.room_id, T0.date()).json() == FORBIDDEN
    assert _logs(client, 9999, T0.date()).status_code == 404


def test_br13_baska_kullanici_odaya_erisemez(client: TestClient, db_session: Session) -> None:
    """NFR-05: odanın tarafı olmayan danışan da 403 alır."""
    room = room_setup(db_session)
    make_user(db_session, "yabanci@ornek.com")
    login_as(client, "yabanci@ornek.com")
    assert _logs(client, room.room_id, T0.date()).status_code == 403
