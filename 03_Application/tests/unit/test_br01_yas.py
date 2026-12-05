"""BR-01 yaş sınırı (BVA, T0 = 08.12.2026) – TC-U-17..19; FR-01, AC-01.3 (Test_Design §2.1)."""

from datetime import date

import pytest

from fitdenge.core.clock import FixedClock, today
from fitdenge.core.errors import ValidationAppError
from fitdenge.services.registration import (
    UNDERAGE_MESSAGE,
    age_on,
    is_adult,
    validate_registration,
)
from tests.conftest import T0
from tests.factories import registration

pytestmark = pytest.mark.unit

BUGUN = today(FixedClock(T0))


def test_br01_bugun_saatten_gelir_08_12_2026() -> None:
    assert date(2026, 12, 8) == BUGUN


def test_tc_u_17_dogum_07_12_2008_18() -> None:
    """18. doğum günü dün → kabul."""
    assert is_adult(date(2008, 12, 7), BUGUN)
    data = validate_registration(registration(birthDate="2008-12-07"), today=BUGUN)
    assert data.birth_date == date(2008, 12, 7)


def test_tc_u_18_dogum_08_12_2008_18() -> None:
    """18. doğum günü bugün → kabul (18 yaş doldu)."""
    assert age_on(date(2008, 12, 8), BUGUN) == 18
    assert is_adult(date(2008, 12, 8), BUGUN)
    validate_registration(registration(birthDate="2008-12-08"), today=BUGUN)


def test_tc_u_19_dogum_09_12_2008_18() -> None:
    """18. doğum günü yarın → ret; AC-01.3 mesajı birebir."""
    assert age_on(date(2008, 12, 9), BUGUN) == 17
    assert not is_adult(date(2008, 12, 9), BUGUN)
    with pytest.raises(ValidationAppError) as raised:
        validate_registration(registration(birthDate="2008-12-09"), today=BUGUN)
    assert raised.value.status_code == 400
    assert raised.value.message == "18 yaşından küçükler kayıt olamaz"
    assert raised.value.field_errors == {"birthDate": UNDERAGE_MESSAGE}


def test_br01_gelecek_tarihli_dogum_da_reddedilir() -> None:
    with pytest.raises(ValidationAppError) as raised:
        validate_registration(registration(birthDate="2030-01-01"), today=BUGUN)
    assert raised.value.field_errors == {"birthDate": UNDERAGE_MESSAGE}


def test_br01_baska_alan_hatasi_varken_genel_mesaj_ac_metni_olmaz() -> None:
    # Birden çok alan hatasında genel mesaj genel doğrulama mesajıdır; AC-01.3 alanın yanında.
    with pytest.raises(ValidationAppError) as raised:
        validate_registration(registration(birthDate="2008-12-09", heightCm=99), today=BUGUN)
    assert raised.value.message != UNDERAGE_MESSAGE
    assert raised.value.field_errors["birthDate"] == UNDERAGE_MESSAGE
    assert "heightCm" in raised.value.field_errors


# V-20 (BR-01 temkinli yorum; PR #3 onay notu 1): 29 Şubat doğumlu kişi, artık yıl olmayan
# yıllarda 18 yaşını 1 Mart'ta doldurmuş sayılır. 29.02.2008 → 18. doğum günü 2026'da
# (artık yıl değil): 28.02.2026 ret, 01.03.2026 kabul.
DOGUM_29_SUBAT = "2008-02-29"


def test_br01_v20_29_subat_dogumlu_28_subatta_18_yasini_doldurmamis() -> None:
    bugun = date(2026, 2, 28)
    assert age_on(date(2008, 2, 29), bugun) == 17
    assert not is_adult(date(2008, 2, 29), bugun)
    with pytest.raises(ValidationAppError) as raised:
        validate_registration(registration(birthDate=DOGUM_29_SUBAT), today=bugun)
    assert raised.value.field_errors == {"birthDate": UNDERAGE_MESSAGE}


def test_br01_v20_29_subat_dogumlu_1_martta_18_yasini_doldurmus() -> None:
    bugun = date(2026, 3, 1)
    assert age_on(date(2008, 2, 29), bugun) == 18
    assert is_adult(date(2008, 2, 29), bugun)
    data = validate_registration(registration(birthDate=DOGUM_29_SUBAT), today=bugun)
    assert data.birth_date == date(2008, 2, 29)
