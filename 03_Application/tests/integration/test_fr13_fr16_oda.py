"""Özel oda uç noktaları – FR-13, FR-14, FR-15, FR-16, BR-05, BR-08, UC-05, AC-09.1, AC-09.3,
AC-09.4, V-35, V-36, V-37, V-38, V-39, V-40, V-41 (Test_Design §2.10, §8; SRS 5.2).

Ön koşul: abonelik S = 01.12.2026 10:00 başladı (bitiş 31.12.2026 10:00); T0 = 08.12.2026 10:00.
"""

from datetime import date, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.core.clock import FixedClock
from fitdenge.models import UserRole
from tests.conftest import T0
from tests.factories import (
    CLIENT_EMAIL,
    EXPERT_EMAIL,
    RoomSetup,
    add_meal,
    add_water,
    item_ids,
    item_statuses,
    login_as,
    program_body,
    put_program,
    room_rows,
    room_setup,
)

pytestmark = pytest.mark.integration

TODAY = T0.date()
LAST_DAY = date(2026, 12, 31)  # abonelik bitiş günü
READ_ONLY = {
    "EXPIRED": "Abonelik sona erdi; oda salt okunur.",
    "CANCELLED": "Abonelik iptal edildi; oda salt okunur.",
}


@pytest.fixture
def room(db_session: Session) -> RoomSetup:
    return room_setup(db_session)


def _post(client: TestClient, room_id: int, body: str, **extra: Any):  # type: ignore[no-untyped-def]
    return client.post(f"/rooms/{room_id}/messages", json={"body": body, **extra})


def _error(response: Any) -> tuple[int, str, str, dict[str, str]]:
    body = response.json()
    return response.status_code, body["code"], body["message"], body["fieldErrors"]


# --- FR-13 mesajlaşma ve V-35 yoklaması ------------------------------------------------------
def test_fr13_iki_taraf_mesajlasir_zaman_sirasiyla(
    client: TestClient, room: RoomSetup, fixed_clock: FixedClock
) -> None:
    """FR-13, UC-05 5a: mesajlar zaman sırasıyla; gönderen ve İstanbul saati döner; kırpılır."""
    login_as(client, CLIENT_EMAIL)
    first = _post(client, room.room_id, "  Merhaba  ")
    assert first.status_code == 201
    assert first.json()["body"] == "Merhaba"
    assert first.json()["sender"] == {
        "id": room.client.id,
        "fullName": "Ali Danışan",
        "role": "USER",
    }
    assert first.json()["createdAt"] == "2026-12-08T10:00:00+03:00"
    fixed_clock.advance(timedelta(minutes=5))
    login_as(client, EXPERT_EMAIL)
    assert _post(client, room.room_id, "Hoş geldiniz").status_code == 201
    body = client.get(f"/rooms/{room.room_id}/messages").json()
    assert [(m["body"], m["sender"]["role"]) for m in body["messages"]] == [
        ("Merhaba", "USER"),
        ("Hoş geldiniz", "DIETITIAN"),
    ]
    assert body["cards"] == []


def test_v35_after_yalnizca_yeni_mesajlari_dondurur(client: TestClient, room: RoomSetup) -> None:
    """V-35: ``after=<son id>`` yalnızca daha yeni mesajları döndürür; geçersiz değer 400."""
    login_as(client, CLIENT_EMAIL)
    ids = [_post(client, room.room_id, f"Mesaj {n}").json()["id"] for n in range(3)]
    after = client.get(f"/rooms/{room.room_id}/messages", params={"after": ids[0]}).json()
    assert [m["id"] for m in after["messages"]] == ids[1:]
    latest = client.get(f"/rooms/{room.room_id}/messages", params={"after": ids[-1]}).json()
    assert latest["messages"] == []
    response = client.get(f"/rooms/{room.room_id}/messages", params={"after": -1})
    assert response.status_code == 400
    assert "after" in response.json()["fieldErrors"]


