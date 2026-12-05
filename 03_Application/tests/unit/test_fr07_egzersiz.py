"""FR-07 egzersiz alanları (EP + BVA) – TC-U-38..TC-U-43; AC-05.3, NFR-06, V-14
(Test_Design §2.5).
"""

import pytest
from pydantic import ValidationError

from fitdenge.api.tracking_schemas import WorkoutCreate
from fitdenge.services.workouts import DURATION_RANGE_MESSAGE, KCAL_RANGE_MESSAGE

pytestmark = pytest.mark.unit


def _workout(**changes: object) -> WorkoutCreate:
    return WorkoutCreate.model_validate({"workoutType": "RUNNING", "durationMin": 30, **changes})


def _error(**changes: object) -> tuple[str, str]:
    with pytest.raises(ValidationError) as info:
        _workout(**changes)
    error = info.value.errors()[0]
    return str(error["loc"][0]), str(error["ctx"]["error"])


def test_tc_u_38_sure_0_dk() -> None:
    assert DURATION_RANGE_MESSAGE == "Süre 1-600 dakika arasında olmalı"
    assert _error(durationMin=0) == ("durationMin", DURATION_RANGE_MESSAGE)


@pytest.mark.parametrize("minutes", [1, 2, 599, 600])
def test_tc_u_39_sure_1_2_599_600(minutes: int) -> None:
    assert _workout(durationMin=minutes).duration_min == minutes


def test_tc_u_40_sure_601_dk() -> None:
    """AC-05.3: "Süre 1-600 dakika arasında olmalı" birebir."""
    assert _error(durationMin=601) == ("durationMin", DURATION_RANGE_MESSAGE)


def test_tc_u_41_kalori_1_kcal() -> None:
    """Kalori −1 → ret (alan: burnedKcal)."""
    assert _error(burnedKcal=-1) == ("burnedKcal", KCAL_RANGE_MESSAGE)


@pytest.mark.parametrize("kcal", [0, 1, 2999, 3000])
def test_tc_u_42_kalori_0_1_2999_3000(kcal: int) -> None:
    assert _workout(burnedKcal=kcal).burned_kcal == kcal


def test_tc_u_43_kalori_3001_kcal() -> None:
    assert _error(burnedKcal=3001) == ("burnedKcal", KCAL_RANGE_MESSAGE)


@pytest.mark.parametrize(("field", "value"), [("durationMin", True), ("burnedKcal", False)])
def test_fr07_bool_deger_reddedilir(field: str, value: bool) -> None:
    """V-14: JSON true/false tam sayıya çevrilmez."""
    with pytest.raises(ValidationError):
        _workout(**{field: value})


def test_fr07_kalori_verilmezse_bos_kalir() -> None:
    """UC-02 adım 5: kalori verilmezse önerilen değer kaydedilir (servis doldurur)."""
    assert _workout().burned_kcal is None
