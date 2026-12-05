"""FR-06 su takibi (EP + BVA) – TC-U-29..TC-U-37; AC-04.1, AC-04.3, NFR-06, V-12, V-22
(Test_Design §2.4).
"""

import pytest
from pydantic import ValidationError

from fitdenge.api.tracking_schemas import WaterGoalUpdate
from fitdenge.services.calculation import water_progress
from fitdenge.services.water import GLASS_RANGE_MESSAGE, GOAL_RANGE_MESSAGE

pytestmark = pytest.mark.unit


def _field_error(**body: object) -> tuple[str, str]:
    with pytest.raises(ValidationError) as info:
        WaterGoalUpdate.model_validate(body)
    error = info.value.errors()[0]
    return str(error["loc"][0]), str(error["ctx"]["error"]) if "ctx" in error else error["msg"]


def test_tc_u_29_su_hedefi_499_ml() -> None:
    """AC-04.3: 499 → ret; "Su hedefi 500-5000 ml arasında olmalı" birebir."""
    assert GOAL_RANGE_MESSAGE == "Su hedefi 500-5000 ml arasında olmalı"
    assert _field_error(dailyGoalMl=499) == ("dailyGoalMl", GOAL_RANGE_MESSAGE)


@pytest.mark.parametrize("goal", [500, 501, 4999, 5000])
def test_tc_u_30_su_hedefi_500_501_4999(goal: int) -> None:
    assert WaterGoalUpdate.model_validate({"dailyGoalMl": goal}).daily_goal_ml == goal


def test_tc_u_31_su_hedefi_5001_ml() -> None:
    assert _field_error(dailyGoalMl=5001) == ("dailyGoalMl", GOAL_RANGE_MESSAGE)


def test_tc_u_32_bardak_99_ml() -> None:
    """Ret; alan: bardak boyutu (glassSizeMl)."""
    assert _field_error(dailyGoalMl=2000, glassSizeMl=99) == ("glassSizeMl", GLASS_RANGE_MESSAGE)


@pytest.mark.parametrize("glass", [100, 101, 999, 1000])
def test_tc_u_33_bardak_100_101_999_1000(glass: int) -> None:
    body = {"dailyGoalMl": 2000, "glassSizeMl": glass}
    assert WaterGoalUpdate.model_validate(body).glass_size_ml == glass


def test_tc_u_34_bardak_1001_ml() -> None:
    assert _field_error(dailyGoalMl=2000, glassSizeMl=1001) == ("glassSizeMl", GLASS_RANGE_MESSAGE)


def test_tc_u_35_bardak_boyutu_belirtilmemis() -> None:
    """Bardak boyutu verilmezse 250 ml."""
    assert WaterGoalUpdate.model_validate({"dailyGoalMl": 2000}).glass_size_ml == 250


def test_tc_u_36_hedef_2000_icilen_1250_1() -> None:
    """AC-04.1: hedef 2000, içilen 1250 + 250 → 1500 ml, %75."""
    consumed = 1250 + 250
    assert consumed == 1500
    assert water_progress(consumed, 2000) == 75


def test_tc_u_37_hedef_2000_icilen_2250_hedef() -> None:
    """V-12: en fazla %100 gösterilir; 1250/2000 = 62.5 → %63 (half-up)."""
    assert water_progress(2250, 2000) == 100
    assert water_progress(1250, 2000) == 63


@pytest.mark.parametrize("value", [True, "abc", 2000.5])
def test_fr06_su_hedefi_tam_sayi_olmayan_deger_reddedilir(value: object) -> None:
    """NFR-06: bool, metin ve kesirli değer hedef olarak kabul edilmez."""
    with pytest.raises(ValidationError):
        WaterGoalUpdate.model_validate({"dailyGoalMl": value})
