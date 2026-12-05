"""Tanıma çağrısının zaman aşımı ve hata dönüşümü – NFR-02, NFR-09, SRS 5.3, V-05.

Ayrıntılı uç nokta testleri: TC-I-32, TC-I-33 (integration/test_srs62_fotograf.py), TC-N-03.
"""

import logging
import threading

import pytest

from fitdenge.core.errors import GatewayTimeoutError, ServiceUnavailableError
from fitdenge.services.food_recognition import (
    TIMEOUT_MESSAGE,
    UNAVAILABLE_MESSAGE,
    recognize_with_timeout,
)
from fitdenge.services.food_recognizer import (
    FoodCandidate,
    MockFoodRecognizer,
    RecognizerError,
    RecognizerTimeoutError,
)

pytestmark = pytest.mark.unit

IMAGE = b"\xff\xd8\xff\xe0 sahte"


def test_nfr02_sure_icinde_yanit_adaylari_dondurur() -> None:
    mock = MockFoodRecognizer(candidates=[("Elma", "0.9")])
    assert recognize_with_timeout(mock, IMAGE, 1) == [FoodCandidate("Elma", "0.9")]
    assert mock.calls == [IMAGE]


def test_nfr02_sure_asiminda_504_ve_cagri_beklenmez() -> None:
    release = threading.Event()
    mock = MockFoodRecognizer(candidates=[("Elma", "0.9")], delay_seconds=30, sleep=release.wait)
    try:
        with pytest.raises(GatewayTimeoutError) as raised:
            recognize_with_timeout(mock, IMAGE, 0.05)
    finally:
        release.set()
    assert raised.value.status_code == 504
    assert raised.value.message == TIMEOUT_MESSAGE


def test_v05_servisin_kendi_zaman_asimi_504() -> None:
    mock = MockFoodRecognizer(error=RecognizerTimeoutError())
    with pytest.raises(GatewayTimeoutError):
        recognize_with_timeout(mock, IMAGE, 1)


@pytest.mark.parametrize("error", [RecognizerError(), ConnectionError("ağ"), ValueError("x")])
def test_v05_nfr09_servis_hatasi_503_ayrinti_yalnizca_logda(
    error: Exception, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.ERROR), pytest.raises(ServiceUnavailableError) as raised:
        recognize_with_timeout(MockFoodRecognizer(error=error), IMAGE, 1)
    assert raised.value.status_code == 503
    assert raised.value.message == UNAVAILABLE_MESSAGE
    assert type(error).__name__ in caplog.text