@pytest.mark.parametrize("body", ["", "   ", "a" * 1001])
def test_fr13_gecersiz_mesaj_400_kaydedilmez(
    client: TestClient, db_session: Session, room: RoomSetup, body: str
) -> None:
    """UC-05 7a: 0 / 1001 karakter → 400, alan ``body``; mesaj oluşmaz."""
    login_as(client, CLIENT_EMAIL)
    response = _post(client, room.room_id, body)
    assert _error(response) == (
        400,
        "VALIDATION_ERROR",
        "Gönderilen bilgiler geçersiz.",
        {"body": "Mesaj 1-1000 karakter olmalı"},
    )
    assert room_rows(db_session)["messages"] == 0


def test_fr13_olmayan_oda_404(client: TestClient, room: RoomSetup) -> None:
    login_as(client, CLIENT_EMAIL)
    assert _post(client, 9999, "Merhaba").status_code == 404
    assert client.get("/rooms/9999/messages").status_code == 404
    assert client.get("/rooms/9999/program").status_code == 404


# --- FR-15 günlük özet kartı (AC-09.3, V-40) --------------------------------------------------
def test_ac093_gunluk_ozet_karti_ve_uzman_yaniti(
    client: TestClient, db_session: Session, room: RoomSetup, foods: None
) -> None:
    """AC-09.3: kart günün alınan / yakılan kalori ve su değerleriyle oluşur; uzman yanıtlar."""
    login_as(client, CLIENT_EMAIL)
    assert add_meal(client, db_session).status_code == 201  # 260.0 kcal
    assert add_water(client).status_code == 201  # 250 ml
    created = client.post(f"/rooms/{room.room_id}/daily-summary", json={"note": "  İyi geçti "})
    assert created.status_code == 201
    card = created.json()
    assert (card["summaryDate"], card["kcalIn"], card["kcalBurned"], card["waterMl"]) == (
        "2026-12-08",
        "260.0",
        0,
        250,
    )
    assert card["note"] == "İyi geçti"
    login_as(client, EXPERT_EMAIL)
    reply = _post(client, room.room_id, "Tebrikler", replyToCardId=card["id"])
    assert reply.status_code == 201
    assert reply.json()["replyToCardId"] == card["id"]
    body = client.get(f"/rooms/{room.room_id}/messages").json()
    assert [c["id"] for c in body["cards"]] == [card["id"]]
    assert [m["replyToCardId"] for m in body["messages"]] == [card["id"]]


def test_v42_karta_yanit_yalnizca_uzman_danisan_403(
    client: TestClient, db_session: Session, room: RoomSetup
) -> None:
    """V-42 (PR #13 notu 5), AC-09.3, FR-15, UC-05 7: karta yanıtı yalnızca odanın uzmanı yazar;
    danışan ``replyToCardId`` ile 403 ``FORBIDDEN`` alır, mesaj oluşmaz. Danışan normal mesaj
    yazabilir (UC-05 5a)."""
    login_as(client, CLIENT_EMAIL)
    card = client.post(f"/rooms/{room.room_id}/daily-summary", json={}).json()
    response = _post(client, room.room_id, "Kendi kartıma yanıt", replyToCardId=card["id"])
    assert response.status_code == 403, response.json()
    assert _error(response) == (403, "FORBIDDEN", "Bu işlem için yetkiniz yok.", {})
    assert room_rows(db_session)["messages"] == 0
    assert _post(client, room.room_id, "Normal mesaj").status_code == 201


def test_v40_ayni_gun_ikinci_kart_409_ertesi_gun_kabul(
    client: TestClient, db_session: Session, room: RoomSetup, fixed_clock: FixedClock
) -> None:
    """V-40: aynı İstanbul günü tek kart; ikincisi 409; ertesi gün kabul."""
    login_as(client, CLIENT_EMAIL)
    assert client.post(f"/rooms/{room.room_id}/daily-summary", json={}).status_code == 201
    fixed_clock.advance(timedelta(hours=13, minutes=59))  # 23:59 aynı gün
    response = client.post(f"/rooms/{room.room_id}/daily-summary", json={"note": "Tekrar"})
    assert _error(response) == (
        409,
        "DAILY_SUMMARY_EXISTS",
        "Bugünün özeti zaten gönderildi",
        {},
    )
    assert room_rows(db_session)["cards"] == 1
    fixed_clock.advance(timedelta(minutes=1))  # 09.12 00:00
    next_day = client.post(f"/rooms/{room.room_id}/daily-summary", json={})
    assert (next_day.status_code, next_day.json()["summaryDate"]) == (201, "2026-12-09")


