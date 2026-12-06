"""BR-07 yeniden başvuru karar tablosu – TC-U-87..TC-U-93; UC-03 2b, AC-06.3, V-08, V-11, V-25
(Test_Design §3.3); FR-10 gerekçe – TC-U-84..TC-U-86, AC-07.2, V-29 (Test_Design §2.14).

R1 PENDING var · R2 son başvuru APPROVED · R3 3 başvuru yapılmış · R4 ret + 7 takvim günü
dolmamış · R5 yeni başvuru. "Gün" Europe/Istanbul takvim günüdür (V-08).
"""

from datetime import date, datetime, timedelta

import pytest

from fitdenge.core.clock import ISTANBUL
from fitdenge.core.errors import ValidationAppError
from fitdenge.models import ApplicationStatus, ExpertApplication
from fitdenge.services.experts import (
    ALREADY_APPROVED_MESSAGE,
    LIMIT_REACHED_MESSAGE,
    PENDING_EXISTS_MESSAGE,
    REASON_TOO_SHORT_MESSAGE,
    check_reason,
    reapply_block,
    reapply_date,
)

pytestmark = pytest.mark.unit

REJECTED_AT = datetime(2026, 12, 1, 15, 0, tzinfo=ISTANBUL)  # TC-U-90..92


def _app(status: ApplicationStatus, decided_at: datetime | None = None) -> ExpertApplication:
    submitted = (decided_at or REJECTED_AT) - timedelta(days=2)
    return ExpertApplication(
        status=status,
        submitted_at=submitted,
        decided_at=decided_at,
        rejection_reason="Belge okunaklı değil." if status == ApplicationStatus.REJECTED else None,
    )


def _rejected(decided_at: datetime = REJECTED_AT) -> ExpertApplication:
    return _app(ApplicationStatus.REJECTED, decided_at)


def test_tc_u_87_r1_pending_varken_yeni_basvuru_409() -> None:
    block = reapply_block([_app(ApplicationStatus.PENDING)], date(2026, 12, 8))
    assert block is not None
    assert (block.status_code, block.code, block.message) == (
        409,
        "APPLICATION_PENDING",
        PENDING_EXISTS_MESSAGE,
    )


def test_tc_u_88_r2_approved_hesap_yeniden_basvuramaz_409() -> None:
    block = reapply_block([_app(ApplicationStatus.APPROVED, REJECTED_AT)], date(2026, 12, 20))
    assert block is not None
    assert (block.status_code, block.code, block.message) == (
        409,
        "ALREADY_APPROVED",
        ALREADY_APPROVED_MESSAGE,
    )


def test_tc_u_89_r3_uc_basvuru_sonrasi_hak_bitti_409() -> None:
    """Son ret 10 gün önce; 3 başvuru (ilk başvuru dahil, V-25) yapılmış."""
    last = datetime(2026, 11, 28, 10, 0, tzinfo=ISTANBUL)
    history = [_rejected(last), _rejected(last - timedelta(20)), _rejected(last - timedelta(40))]
    block = reapply_block(history, date(2026, 12, 8))
    assert block is not None
    assert (block.status_code, block.code, block.message) == (
        409,
        "APPLICATION_LIMIT",
        LIMIT_REACHED_MESSAGE,
    )
    assert LIMIT_REACHED_MESSAGE == "En fazla 3 başvuru yapılabilir; başvuru hakkınız bitti"


def test_tc_u_90_r4_ret_sonrasi_3_gun_tarih_gosterilir() -> None:
    """AC-06.3: ret 01.12.2026 15:00, deneme 04.12.2026 → 409; tarih 08.12.2026."""
    block = reapply_block([_rejected()], date(2026, 12, 4))
    assert block is not None
    assert (block.status_code, block.code) == (409, "REAPPLY_TOO_EARLY")
    assert block.message == "Yeniden başvuru 08.12.2026 tarihinden itibaren yapılabilir"
    assert reapply_date(_rejected()) == date(2026, 12, 8)


def test_tc_u_91_r4_siniri_6_takvim_gunu_409() -> None:
    """Deneme 07.12.2026 23:59 (Istanbul günü 07.12) → hâlâ 409 (V-25: ret + 6 → ret)."""
    on = datetime(2026, 12, 7, 23, 59, tzinfo=ISTANBUL).date()
    block = reapply_block([_rejected()], on)
    assert block is not None and block.code == "REAPPLY_TOO_EARLY"


def test_tc_u_92_r5_siniri_7_takvim_gunu_yeni_basvuru() -> None:
    """Deneme 08.12.2026 00:00, 1 ret → yeni PENDING başvuru yapılabilir (V-25: ret + 7 → kabul)."""
    on = datetime(2026, 12, 8, 0, 0, tzinfo=ISTANBUL).date()
    assert reapply_block([_rejected()], on) is None


def test_tc_u_93_r5_iki_ret_son_ret_arti_10_gun_ucuncu_basvuru() -> None:
    last = datetime(2026, 11, 28, 10, 0, tzinfo=ISTANBUL)
    history = [_rejected(last), _rejected(last - timedelta(20))]
    assert reapply_block(history, date(2026, 12, 8)) is None


def test_v08_ret_gunu_istanbul_takvim_gunuyle_hesaplanir() -> None:
    """UTC'de 30.11 21:30 = Istanbul 01.12 00:30 → yeniden başvuru 08.12 (07.12 değil)."""
    decided = datetime(2026, 12, 1, 0, 30, tzinfo=ISTANBUL)
    assert reapply_date(_rejected(decided)) == date(2026, 12, 8)


def test_reapply_date_yalnizca_rejected_icin() -> None:
    assert reapply_date(_app(ApplicationStatus.PENDING)) is None
    assert reapply_date(_app(ApplicationStatus.APPROVED, REJECTED_AT)) is None


def test_ilk_basvuruda_engel_yok() -> None:
    assert reapply_block([], date(2026, 12, 8)) is None


# --- FR-10 ret gerekçesi (V-29) ------------------------------------------------------------
@pytest.mark.parametrize(
    "reason",
    [
        None,
        "",  # TC-U-84: boş
        " " * 10,  # V-29: yalnızca boşluk boş sayılır
        "a" * 9,  # TC-U-85: 9 karakter
        "   dokuz kar   ",  # V-29: çevresinde boşluk, kırpılınca 9 karakter
    ],
)
def test_tc_u_84_85_v29_gerekce_kisa_ret_islenmez(reason: str | None) -> None:
    with pytest.raises(ValidationAppError) as raised:
        check_reason(reason)
    assert raised.value.message == REASON_TOO_SHORT_MESSAGE == "Gerekçe en az 10 karakter olmalı"
    assert raised.value.field_errors == {"reason": REASON_TOO_SHORT_MESSAGE}


def test_tc_u_86_gerekce_10_karakter_kabul_ve_kirpilmis_saklanir() -> None:
    assert check_reason("a" * 10) == "a" * 10
    assert check_reason("  Belge eksik.  ") == "Belge eksik."
