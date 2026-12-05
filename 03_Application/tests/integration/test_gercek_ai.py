"""Gerçek Gemini servisi – FR-04, SRS 5.3, CO-04 (``gercek_ai`` işareti).

Bu testler gerçek servise istek atar; ``AI_SERVICE_API_KEY`` (.env veya ortam) yoksa atlanır.
CI'da anahtar olmadığı için çalışmaz; otomatik testlerin tamamı MockFoodRecognizer kullanır.
Ölçüm amaçlı değildir (NFR-02/NFR-03 ölçümü: scripts/nfr03_on_deneme.py, TC-N-02, TC-N-04).
"""

from pathlib import Path

import pytest

from fitdenge.config import Settings
from fitdenge.db import create_session_factory
from fitdenge.services.food_recognition import read_photo, recognize_with_timeout
from fitdenge.services.food_recognizer import build_food_recognizer

REAL_SETTINGS = Settings()
PHOTO = (
    Path(__file__).resolve().parents[3]
    / "02_Test_Planning"
    / "Test_Data"
    / "nfr03_on_deneme"
    / "elma_1.jpg"
)

pytestmark = [
    pytest.mark.integration,
    pytest.mark.gercek_ai,
    pytest.mark.skipif(
        REAL_SETTINGS.ai_service_api_key is None, reason="AI_SERVICE_API_KEY tanımlı değil"
    ),
]


def test_fr04_gercek_servis_listedeki_adlarla_ve_0_1_skorla_yanit_verir(engine, foods) -> None:
    recognizer = build_food_recognizer(REAL_SETTINGS, create_session_factory(engine))
    assert recognizer is not None
    with PHOTO.open("rb") as stream:
        data = read_photo(stream)
    candidates = recognize_with_timeout(recognizer, data, REAL_SETTINGS.ai_timeout_seconds)
    names = set(recognizer.names())  # type: ignore[attr-defined]
    assert len(candidates) <= 5
    assert all(c.name in names and 0 <= c.score <= 1 for c in candidates)