@pytest.mark.parametrize(
    ("note", "status", "saved"),
    [("n" * 500, 201, "n" * 500), ("n" * 501, 400, None), ("   ", 201, None)],
)
def test_v40_not_sinirlari(
    client: TestClient,
    db_session: Session,
    room: RoomSetup,
    note: str,
    status: int,
    saved: str | None,
) -> None:
    login_as(client, CLIENT_EMAIL)
    response = client.post(f"/rooms/{room.room_id}/daily-summary", json={"note": note})
    assert response.status_code == status
    if status == 201:
        assert response.json()["note"] == saved
    else:
        assert response.json()["fieldErrors"] == {"note": "Not en fazla 500 karakter olabilir"}
        assert room_rows(db_session)["cards"] == 0


def test_v40_kart_gonderim_anindaki_degerleri_korur(
    client: TestClient, db_session: Session, room: RoomSetup, foods: None
) -> None:
    """V-40: kart sonradan eklenen kayıtla değişmez; ek bilgi mesajla verilir (UC-05 5a)."""
    login_as(client, CLIENT_EMAIL)
    add_meal(client, db_session)
    card = client.post(f"/rooms/{room.room_id}/daily-summary", json={}).json()
    add_meal(client, db_session, quantityG=100)
    [stored] = client.get(f"/rooms/{room.room_id}/messages").json()["cards"]
    assert stored == card
    assert stored["kcalIn"] == "260.0"


def test_v40_ozet_yalnizca_danisan_gonderir(client: TestClient, room: RoomSetup) -> None:
    login_as(client, EXPERT_EMAIL)
    assert client.post(f"/rooms/{room.room_id}/daily-summary", json={}).status_code == 403


def test_fr15_baska_odanin_kartina_yanit_400(
    client: TestClient, db_session: Session, room: RoomSetup
) -> None:
    """Karta yanıt yalnızca aynı odanın kartına; yoksa 400, alan ``replyToCardId``."""
    other = room_setup(
        db_session, client_email="diger@ornek.com", expert_email="diger.uzman@ornek.com"
    )
    login_as(client, "diger@ornek.com")
    card = client.post(f"/rooms/{other.room_id}/daily-summary", json={}).json()
    login_as(client, EXPERT_EMAIL)
    for card_id in (card["id"], 9999):
        response = _post(client, room.room_id, "Yanıt", replyToCardId=card_id)
        assert _error(response) == (
            400,
            "VALIDATION_ERROR",
            "Günlük özet kartı bulunamadı",
            {"replyToCardId": "Günlük özet kartı bulunamadı"},
        )
    assert room_rows(db_session)["messages"] == 0


# --- FR-14 program (V-36, V-37, V-39) ----------------------------------------------------------
def test_ac091_program_gun_gun_ve_uyum_yuzdesi(client: TestClient, room: RoomSetup) -> None:
    """AC-09.1: danışan programı gün gün görür; her gün uyum yüzdesi ve işaretlenebilirlik."""
    login_as(client, EXPERT_EMAIL)
    assert client.get(f"/rooms/{room.room_id}/program").json() == {"program": None}
    response = put_program(client, room.room_id, program_body(TODAY, TODAY + timedelta(days=6)))
    assert response.status_code == 200
    login_as(client, CLIENT_EMAIL)
    program = client.get(f"/rooms/{room.room_id}/program").json()["program"]
    assert (program["programType"], program["startDate"], program["endDate"]) == (
        "DIET",
        "2026-12-08",
        "2026-12-14",
    )
    assert [len(d["items"]) for d in program["days"]] == [3] * 7
    assert [d["markable"] for d in program["days"]] == [True] + [False] * 6
    assert {d["adherencePercent"] for d in program["days"]} == {0}
    assert program["days"][0]["items"][0] == {
        "id": program["days"][0]["items"][0]["id"],
        "description": "08.12 madde 1",
        "status": "PENDING",
        "statusUpdatedAt": None,
    }


