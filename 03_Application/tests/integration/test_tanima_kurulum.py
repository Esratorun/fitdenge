"""Gerçek tanıyıcının kurulumu (istek atılmaz) – CO-04, SRS 5.3, V-03, FR-04."""

from typing import Any

import pytest

from fitdenge.config import Settings
from fitdenge.services.food_recognizer import build_food_recognizer, food_names_loader
from fitdenge.services.gemini_recognizer import GeminiFoodRecognizer

pytestmark = pytest.mark.integration

FAKE_KEY = "test-anahtari-gercek-degil"


def test_co04_anahtar_varsa_gemini_ayarlardaki_model_ve_zaman_asimiyla_kurulur(
    engine: Any,
) -> None:
    from fitdenge.db import create_session_factory

    settings = Settings(
        _env_file=None, ai_service_api_key=FAKE_KEY, ai_model="gemini-x", ai_timeout_seconds=7
    )
    recognizer = build_food_recognizer(settings, create_session_factory(engine))
    assert isinstance(recognizer, GeminiFoodRecognizer)
    assert recognizer.model == "gemini-x"
    assert recognizer.names() == []  # Boş test veritabanı
    assert FAKE_KEY not in repr(settings)


def test_v03_besin_adlari_veritabanindan_alfabetik_okunur(
    engine: Any, db_session: Any, foods: None
) -> None:
    from fitdenge.db import create_session_factory

    names = food_names_loader(create_session_factory(engine))()
    assert len(names) == 285
    assert "Pirinç pilavı" in names and names == sorted(names)
