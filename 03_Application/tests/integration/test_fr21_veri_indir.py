"""FR-21 "Verilerimi indir" (CR-01) – entegrasyon (Test_Design §3.6): TC-I-67..TC-I-70.

``GET /me/data-export`` gerçek uygulama ve veritabanıyla çağrılır. Kayıtlar API ile oluşturulur
(FR-03/05/06/07); 7 günden eski kayıt saat geri alınarak eklenir (BR-08 kayıtta geçerlidir,
indirmede uygulanmaz – V-56). İzlenen: FR-21, FR-03, FR-05, FR-06, FR-07, NFR-05, NFR-06, BR-08,
BR-12, V-56..V-60. Saat T0 = 08.12.2026 10:00 (Europe/Istanbul).
"""

import csv
import io
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.clock import FixedClock
from fitdenge.models import MealItem, Workout
from fitdenge.services.data_export import COLUMNS, NO_RECORDS_MESSAGE, RANGE_MESSAGE
from tests.conftest import T0
from tests.factories import add_meal, add_water, add_workout, login_client

pytestmark = [pytest.mark.integration, pytest.mark.usefixtures("foods", "mets")]

URL = "/me/data-export"
OLD = T0 - timedelta(days=20, minutes=30)  # 18.11.2026 09:30 – BR-08 penceresinin dışında


def _rows(response) -> list[list[str]]:  # type: ignore[no-untyped-def]
    assert response.status_code == 200, response.text
    text = response.content.decode("utf-8-sig")
    return list(csv.reader(io.StringIO(text, newline=""), delimiter=";"))


def _comma(value: object) -> str:
    return str(value).replace(".", ",")


@pytest.fixture
def seeded(client: TestClient, db_session: Session, fixed_clock: FixedClock) -> TestClient:
    """18.11 kahvaltı (eski); 07.12 su; 08.12 egzersiz, su, öğle (eklenme sırası karışık)."""
    login_client(client, db_session)
    fixed_clock.set(OLD)
    old = add_meal(client, db_session, quantityG=150, mealType="BREAKFAST", entryDate="2026-11-18")
    assert old.status_code == 201
    fixed_clock.set(T0)
    assert add_workout(client).status_code == 201
    assert add_water(client).status_code == 201
    assert add_water(client, entry_date="2026-12-07").status_code == 201
    assert add_meal(client, db_session).status_code == 201
    return client


# --------------------------------------------------------------------------- TC-I-67
def test_tc_i_67_tum_kayitlar_tek_csv_sirali_eski_kayit_dahil(
    seeded: TestClient, db_session: Session
) -> None:
    """FR-21, V-56, V-57, V-58: tarih verilmezse tüm kayıtlar; 7 günden eski kayıt da gelir
    (BR-08 indirmede yok); sıra tarih ↑, aynı günde öğün → su → egzersiz; kalori ve makrolar
    saklanan Decimal değer, ondalık virgül; başlıklar ve dosya adı."""
    response = seeded.get(URL)
    assert response.headers["content-type"] == "text/csv; charset=utf-8"
    assert response.headers["content-disposition"] == (
        'attachment; filename="fitdenge_verilerim_20261208.csv"'
    )
    assert response.headers["cache-control"] == "no-store"
    assert response.content.startswith(b"\xef\xbb\xbf")
    assert b"\r\n" in response.content and b"\n" not in response.content.replace(b"\r\n", b"")

    rows = _rows(response)
    assert rows[0] == list(COLUMNS)
    data = rows[1:]
    assert [(r[0], r[1]) for r in data] == [
        ("Öğün", "18.11.2026"),
        ("Su", "07.12.2026"),
        ("Öğün", "08.12.2026"),
        ("Su", "08.12.2026"),
        ("Egzersiz", "08.12.2026"),
    ]
    old_meal, lunch = db_session.scalars(select(MealItem).order_by(MealItem.entry_date)).all()
    workout = db_session.scalars(select(Workout)).one()
    assert data[0] == [
        "Öğün",
        "18.11.2026",
        "18.11.2026 09:30",
        "Kahvaltı",
        "Pirinç pilavı",
        "150",
        "",
        "",
        "195,0",
        _comma(old_meal.protein_g),
        _comma(old_meal.carb_g),
        _comma(old_meal.fat_g),
    ]
    assert data[2][:9] == [
        "Öğün",
        "08.12.2026",
        "08.12.2026 10:00",
        "Öğle",
        "Pirinç pilavı",
        "200",
        "",
        "",
        "260,0",
    ]
    assert data[2][9:] == [_comma(lunch.protein_g), _comma(lunch.carb_g), _comma(lunch.fat_g)]
    assert data[1] == [
        "Su",
        "07.12.2026",
        "08.12.2026 10:00",
        "",
        "",
        "",
        "250",
        "",
        "",
        "",
        "",
        "",
    ]
    assert data[4] == [
        "Egzersiz",
        "08.12.2026",
        "08.12.2026 10:00",
        "",
        "Koşu",
        "",
        "",
        "30",
        str(workout.burned_kcal),
        "",
        "",
        "",
    ]


