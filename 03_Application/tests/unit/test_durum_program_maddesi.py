"""Program maddesi durum geçişleri ve uyum yüzdesi – TC-U-98..TC-U-104; FR-16, SRS 6.3, BR-08,
V-08, V-11, V-12 (Test_Design §4.3, §2.10).

Bekliyor → Tamamlandı / Atlandı; Tamamlandı ↔ Atlandı serbest; Bekliyor'a geri dönüş 409 (V-11).
İşaret yalnızca madde günü bugün..bugün−7 iken (BR-08); hata durumunda madde değişmez. Uyum
yüzdesi tamamlanan / toplam × 100, tam sayıya half-up (V-12). Veritabanı yok.
"""

from datetime import date, timedelta

import pytest

from fitdenge.core.errors import ConflictError, ValidationAppError
from fitdenge.models import ProgramItem, ProgramItemStatus
from fitdenge.services.rooms import adherence, apply_item_status
from tests.conftest import T0

pytestmark = pytest.mark.unit

TODAY = T0.date()
PENDING, COMPLETED, SKIPPED = (
    ProgramItemStatus.PENDING,
    ProgramItemStatus.COMPLETED,
    ProgramItemStatus.SKIPPED,
)


def _item(day: date, status: ProgramItemStatus = PENDING) -> ProgramItem:
    return ProgramItem(item_date=day, description="Yürüyüş", status=status)


def _mark(item: ProgramItem, status: ProgramItemStatus) -> ProgramItem:
    return apply_item_status(item, status, today=TODAY, now=T0)


def test_tc_u_98_bekliyor_madde_bugun_tamamlandi() -> None:
    item = _mark(_item(TODAY), COMPLETED)
    assert (item.status, item.status_updated_at) == (COMPLETED, T0)


def test_tc_u_99_bekliyor_madde_bugun7_atlandi() -> None:
    """BR-08 alt sınırı: bugün−7 hâlâ işaretlenir."""
    assert _mark(_item(TODAY - timedelta(days=7)), SKIPPED).status == SKIPPED


def test_tc_u_100_tamamlandi_atlandi_ve_geri_bugun3() -> None:
    item = _item(TODAY - timedelta(days=3), COMPLETED)
    assert _mark(item, SKIPPED).status == SKIPPED
    assert _mark(item, COMPLETED).status == COMPLETED


def test_tc_u_101_madde_gunu_bugun8_tamamlandi_isareti() -> None:
    item = _item(TODAY - timedelta(days=8))
    with pytest.raises(ValidationAppError) as exc:
        _mark(item, COMPLETED)
    message = "7 günden eski kayıt düzenlenemez veya silinemez"
    assert (exc.value.message, exc.value.field_errors) == (message, {"status": message})
    assert (item.status, item.status_updated_at) == (PENDING, None)


def test_tc_u_102_madde_gunu_bugun_1_tamamlandi() -> None:
    """AC-05.4 mesajı birebir (BR-08)."""
    item = _item(TODAY + timedelta(days=1))
    with pytest.raises(ValidationAppError) as exc:
        _mark(item, COMPLETED)
    assert exc.value.message == "Gelecek tarihe kayıt girilemez"
    assert item.status == PENDING


@pytest.mark.parametrize("current", [COMPLETED, SKIPPED])
def test_tc_u_103_tamamlandi_bekliyor(current: ProgramItemStatus) -> None:
    """V-11: Bekliyor'a geri dönüş 409; durum değişmez."""
    item = _item(TODAY, current)
    with pytest.raises(ConflictError) as exc:
        _mark(item, PENDING)
    assert (exc.value.code, exc.value.message) == (
        "ITEM_STATUS_INVALID",
        "Madde Bekliyor durumuna geri alınamaz",
    )
    assert item.status == current


def test_tc_u_104_gun_3_madde_2_tamamlandi() -> None:
    """V-12: 2/3 = 66.67 → %67 (half-up)."""
    items = [_item(TODAY, COMPLETED), _item(TODAY, COMPLETED), _item(TODAY, SKIPPED)]
    assert adherence(items) == 67


@pytest.mark.parametrize(
    ("statuses", "expected"),
    [
        ([], None),
        ([PENDING, PENDING], 0),
        ([COMPLETED, PENDING], 50),
        ([COMPLETED, SKIPPED, SKIPPED], 33),  # 33.33 → 33
        ([COMPLETED] * 5 + [SKIPPED] * 3, 63),  # 62.5 → 63 (half-up; banker's 62 olurdu)
        ([COMPLETED, COMPLETED], 100),
    ],
)
def test_v12_uyum_yuzdesi_half_up(statuses: list[ProgramItemStatus], expected: int | None) -> None:
    assert adherence([_item(TODAY, s) for s in statuses]) == expected