@pytest.mark.parametrize(
    ("start", "end", "field", "message"),
    [
        (TODAY - timedelta(days=1), TODAY, "startDate", "Program başlangıcı bugünden önce olamaz"),
        (
            TODAY,
            LAST_DAY + timedelta(days=1),
            "endDate",
            "Bitiş tarihi abonelik bitiş gününü (31.12.2026) aşamaz",
        ),
        (
            TODAY + timedelta(days=2),
            TODAY + timedelta(days=1),
            "endDate",
            "Bitiş tarihi başlangıç tarihinden önce olamaz",
        ),
    ],
)
def test_v36_tarih_araligi_ret(
    client: TestClient,
    db_session: Session,
    room: RoomSetup,
    start: date,
    end: date,
    field: str,
    message: str,
) -> None:
    """V-36 BVA: dün başlangıç, abonelik bitişi + 1 ve başlangıç > bitiş → 400; kayıt yok."""
    login_as(client, EXPERT_EMAIL)
    body = program_body(start, max(start, end), 1)
    body["endDate"] = end.isoformat()
    response = put_program(client, room.room_id, body)
    assert _error(response) == (400, "VALIDATION_ERROR", message, {field: message})
    assert room_rows(db_session)["programs"] == 0


def test_v36_bugun_baslangic_ve_abonelik_bitis_gunu_kabul(
    client: TestClient, room: RoomSetup
) -> None:
    """V-36 BVA: başlangıç bugün ve bitiş = abonelik bitiş günü kabul."""
    login_as(client, EXPERT_EMAIL)
    response = put_program(client, room.room_id, program_body(TODAY, LAST_DAY, 1))
    assert response.status_code == 200
    assert len(response.json()["program"]["days"]) == 24


@pytest.mark.parametrize(
    "days",
    [
        [],  # gün eksik
        [{"date": "2026-12-08", "items": ["a"]}] * 2,  # aynı gün iki kez
        [{"date": "2026-12-09", "items": ["a"]}, {"date": "2026-12-08", "items": ["a"]}],
    ],
)
def test_v37_aralik_gunleri_tam_bir_kez(
    client: TestClient, room: RoomSetup, days: list[dict[str, Any]]
) -> None:
    login_as(client, EXPERT_EMAIL)
    body = {"startDate": "2026-12-08", "endDate": "2026-12-09", "days": days}
    message = "Aralıktaki her gün için bir kez madde girilmelidir"
    assert _error(put_program(client, room.room_id, body)) == (
        400,
        "VALIDATION_ERROR",
        message,
        {"days": message},
    )


@pytest.mark.parametrize(
    ("items", "field", "message"),
    [
        ([], "days.0.items", "Her günde 1-10 madde olmalı"),
        (["a"] * 11, "days.0.items", "Her günde 1-10 madde olmalı"),
        (["a", " "], "days.0.items.1", "Madde 1-200 karakter olmalı"),
        (["a" * 201], "days.0.items.0", "Madde 1-200 karakter olmalı"),
    ],
)
def test_v37_madde_sayisi_ve_uzunlugu_alan_hatasi(
    client: TestClient, room: RoomSetup, items: list[str], field: str, message: str
) -> None:
    login_as(client, EXPERT_EMAIL)
    body = {
        "startDate": "2026-12-08",
        "endDate": "2026-12-08",
        "days": [{"date": "2026-12-08", "items": items}],
    }
    response = put_program(client, room.room_id, body)
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {field: message}


@pytest.mark.parametrize(
    ("role", "kind"), [(UserRole.DIETITIAN, "DIET"), (UserRole.COACH, "EXERCISE")]
)
def test_v39_program_turu_uzman_turunden(
    client: TestClient, db_session: Session, role: UserRole, kind: str
) -> None:
    room = room_setup(db_session, role=role)
    login_as(client, EXPERT_EMAIL)
    response = put_program(client, room.room_id, program_body(TODAY, TODAY, 1))
    assert response.json()["program"]["programType"] == kind
    body = {
        **program_body(TODAY, TODAY, 1),
        "programType": "EXERCISE" if kind == "DIET" else "DIET",
    }
    rejected = put_program(client, room.room_id, body)
    assert rejected.status_code == 400
    assert list(rejected.json()["fieldErrors"]) == ["programType"]


