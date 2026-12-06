"""NFR-09 hata dayanıklılığı – TC-N-22, TC-N-23 (Test_Design §7); AC-03.4, V-05, R-02.

TC-N-22: M2 uç noktasında veritabanı hatası enjekte edilir; yanıtta stack trace/SQL yok, log'da
zaman damgalı kayıt var (altyapı testi: integration/test_error_responses.py).
TC-N-23: AI servisi kapalıyken fotoğraf tanıma anlaşılır hata verir; metinle arama, öğün kaydı,
su ve egzersiz (M3) ile uzman listesi, abone olma ve iptal (M5) çalışmaya devam eder. Topluluk
(M7) kendi modülüyle bu teste eklenecek.
"""

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from fitdenge.api import meals
from fitdenge.config import Settings
from fitdenge.core.errors import GENERIC_ERROR_MESSAGE
from fitdenge.core.logging import LOG_FILE_NAME
from fitdenge.services.food_recognizer import MockFoodRecognizer
from tests.factories import (
    add_meal,
    add_water,
    add_workout,
    approved_expert,
    jpeg_bytes,
    meal_item_count,
    register,
    subscribe,
    upload,
)

pytestmark = pytest.mark.nfr


def test_tc_n_22_beklenmeyen_istisna_or_veritabani_hatasi(
    client: TestClient, foods: None, settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(*args: object, **kwargs: object) -> None:
        raise OperationalError(
            "SELECT meal_items.kcal FROM meal_items WHERE user_id = ?", (1,), Exception("disk")
        )

    assert register(client).status_code == 201
    monkeypatch.setattr(meals, "day_summary", broken)
    response = client.get("/meal-items")
    assert response.status_code == 500
    assert response.json() == {
        "code": "INTERNAL_ERROR",
        "message": GENERIC_ERROR_MESSAGE,
        "fieldErrors": {},
    }
    for forbidden in ("Traceback", "SELECT", "meal_items", "OperationalError", ".py"):
        assert forbidden not in response.text
    log_text = Path(settings.log_dir, LOG_FILE_NAME).read_text(encoding="utf-8")
    assert re.search(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}\+03:00 ERROR fitdenge\.errors "
        r"Beklenmeyen hata: GET /meal-items",
        log_text,
    )
    assert "OperationalError" in log_text


def test_tc_n_23_ai_servisi_kapali_mock_erisilemez(
    client: TestClient,
    db_session: Session,
    foods: None,
    mets: None,
    recognizer: MockFoodRecognizer,
) -> None:
    """Kısmi – kalan kısım M7 (topluluk); Test_Design §0.5."""
    recognizer.error = ConnectionError("servis erişilemiyor")
    assert register(client).status_code == 201
    response = upload(client, jpeg_bytes())
    assert response.status_code == 503
    assert response.json()["message"] == (
        "Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın."
    )
    # Metinle arama ve öğün kaydı çalışmaya devam eder (AC-03.4, NFR-09).
    search = client.get("/foods", params={"q": "pil"})
    assert search.status_code == 200
    assert "Pirinç pilavı" in [item["name"] for item in search.json()["items"]]
    assert add_meal(client, db_session).status_code == 201
    assert client.get("/meal-items").json()["totals"]["kcal"] == "260.0"
    assert meal_item_count(db_session) == 1
    # Su ve egzersiz (M3) AI servisinden bağımsızdır.
    assert add_water(client).status_code == 201
    assert client.get("/water-logs").json()["consumedMl"] == 250
    assert add_workout(client).json()["burnedKcal"] == 280
    assert client.get("/energy-balance").json()["netKcal"] == "-20.0"
    # Uzman listesi, abone olma ve iptal (M5, FR-11, FR-12) AI servisinden bağımsızdır.
    expert = approved_expert(db_session)
    assert [e["id"] for e in client.get("/experts").json()["experts"]] == [expert.id]
    created = subscribe(client, expert.id)
    assert created.status_code == 201
    cancelled = client.post(f"/subscriptions/{created.json()['id']}/cancel")
    assert cancelled.json()["status"] == "CANCELLED"
    # Servis kapalıyken yeni istekler de hızlıca anlaşılır hata alır; uygulama çökmez.
    assert upload(client, jpeg_bytes()).status_code == 503
    assert client.get("/health").status_code == 200