# --------------------------------------------------------------------------- TC-I-68
@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({"startDate": "2026-12-07", "endDate": "2026-12-07"}, [("Su", "07.12.2026")]),
        (
            {"startDate": "2026-12-08"},
            [("Öğün", "08.12.2026"), ("Su", "08.12.2026"), ("Egzersiz", "08.12.2026")],
        ),
        ({"endDate": "2026-12-07"}, [("Öğün", "18.11.2026"), ("Su", "07.12.2026")]),
        ({"startDate": "2026-11-01", "endDate": "2026-11-30"}, [("Öğün", "18.11.2026")]),
    ],
)
def test_tc_i_68_tarih_araligi_sinirlar_dahil(
    seeded: TestClient, params: dict[str, str], expected: list[tuple[str, str]]
) -> None:
    """FR-21, V-56: başlangıç ve bitiş günleri dahil; tek taraflı aralık; geçmiş sınırı yok."""
    assert [(r[0], r[1]) for r in _rows(seeded.get(URL, params=params))[1:]] == expected


# --------------------------------------------------------------------------- TC-I-69
def test_tc_i_69_yalniz_kendi_verisi_kimlik_parametresi_yok_sayilir(
    client: TestClient, db_session: Session, fixed_clock: FixedClock
) -> None:
    """FR-21, NFR-05, V-56: başka kullanıcının kayıtları gelmez; ``userId``/``user_id``/``id``
    sorgu parametreleri yok sayılır, yanıt yine oturum sahibinin verisidir."""
    other = login_client(client, db_session, "diger@ornek.com")
    assert add_water(client).status_code == 201
    assert add_workout(client, durationMin=45).status_code == 201
    me = login_client(client, db_session)
    assert add_meal(client, db_session).status_code == 201

    own = _rows(client.get(URL))
    assert [r[0] for r in own[1:]] == ["Öğün"]
    for params in ({"userId": other.id}, {"user_id": other.id}, {"id": other.id}):
        assert _rows(client.get(URL, params=params)) == own
    assert me.id != other.id


# --------------------------------------------------------------------------- TC-I-70
def test_tc_i_70_kayit_yoksa_404_no_records(client: TestClient, db_session: Session) -> None:
    """V-60: kaydı olmayan kullanıcı 404 NO_RECORDS; gövde SRS 5.2 biçiminde, CSV yok."""
    login_client(client, db_session)
    response = client.get(URL)
    assert response.status_code == 404
    assert response.json() == {
        "code": "NO_RECORDS",
        "message": NO_RECORDS_MESSAGE,
        "fieldErrors": {},
    }
    assert NO_RECORDS_MESSAGE == "Seçilen aralıkta indirilecek kayıt bulunamadı"


def test_tc_i_70_aralikta_kayit_yoksa_404(seeded: TestClient) -> None:
    """V-60: kaydı olan kullanıcı, kayıt düşmeyen aralıkta (gelecek dahil) 404 alır."""
    for params in (
        {"startDate": "2026-12-01", "endDate": "2026-12-06"},
        {"startDate": "2027-01-01"},
    ):
        response = seeded.get(URL, params=params)
        assert (response.status_code, response.json()["code"]) == (404, "NO_RECORDS")


@pytest.mark.parametrize(
    ("params", "field", "message"),
    [
        ({"startDate": "2026-12-08", "endDate": "2026-12-01"}, "startDate", RANGE_MESSAGE),
        ({"startDate": "2026-13-01"}, "startDate", "Geçerli bir tarih olmalı (YYYY-AA-GG)."),
        ({"endDate": "08.12.2026"}, "endDate", "Geçerli bir tarih olmalı (YYYY-AA-GG)."),
    ],
)
def test_tc_i_70_gecersiz_aralik_veya_tarih_400(
    seeded: TestClient, params: dict[str, str], field: str, message: str
) -> None:
    """V-56, NFR-06: başlangıç > bitiş ve geçersiz tarih 400; mesaj alanın adıyla (UI-04)."""
    response = seeded.get(URL, params=params)
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR" and body["fieldErrors"] == {field: message}
