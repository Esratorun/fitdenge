"""SRS 6.2 fotoğraftan tanıma karar tablosu – TC-I-30..36; FR-04, BR-11, NFR-02, NFR-06, NFR-09,
AC-03.1..03.4, V-03, V-05, V-09, V-10 (Test_Design §3.2). AI servisi MockFoodRecognizer.
"""

import threading
import time
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.services.food_recognizer import MockFoodRecognizer, RecognizerError
from tests.factories import MB, add_meal, jpeg_bytes, meal_item_count, register, upload

pytestmark = pytest.mark.integration

AC_03_1 = [("Mercimek çorbası", "0.82"), ("Ezogelin çorbası", "0.55"), ("Domates çorbası", "0.20")]


@pytest.fixture
def oturum(client: TestClient, foods: None) -> TestClient:
    assert register(client).status_code == 201
    return client


@pytest.fixture
def release() -> Iterator[threading.Event]:
    """Geciken mock'un arka plan iş parçacığı test sonunda serbest bırakılır."""
    event = threading.Event()
    yield event
    event.set()


def test_tc_i_30_k1a_gif_dosyasi(oturum: TestClient, recognizer: MockFoodRecognizer) -> None:
    """K1: GIF → 400 (alan: photo); mock servis hiç çağrılmaz (V-10)."""
    gif = b"GIF89a" + b"\0" * 1024
    response = upload(oturum, gif, "yemek.gif", "image/gif")
    assert response.status_code == 400
    assert response.json()["fieldErrors"] == {
        "photo": "Yalnızca JPG veya PNG fotoğraf yüklenebilir"
    }
    assert recognizer.calls == []


def test_tc_i_31_k1b_11_mb_jpg(oturum: TestClient, recognizer: MockFoodRecognizer) -> None:
    """K1: 11 MB JPG → 413 (V-09, V-10); mock servis hiç çağrılmaz."""
    response = upload(oturum, jpeg_bytes(11 * MB))
    assert response.status_code == 413
    assert response.json() == {
        "code": "PAYLOAD_TOO_LARGE",
        "message": "Fotoğraf en fazla 10 MB olabilir",
        "fieldErrors": {"photo": "Fotoğraf en fazla 10 MB olabilir"},
    }
    assert recognizer.calls == []


def test_tc_i_32_k2_mock_servis_10_sn(
    oturum: TestClient,
    recognizer: MockFoodRecognizer,
    release: threading.Event,
    db_session: Session,
) -> None:
    """K2 (AC-03.4): servis yanıt vermez → ≤ 10 sn.de 504, metinle arama önerisi, kayıt yok."""
    recognizer.candidates = [("Mercimek çorbası", "0.82")]  # type: ignore[assignment]
    recognizer.delay_seconds = 15
    recognizer.sleep = release.wait  # type: ignore[assignment]
    started = time.monotonic()
    response = upload(oturum, jpeg_bytes())
    elapsed = time.monotonic() - started
    assert response.status_code == 504
    assert response.json()["code"] == "TIMEOUT"
    assert "metinle arama" in response.json()["message"]
    assert 10 <= elapsed < 11
    assert meal_item_count(db_session) == 0
    # NFR-09: metinle arama çalışmaya devam eder.
    assert oturum.get("/foods", params={"q": "mercimek"}).status_code == 200


@pytest.mark.parametrize(
    "error", [RecognizerError(), ConnectionError("erişilemiyor")], ids=["hata", "erisilemez"]
)
def test_tc_i_33_k2_turevi_mock_servis_hata(
    oturum: TestClient, recognizer: MockFoodRecognizer, db_session: Session, error: Exception
) -> None:
    """V-05: servis hatası / erişilemezlik → 503, anlaşılır Türkçe mesaj; kayıt yok."""
    recognizer.error = error
    response = upload(oturum, jpeg_bytes())
    assert response.status_code == 503
    assert response.json() == {
        "code": "SERVICE_UNAVAILABLE",
        "message": "Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın.",
        "fieldErrors": {},
    }
    assert meal_item_count(db_session) == 0


