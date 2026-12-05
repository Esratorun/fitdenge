"""NFR-02 zaman aşımı (mock servisle) – TC-N-03; V-05, SRS 5.3 (Test_Design §7).

Mock servis 15 sn bekletir; istek 10 sn'de sonlanır ve zaman aşımı mesajı döner. Mock'un arka
plan iş parçacığı test sonunda serbest bırakılır (gerçek 15 sn beklenmez).
NFR-02'nin "%90'ı 5 sn" ölçümü gerçek servisle TC-N-02'dir (30 fotoğraf).
"""

import threading
import time

import pytest
from fastapi.testclient import TestClient

from fitdenge.services.food_recognizer import MockFoodRecognizer
from tests.factories import jpeg_bytes, register, upload

pytestmark = pytest.mark.nfr


def test_tc_n_03_mock_15_sn(
    client: TestClient, foods: None, recognizer: MockFoodRecognizer
) -> None:
    release = threading.Event()
    recognizer.candidates = MockFoodRecognizer(candidates=[("Elma", "0.9")]).candidates
    recognizer.delay_seconds = 15
    recognizer.sleep = release.wait  # type: ignore[assignment]
    assert register(client).status_code == 201
    try:
        started = time.monotonic()
        response = upload(client, jpeg_bytes())
        elapsed = time.monotonic() - started
    finally:
        release.set()
    assert response.status_code == 504
    assert response.json() == {
        "code": "TIMEOUT",
        "message": (
            "Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın."
        ),
        "fieldErrors": {},
    }
    # İstek 10 sn'de sonlanır (15 sn beklenmez).
    assert 10 <= elapsed < 11, elapsed
    assert recognizer.calls  # Servis çağrıldı, yanıtı beklenmedi.
