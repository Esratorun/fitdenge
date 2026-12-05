"""Gemini adaptörü (sahte istemciyle) – CO-04, SRS 5.3, FR-04, NFR-02, V-03, V-05, BR-12.

Gerçek servise istek atılmaz: SDK istemcisinin yerine ``generate_content`` çağrısını kaydeden
sahte bir istemci verilir. Gerçek servis testi ``tests/integration/test_gercek_ai.py``'dedir
(``gercek_ai`` işareti; anahtar yoksa atlanır).
"""

import logging
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest
from google.genai import types

from fitdenge.config import Settings
from fitdenge.services.food_recognizer import (
    FoodCandidate,
    RecognizerError,
    RecognizerTimeoutError,
    build_food_recognizer,
)
from fitdenge.services.gemini_recognizer import (
    MAX_CANDIDATES,
    GeminiFoodRecognizer,
    build_prompt,
    is_timeout,
    parse_candidates,
    response_schema,
)
from tests.factories import jpeg_bytes, png_bytes

pytestmark = pytest.mark.unit

NAMES = ["Elma", "Mercimek çorbası", "Muz"]
FAKE_KEY = "test-anahtari-gercek-degil"


class FakeModels:
    def __init__(self, text: str | None = None, error: Exception | None = None) -> None:
        self.text, self.error = text, error
        self.calls: list[dict[str, Any]] = []

    def generate_content(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        if self.error is not None:
            raise self.error
        return SimpleNamespace(text=self.text)


def _recognizer(models: FakeModels, names_calls: list[int] | None = None) -> GeminiFoodRecognizer:
    def names() -> list[str]:
        if names_calls is not None:
            names_calls.append(1)
        return NAMES

    return GeminiFoodRecognizer(
        api_key=FAKE_KEY,
        model="gemini-test",
        food_names=names,
        timeout_seconds=10,
        client=SimpleNamespace(models=models),
    )


def test_fr04_gemini_istegi_fotograf_besin_listesi_ve_json_semasi_ile_gider() -> None:
    models = FakeModels('[{"name": "Elma", "score": 0.91}, {"name": "Muz", "score": 0.3}]')
    result = _recognizer(models).recognize(jpeg_bytes(100))
    assert result == [FoodCandidate("Elma", Decimal("0.91")), FoodCandidate("Muz", Decimal("0.3"))]
    assert all(isinstance(c.score, Decimal) for c in result)  # BR-12: float yok
    call = models.calls[0]
    assert call["model"] == "gemini-test"
    image, prompt = call["contents"]
    assert image.inline_data.mime_type == "image/jpeg"
    assert "Elma\nMercimek çorbası\nMuz" in prompt
    config = call["config"]
    assert config.response_mime_type == "application/json"
    assert config.response_schema.max_items == MAX_CANDIDATES == 5
    # Ad listesi yönergede; şemada enum yok (285 adlık enum 400 verdi, NFR-03 ön denemesi).
    assert config.response_schema.items.properties["name"].enum is None
    assert config.temperature == 0
    # NFR-02: sınıflandırma için düşünme en aza indirilir (model kararı, STP §6).
    assert config.thinking_config.thinking_level == types.ThinkingLevel.MINIMAL


def test_fr04_png_fotograf_png_turuyle_gonderilir() -> None:
    models = FakeModels("[]")
    assert _recognizer(models).recognize(png_bytes(100)) == []
    assert models.calls[0]["contents"][0].inline_data.mime_type == "image/png"


def test_v03_besin_adlari_bir_kez_okunur() -> None:
    calls: list[int] = []
    recognizer = _recognizer(FakeModels("[]"), calls)
    recognizer.recognize(jpeg_bytes(10))
    recognizer.recognize(jpeg_bytes(10))
    assert calls == [1]


def test_fr04_yanit_en_fazla_5_aday_bozuk_ogeler_atlanir() -> None:
    text = (
        '[{"name": "A", "score": 0.9}, {"name": "B", "score": 1}, {"name": "C", "score": 0},'
        ' {"name": "", "score": 0.5}, {"name": "D", "score": 1.5}, {"name": "E", "score": "x"},'
        ' "metin", {"score": 0.4}, {"name": "F", "score": 0.2}, {"name": "G", "score": 0.1},'
        ' {"name": "H", "score": 0.05}]'
    )
    assert [c.name for c in parse_candidates(text)] == ["A", "B", "C", "F", "G"]


@pytest.mark.parametrize("text", ["", None, "{bozuk", '{"name": "Elma"}'])
def test_v05_cozulemeyen_yanit_servis_hatasidir(text: str | None) -> None:
    with pytest.raises(RecognizerError):
        parse_candidates(text)


class ReadTimeout(Exception):  # noqa: N818 – httpx adıyla aynı olmalı (is_timeout)
    """httpx/httpx2 ReadTimeout benzeri."""


def test_v05_zaman_asimi_504_turune_diger_hatalar_503_turune_cevrilir(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.WARNING), pytest.raises(RecognizerTimeoutError):
        _recognizer(FakeModels(error=ReadTimeout(FAKE_KEY))).recognize(jpeg_bytes(10))
    api_error = RuntimeError(f"401 anahtar geçersiz: {FAKE_KEY}")
    api_error.code = 401  # type: ignore[attr-defined]
    with caplog.at_level(logging.WARNING), pytest.raises(RecognizerError) as raised:
        _recognizer(FakeModels(error=api_error)).recognize(jpeg_bytes(10))
    assert not isinstance(raised.value, RecognizerTimeoutError)
    # Anahtar ve hata metni log'a yazılmaz; yalnızca tür ve HTTP kodu.
    assert FAKE_KEY not in caplog.text
    assert "RuntimeError (401)" in caplog.text
    assert "ReadTimeout (None)" in caplog.text


def test_v05_timeout_tespiti_sinif_adindan() -> None:
    assert is_timeout(ReadTimeout())
    assert not is_timeout(ValueError())


def test_fr04_prompt_ve_sema_genel_besin_listesinden_kurulur() -> None:
    prompt = build_prompt(["Elma"])
    assert "en fazla 5" in prompt and prompt.endswith("Elma")
    schema = response_schema()
    assert schema.type == types.Type.ARRAY
    assert schema.items.required == ["name", "score"]


def test_fr04_sema_gemini_durum_sinirini_asan_kisit_icermez() -> None:
    # Gemini 400 "too many states for serving": uzun enum ve sayı sınırları kullanılmaz;
    # ad (V-03) ve skor aralığı sunucuda denetlenir (NFR-03 ön denemesi, 05.12.2026).
    props = response_schema().items.properties
    assert props["name"].enum is None
    assert props["score"].minimum is None and props["score"].maximum is None


def test_co04_anahtar_yoksa_tanima_servisi_kurulmaz() -> None:
    assert build_food_recognizer(Settings(_env_file=None, ai_service_api_key=None), None) is None


def test_co04_varsayilan_model_ayari() -> None:
    assert Settings(_env_file=None).ai_model == "gemini-3.5-flash-lite"
