"""FoodRecognizer arabirimi ve mock – CO-04, SRS 5.3, V-05, CLAUDE.md kural 6."""

from decimal import Decimal
from types import SimpleNamespace

import pytest

from fitdenge.core.errors import ServiceUnavailableError
from fitdenge.services.food_recognizer import (
    FoodCandidate,
    FoodRecognizer,
    MockFoodRecognizer,
    RecognizerError,
    RecognizerTimeoutError,
    get_food_recognizer,
)

pytestmark = pytest.mark.unit

IMAGE = b"\xff\xd8\xff\xe0 sahte-jpg"


def test_co04_mock_aday_listesini_skorlariyla_dondurur() -> None:
    """AC-03.1 verisi: 0.82, 0.55, 0.20 skorlu üç aday (eşik BR-11 M2'de uygulanır)."""
    mock = MockFoodRecognizer(
        candidates=[("Mercimek çorbası", "0.82"), ("Ezogelin çorbası", "0.55"), ("Humus", "0.20")]
    )
    result = mock.recognize(IMAGE)
    assert result == [
        FoodCandidate("Mercimek çorbası", Decimal("0.82")),
        FoodCandidate("Ezogelin çorbası", Decimal("0.55")),
        FoodCandidate("Humus", Decimal("0.20")),
    ]
    assert all(isinstance(item.score, Decimal) for item in result)
    assert mock.calls == [IMAGE]


def test_co04_mock_foodcandidate_nesnesini_de_kabul_eder() -> None:
    candidate = FoodCandidate("Pirinç pilavı", Decimal("0.40"))
    assert MockFoodRecognizer(candidates=[candidate]).recognize(IMAGE) == [candidate]


def test_co04_mock_bos_liste_dondurebilir() -> None:
    assert MockFoodRecognizer().recognize(IMAGE) == []


def test_co04_mock_gecikmeyi_ayarlanabilir_bekleme_ile_uygular() -> None:
    """TC-N-03 için altyapı: 15 sn gecikme gerçek bekleme olmadan ölçülebilir."""
    waited: list[float] = []
    mock = MockFoodRecognizer(candidates=[("Elma", "0.9")], delay_seconds=15, sleep=waited.append)
    assert mock.recognize(IMAGE)[0].name == "Elma"
    assert waited == [15]


def test_co04_mock_gecikme_yoksa_beklemez() -> None:
    waited: list[float] = []
    MockFoodRecognizer(sleep=waited.append).recognize(IMAGE)
    assert waited == []


@pytest.mark.parametrize("error", [RecognizerError("servis kapalı"), RecognizerTimeoutError()])
def test_co04_mock_ayarlanan_hatayi_firlatir(error: Exception) -> None:
    mock = MockFoodRecognizer(candidates=[("Elma", "0.9")], error=error)
    with pytest.raises(type(error)):
        mock.recognize(IMAGE)
    assert mock.calls == [IMAGE]


def test_co04_zaman_asimi_hatasi_servis_hatasinin_alt_turudur() -> None:
    assert issubclass(RecognizerTimeoutError, RecognizerError)


def test_co04_mock_arabirimi_saglar() -> None:
    assert isinstance(MockFoodRecognizer(), FoodRecognizer)


@pytest.mark.parametrize("score", ["-0.01", "1.01"])
def test_co04_guven_skoru_0_1_disinda_reddedilir(score: str) -> None:
    with pytest.raises(ValueError):
        FoodCandidate("Elma", Decimal(score))


@pytest.mark.parametrize("score", ["0", "1", "0.40"])
def test_co04_guven_skoru_sinirlari_kabul_edilir(score: str) -> None:
    assert FoodCandidate("Elma", Decimal(score)).score == Decimal(score)


def test_co04_guven_skoru_float_olamaz() -> None:
    with pytest.raises(TypeError):
        FoodCandidate("Elma", 0.5)  # type: ignore[arg-type]


def test_co04_aday_adi_bos_olamaz() -> None:
    with pytest.raises(ValueError):
        FoodCandidate("  ", Decimal("0.5"))


def _request_with(recognizer: object) -> SimpleNamespace:
    return SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(food_recognizer=recognizer)))


def test_v05_taniyici_yoksa_bagimlilik_503_firlatir() -> None:
    with pytest.raises(ServiceUnavailableError) as info:
        get_food_recognizer(_request_with(None))  # type: ignore[arg-type]
    assert info.value.status_code == 503


def test_co04_bagimlilik_uygulamaya_verilen_taniyiciyi_dondurur() -> None:
    mock = MockFoodRecognizer()
    assert get_food_recognizer(_request_with(mock)) is mock  # type: ignore[arg-type]