# --- V-38 program güncelleme -------------------------------------------------------------------
@pytest.fixture
def marked(client: TestClient, room: RoomSetup, fixed_clock: FixedClock) -> dict[str, Any]:
    """08.12'de 08..12 için günde 3 madde atanır; danışan 08 ve 10'u işaretler; saat 10.12."""
    login_as(client, EXPERT_EMAIL)
    body = program_body(TODAY, TODAY + timedelta(days=4))
    assert put_program(client, room.room_id, body).status_code == 200
    login_as(client, CLIENT_EMAIL)
    first = item_ids(client, room.room_id, TODAY)
    for item_id, status in zip(first, ["COMPLETED", "SKIPPED", "COMPLETED"], strict=True):
        client.put(f"/program-items/{item_id}/status", json={"status": status})
    fixed_clock.advance(timedelta(days=2))
    third = item_ids(client, room.room_id, TODAY + timedelta(days=2))
    for item_id in third[:2]:
        client.put(f"/program-items/{item_id}/status", json={"status": "COMPLETED"})
    login_as(client, EXPERT_EMAIL)
    return {"body": body, "first": first, "third": third}


def _day(client: TestClient, room_id: int, day: date) -> dict[str, Any]:
    program = client.get(f"/rooms/{room_id}/program").json()["program"]
    [found] = [d for d in program["days"] if d["date"] == day.isoformat()]
    return found


def test_v38_gecmis_gun_degistirilemez_isaretler_korunur(
    client: TestClient, db_session: Session, room: RoomSetup, marked: dict[str, Any]
) -> None:
    before = item_statuses(db_session)
    changed = {**marked["body"], "days": [dict(d) for d in marked["body"]["days"]]}
    changed["days"][0] = {"date": "2026-12-08", "items": ["Değişti"]}
    message = "Bugünden önceki günler değiştirilemez"
    assert _error(put_program(client, room.room_id, changed)) == (
        400,
        "VALIDATION_ERROR",
        message,
        {"days": message},
    )
    # BUG-004: istekte olmayan geçmiş gün (ör. 08) artık hata değildir, korunur
    # (tests/integration/test_bug004_program_ara_sonrasi.py).
    assert item_statuses(db_session) == before


def test_v38_ayni_metin_korunur_degisen_bekliyor_kaldirilan_silinir(
    client: TestClient, db_session: Session, room: RoomSetup, marked: dict[str, Any]
) -> None:
    past_before = _day(client, room.room_id, TODAY)
    body = {**marked["body"], "days": [dict(d) for d in marked["body"]["days"]]}
    body["days"][2] = {"date": "2026-12-10", "items": ["10.12 madde 1", "Yeni madde"]}
    response = put_program(client, room.room_id, body)
    assert response.status_code == 200
    third = _day(client, room.room_id, TODAY + timedelta(days=2))
    assert [(i["description"], i["status"]) for i in third["items"]] == [
        ("10.12 madde 1", "COMPLETED"),  # aynı gün + aynı metin: işaret taşınır
        ("Yeni madde", "PENDING"),  # değişen: Bekliyor
    ]  # "10.12 madde 3" kaldırıldı → silindi
    assert third["items"][0]["statusUpdatedAt"] == "2026-12-10T10:00:00+03:00"
    assert third["adherencePercent"] == 50
    assert _day(client, room.room_id, TODAY) == past_before  # geçmiş günün yüzdesi aynı (%67)
    assert past_before["adherencePercent"] == 67


def test_v38_gecmis_gun_varken_baslangic_dun_olabilir(
    client: TestClient, room: RoomSetup, marked: dict[str, Any]
) -> None:
    """V-36/V-38: mevcut programın geçmiş başlangıcı korunarak bitiş uzatılabilir."""
    body = program_body(TODAY, TODAY + timedelta(days=6))
    response = put_program(client, room.room_id, body)
    assert response.status_code == 200
    program = response.json()["program"]
    assert (program["startDate"], program["endDate"], len(program["days"])) == (
        "2026-12-08",
        "2026-12-14",
        7,
    )
    assert program["updatedAt"] == "2026-12-10T10:00:00+03:00"