def test_tc_i_34_k3_tum_skorlar_0_40(
    oturum: TestClient, recognizer: MockFoodRecognizer, db_session: Session
) -> None:
    """AC-03.3: tüm skorlar < 0.40 → "Besin tanınamadı", metinle arama yönlendirmesi; kayıt yok."""
    recognizer.candidates = MockFoodRecognizer(
        candidates=[("Mercimek çorbası", "0.39"), ("Ezogelin çorbası", "0.10")]
    ).candidates
    response = upload(oturum, jpeg_bytes())
    assert response.status_code == 200
    assert response.json() == {
        "candidates": [],
        "message": "Besin tanınamadı",
        "textSearchSuggested": True,
    }
    assert meal_item_count(db_session) == 0


def test_tc_i_35_k4_skorlar_0_82_0(
    oturum: TestClient, recognizer: MockFoodRecognizer, db_session: Session
) -> None:
    """AC-03.1: 2 MB JPG; 0.82 ve 0.55 skorlarıyla 2 aday; 0.20 yok; öğün kaydı oluşmaz."""
    recognizer.candidates = MockFoodRecognizer(candidates=AC_03_1).candidates
    data = jpeg_bytes(2 * MB)
    response = upload(oturum, data)
    assert response.status_code == 200
    body = response.json()
    assert [(c["name"], c["score"]) for c in body["candidates"]] == [
        ("Mercimek çorbası", "0.82"),
        ("Ezogelin çorbası", "0.55"),
    ]
    assert body["message"] is None and body["textSearchSuggested"] is False
    assert recognizer.calls == [data]
    assert meal_item_count(db_session) == 0  # BR-11: onay beklenir


def test_tc_i_36_k4_devami_aday_secilip_250(
    oturum: TestClient, recognizer: MockFoodRecognizer, db_session: Session
) -> None:
    """AC-03.2: "Mercimek çorbası" seçilip 250 g onaylanır → kayıt FR-03 hesabıyla oluşur
    (72 kcal × 250 / 100 = 180.0; P 9.5, K 26.3 (26.25 half-up), Y 4.3 (4.25 half-up))."""
    recognizer.candidates = MockFoodRecognizer(candidates=AC_03_1).candidates
    candidate = upload(oturum, jpeg_bytes()).json()["candidates"][0]
    assert meal_item_count(db_session) == 0
    response = add_meal(
        oturum, db_session, "Mercimek çorbası", foodId=candidate["foodId"], quantityG=250
    )
    assert response.status_code == 201
    body = response.json()
    assert (body["foodName"], body["quantityG"]) == ("Mercimek çorbası", 250)
    assert (body["kcal"], body["proteinG"], body["carbG"], body["fatG"]) == (
        "180.0",
        "9.5",
        "26.3",
        "4.3",
    )
    assert meal_item_count(db_session) == 1


def test_fr04_png_kabul_edilir_ve_dosya_alani_zorunlu(
    oturum: TestClient, recognizer: MockFoodRecognizer
) -> None:
    from tests.factories import png_bytes

    assert upload(oturum, png_bytes(), "yemek.png", "image/png").status_code == 200
    response = oturum.post("/food-recognition")
    assert response.status_code == 400
    assert "photo" in response.json()["fieldErrors"]


def test_v05_servis_yapilandirilmamissa_503(
    client: TestClient, foods: None, recognizer: MockFoodRecognizer
) -> None:
    client.app.state.food_recognizer = None  # type: ignore[attr-defined]
    assert register(client).status_code == 201
    response = upload(client, jpeg_bytes())
    assert response.status_code == 503
    assert client.get("/foods", params={"q": "pil"}).status_code == 200


def test_nfr05_fotograf_tanima_yalnizca_kullanici_rolu(
    client: TestClient, db_session: Session, recognizer: MockFoodRecognizer
) -> None:
    from fitdenge.models import UserRole
    from tests.factories import login, make_user

    assert upload(client, jpeg_bytes()).status_code == 401
    make_user(db_session, "diyet@ornek.com", UserRole.DIETITIAN)
    assert login(client, "diyet@ornek.com").status_code == 200
    assert upload(client, jpeg_bytes()).status_code == 403
    assert recognizer.calls == []
