"""FR-13 mesaj uzunluğu ve M6 oda girdileri – TC-U-75, TC-U-76, TC-U-77; UC-05 7a, NFR-06,
V-37, V-39, V-40 (Test_Design §2.10, §8).

Mesaj kırpılarak 1-1000 karakterdir (yalnız boşluk boş sayılır). Program maddesi kırpılarak
1-200 karakter, her günde 1-10 madde (V-37). Günlük özet notu isteğe bağlı, kırpılarak 0-500
(V-40). Program türü istekte gönderilemez (V-39).
"""

import pytest
from pydantic import ValidationError

from fitdenge.api.room_schemas import (
    DailySummaryCreate,
    MessageCreate,
    ProgramDayIn,
    ProgramUpdate,
    check_message,
)

pytestmark = pytest.mark.unit

MESSAGE_LENGTH = "Mesaj 1-1000 karakter olmalı"


def _errors(exc: pytest.ExceptionInfo[ValidationError]) -> dict[str, str]:
    return {
        ".".join(str(p) for p in error["loc"]): error["msg"].removeprefix("Value error, ")
        for error in exc.value.errors()
    }


@pytest.mark.parametrize("body", ["", "   ", "\n\t"])
def test_tc_u_75_mesaj_0_karakter(body: str) -> None:
    """UC-05 7a: 0 karakter (yalnız boşluk dahil) reddedilir."""
    with pytest.raises(ValueError, match=MESSAGE_LENGTH):
        check_message(body)
    with pytest.raises(ValidationError) as exc:
        MessageCreate.model_validate({"body": body})
    assert _errors(exc) == {"body": MESSAGE_LENGTH}


@pytest.mark.parametrize("length", [1, 1000])
def test_tc_u_76_mesaj_1_1000_karakter(length: int) -> None:
    """FR-13 sınırları kabul; kenar boşlukları kırpılır (sayılmaz)."""
    body = "a" * length
    assert check_message(body) == body
    assert MessageCreate.model_validate({"body": f"  {body}  "}).body == body


def test_tc_u_77_mesaj_1001_karakter() -> None:
    with pytest.raises(ValidationError) as exc:
        MessageCreate.model_validate({"body": "a" * 1001})
    assert _errors(exc) == {"body": MESSAGE_LENGTH}


def test_nfr06_mesaj_metni_degistirilmeden_saklanir() -> None:
    """NFR-06: HTML/script metni olduğu gibi kabul edilir; arayüz işlemeden gösterir."""
    text = "<script>alert(1)</script>"
    assert MessageCreate.model_validate({"body": text}).body == text


# --- V-37 program maddeleri --------------------------------------------------------------------
@pytest.mark.parametrize("count", [1, 10])
def test_v37_gunde_1_ve_10_madde_kabul(count: int) -> None:
    day = ProgramDayIn.model_validate({"date": "2026-12-08", "items": ["Yürüyüş"] * count})
    assert len(day.items) == count


@pytest.mark.parametrize("count", [0, 11])
def test_v37_gunde_0_ve_11_madde_ret(count: int) -> None:
    with pytest.raises(ValidationError) as exc:
        ProgramDayIn.model_validate({"date": "2026-12-08", "items": ["Yürüyüş"] * count})
    assert _errors(exc) == {"items": "Her günde 1-10 madde olmalı"}


@pytest.mark.parametrize(("text", "kept"), [("a", "a"), ("  " + "a" * 200 + " ", "a" * 200)])
def test_v37_madde_1_ve_200_karakter_kabul(text: str, kept: str) -> None:
    day = ProgramDayIn.model_validate({"date": "2026-12-08", "items": [text]})
    assert day.items == [kept]


@pytest.mark.parametrize("text", ["   ", "a" * 201])
def test_v37_madde_0_ve_201_karakter_ret(text: str) -> None:
    with pytest.raises(ValidationError) as exc:
        ProgramDayIn.model_validate({"date": "2026-12-08", "items": ["Yürüyüş", text]})
    assert _errors(exc) == {"items.1": "Madde 1-200 karakter olmalı"}


def test_v39_program_turu_istekte_alan_hatasi() -> None:
    """V-39: tür uzman türünden gelir; ``programType`` gönderilirse alan hatası."""
    with pytest.raises(ValidationError) as exc:
        ProgramUpdate.model_validate(
            {"startDate": "2026-12-08", "endDate": "2026-12-08", "days": [], "programType": "DIET"}
        )
    assert list(_errors(exc)) == ["programType"]


# --- V-40 günlük özet notu ---------------------------------------------------------------------
def test_v40_not_500_karakter_kabul_bos_ve_bosluk_saklanmaz() -> None:
    assert DailySummaryCreate.model_validate({"note": " " + "n" * 500 + " "}).note == "n" * 500
    assert DailySummaryCreate.model_validate({"note": "   "}).note is None
    assert DailySummaryCreate.model_validate({}).note is None


def test_v40_not_501_karakter_ret() -> None:
    with pytest.raises(ValidationError) as exc:
        DailySummaryCreate.model_validate({"note": "n" * 501})
    assert _errors(exc) == {"note": "Not en fazla 500 karakter olabilir"}


def test_v40_not_null_gonderilirse_bos_not() -> None:
    assert DailySummaryCreate.model_validate({"note": None}).note is None