# --- V-41 salt okunur oda ----------------------------------------------------------------------
@pytest.mark.parametrize("status", ["EXPIRED", "CANCELLED"])
def test_v41_salt_okunur_odada_dort_yazma_turu_409(
    client: TestClient, db_session: Session, fixed_clock: FixedClock, status: str
) -> None:
    """V-41, BR-05, AC-09.4: mesaj, program, özet ve işaret 409 ``ROOM_READ_ONLY``; kayıt
    sayıları değişmez; mesaj ve program okuma 200."""
    room = room_setup(db_session)
    login_as(client, EXPERT_EMAIL)
    put_program(client, room.room_id, program_body(TODAY, TODAY + timedelta(days=2)))
    _post(client, room.room_id, "İlk mesaj")
    login_as(client, CLIENT_EMAIL)
    [item_id, *_] = item_ids(client, room.room_id, TODAY)
    if status == "EXPIRED":
        fixed_clock.advance(timedelta(days=23))  # bitiş 31.12.2026 10:00
    else:
        assert client.post(f"/subscriptions/{room.subscription.id}/cancel").status_code == 200
    before = (room_rows(db_session), item_statuses(db_session))
    expected = (409, "ROOM_READ_ONLY", READ_ONLY[status], {})
    assert _error(_post(client, room.room_id, "Merhaba")) == expected
    assert _error(client.post(f"/rooms/{room.room_id}/daily-summary", json={})) == expected
    item = client.put(f"/program-items/{item_id}/status", json={"status": "COMPLETED"})
    assert _error(item) == expected
    login_as(client, EXPERT_EMAIL)
    later = fixed_clock.now().date()
    assert _error(put_program(client, room.room_id, program_body(later, later))) == expected
    assert (room_rows(db_session), item_statuses(db_session)) == before
    for role in (EXPERT_EMAIL, CLIENT_EMAIL):
        login_as(client, role)
        messages = client.get(f"/rooms/{room.room_id}/messages")
        assert [m["body"] for m in messages.json()["messages"]] == ["İlk mesaj"]
        assert client.get(f"/rooms/{room.room_id}/program").status_code == 200
        assert client.get(f"/rooms/{room.room_id}").json()["notice"] == READ_ONLY[status]


def test_v41_aktif_odada_uyari_yok_ve_bugun_bilgisi(client: TestClient, room: RoomSetup) -> None:
    """V-41: ACTIVE odada uyarı yok; oda özeti istemcinin rolünü, bugünü ve abonelik bitiş
    gününü verir (arayüz program formu sınırları, V-36)."""
    login_as(client, CLIENT_EMAIL)
    body = client.get(f"/rooms/{room.room_id}").json()
    assert (body["notice"], body["viewerRole"], body["today"], body["subscriptionEndDate"]) == (
        None,
        "CLIENT",
        "2026-12-08",
        "2026-12-31",
    )
    login_as(client, EXPERT_EMAIL)
    assert client.get(f"/rooms/{room.room_id}").json()["viewerRole"] == "EXPERT"


def test_nfr08_oda_yazmasinda_beklenmeyen_hata_her_seyi_geri_alir(
    db_session: Session, room: RoomSetup
) -> None:
    """NFR-08: yazma işleminde beklenmeyen hata olursa (ör. ikinci adım çöker) eklenen kayıt da
    geri alınır; hata yukarı iletilir (API'de 500, log'a yazılır)."""
    from fitdenge.models import Message
    from fitdenge.services.rooms import write

    def action() -> None:
        db_session.add(
            Message(room_id=room.room_id, sender_id=room.client.id, body="Yarım", created_at=T0)
        )
        db_session.flush()
        raise RuntimeError("beklenmeyen hata")

    with pytest.raises(RuntimeError):
        write(db_session, T0, action)
    assert room_rows(db_session)["messages"] == 0
