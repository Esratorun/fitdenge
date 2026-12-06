"""FR-09 uzman alanları – TC-U-78..TC-U-83, V-27, V-28 (Test_Design §2.14, §8).

* V-27: uzmanlık alanı kırpılarak 1-100 karakter; yalnızca boşluk boş sayılır. Özgeçmiş de
  kırpılarak sayılır (50-1000); kırpılmış değer saklanır.
* V-28: aylık ücret 100-10000 TL, en fazla iki ondalık; 3+ ondalık yuvarlanmaz, reddedilir;
  ondalık ayırıcı yalnızca nokta. Decimal olarak işlenir.
"""

from decimal import Decimal
from typing import Any

import pytest
from pydantic import ValidationError

from fitdenge.services.experts import (
    BIO_LENGTH,
    FEE_PLACES,
    FEE_RANGE,
    SPECIALTY_REQUIRED,
    SPECIALTY_TOO_LONG,
    ExpertFields,
    check_bio,
    check_fee,
    check_specialty,
)
from tests.factories import BASE_EXPERT_FIELDS

pytestmark = pytest.mark.unit


def _fields(**changes: Any) -> ExpertFields:
    return ExpertFields.model_validate({**BASE_EXPERT_FIELDS, **changes})


def _error(**changes: Any) -> tuple[str, str]:
    with pytest.raises(ValidationError) as raised:
        _fields(**changes)
    errors = raised.value.errors()
    assert len(errors) == 1
    return str(errors[0]["loc"][0]), errors[0]["msg"]


# --- V-27 uzmanlık alanı -------------------------------------------------------------------
@pytest.mark.parametrize("value", ["", " ", "   \t  "])
def test_v27_uzmanlik_bos_veya_yalniz_bosluk_ret(value: str) -> None:
    with pytest.raises(ValueError, match=SPECIALTY_REQUIRED):
        check_specialty(value)


@pytest.mark.parametrize("length", [1, 100])
def test_v27_uzmanlik_1_ve_100_karakter_kabul(length: int) -> None:
    assert check_specialty("a" * length) == "a" * length


def test_v27_uzmanlik_101_karakter_ret() -> None:
    with pytest.raises(ValueError, match=SPECIALTY_TOO_LONG):
        check_specialty("a" * 101)


def test_v27_uzmanlik_kirpilarak_sayilir_ve_kirpilmis_saklanir() -> None:
    assert check_specialty("  " + "a" * 100 + "  ") == "a" * 100
    assert _fields(specialtyDescription="  Klinik beslenme ").specialty_description == (
        "Klinik beslenme"
    )


# --- FR-09 / V-27 özgeçmiş -----------------------------------------------------------------
def test_tc_u_78_ozgecmis_49_karakter_ret() -> None:
    assert _error(bio="a" * 49) == ("bio", f"Value error, {BIO_LENGTH}")


@pytest.mark.parametrize("length", [50, 1000])
def test_tc_u_79_ozgecmis_50_ve_1000_karakter_kabul(length: int) -> None:
    assert len(_fields(bio="a" * length).bio) == length


def test_tc_u_80_ozgecmis_1001_karakter_ret() -> None:
    assert _error(bio="a" * 1001) == ("bio", f"Value error, {BIO_LENGTH}")


def test_v27_ozgecmis_60_bosluk_ret() -> None:
    with pytest.raises(ValueError, match=BIO_LENGTH):
        check_bio(" " * 60)


def test_v27_ozgecmis_kirpilarak_sayilir() -> None:
    """49 karakter + çevresinde boşluk: kırpılınca 49 → ret; 50 + boşluk → kırpılmış 50 saklanır."""
    with pytest.raises(ValueError, match=BIO_LENGTH):
        check_bio("   " + "a" * 49 + "   ")
    assert check_bio("  " + "a" * 50 + "\n") == "a" * 50


# --- FR-09 / V-28 aylık ücret --------------------------------------------------------------
@pytest.mark.parametrize("value", ["99", "99.99"])
def test_tc_u_81_ucret_99_tl_ret(value: str) -> None:
    assert _error(monthlyFee=value) == ("monthlyFee", f"Value error, {FEE_RANGE}")


@pytest.mark.parametrize(
    ("value", "stored"),
    [
        ("100", "100.00"),
        ("100.00", "100.00"),
        ("10000", "10000.00"),
        ("10000.00", "10000.00"),
        ("750.5", "750.50"),
    ],
)
def test_tc_u_82_v28_ucret_100_ve_10000_tl_kabul(value: str, stored: str) -> None:
    fee = _fields(monthlyFee=value).monthly_fee
    assert isinstance(fee, Decimal)
    assert str(fee) == stored


@pytest.mark.parametrize("value", ["10001", "10000.01"])
def test_tc_u_83_ucret_10001_tl_ret(value: str) -> None:
    assert _error(monthlyFee=value) == ("monthlyFee", f"Value error, {FEE_RANGE}")


@pytest.mark.parametrize("value", ["750.555", "100.001"])
def test_v28_uc_ondalik_yuvarlanmaz_reddedilir(value: str) -> None:
    assert _error(monthlyFee=value) == ("monthlyFee", f"Value error, {FEE_PLACES}")


@pytest.mark.parametrize("value", ["750,50", "yedi yüz", "", "NaN", "Infinity"])
def test_v28_sayi_olmayan_ve_virgullu_deger_ret(value: str) -> None:
    field, _message = _error(monthlyFee=value)
    assert field == "monthlyFee"


def test_v28_check_fee_decimal_doner_float_yok() -> None:
    assert check_fee(Decimal("750")) == Decimal("750.00")
    with pytest.raises(ValueError, match=FEE_RANGE):
        check_fee(Decimal("NaN"))
