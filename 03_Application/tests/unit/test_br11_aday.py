"""BR-11 güven skoru eşiği ve V-03 eşlemesi – TC-U-65..71; FR-04, AC-03.1 (Test_Design §2.11).

Skoru 0.40'ın altındaki aday gösterilmez; veritabanına eşlenemeyen aday elenir (V-03); kalan
en yüksek skorlu en fazla 3 aday yüksekten düşüğe listelenir; aday kalmazsa "Besin tanınamadı".
"""

from decimal import Decimal

import pytest

from fitdenge.models import Food
from fitdenge.services.food_recognition import (
    NOT_RECOGNIZED_MESSAGE,
    SCORE_THRESHOLD,
    select_candidates,
)
from fitdenge.services.food_recognizer import FoodCandidate

pytestmark = pytest.mark.unit

NAMES = [
    "Mercimek çorbası",
    "Ezogelin çorbası",
    "Domates çorbası",
    "Yayla çorbası",
    "Tarhana çorbası",
    "Pirinç pilavı",
]
FOODS = [Food(id=index, name=name) for index, name in enumerate(NAMES, start=1)]


def _candidates(*pairs: tuple[str, str]) -> list[FoodCandidate]:
    return [FoodCandidate(name, Decimal(score)) for name, score in pairs]


def _shown(*pairs: tuple[str, str]) -> list[tuple[str, str]]:
    return [(c.food.name, str(c.score)) for c in select_candidates(_candidates(*pairs), FOODS)]


def test_tc_u_65_aday_skoru_0_39() -> None:
    assert Decimal("0.40") == SCORE_THRESHOLD
    assert _shown(("Mercimek çorbası", "0.39")) == []


def test_tc_u_66_aday_skoru_0_40() -> None:
    assert _shown(("Mercimek çorbası", "0.40")) == [("Mercimek çorbası", "0.40")]


def test_tc_u_67_aday_skoru_0_41() -> None:
    assert _shown(("Mercimek çorbası", "0.41")) == [("Mercimek çorbası", "0.41")]


def test_tc_u_68_skorlar_0_82_0_55() -> None:
    """AC-03.1: 0.82 ve 0.55 skorlarıyla, yüksekten düşüğe; 0.20 yok."""
    shown = _shown(
        ("Ezogelin çorbası", "0.55"), ("Domates çorbası", "0.20"), ("Mercimek çorbası", "0.82")
    )
    assert shown == [("Mercimek çorbası", "0.82"), ("Ezogelin çorbası", "0.55")]


def test_tc_u_69_esigi_gecen_5_aday() -> None:
    """FR-04: en yüksek skorlu en fazla 3 aday."""
    shown = _shown(
        ("Yayla çorbası", "0.45"),
        ("Mercimek çorbası", "0.90"),
        ("Tarhana çorbası", "0.41"),
        ("Ezogelin çorbası", "0.70"),
        ("Domates çorbası", "0.60"),
    )
    assert shown == [
        ("Mercimek çorbası", "0.90"),
        ("Ezogelin çorbası", "0.70"),
        ("Domates çorbası", "0.60"),
    ]


def test_tc_u_70_0_90_skorlu_aday_besin() -> None:
    """V-03: 0.90 skorlu aday veritabanında yok → elenir; yalnızca 0.50 skorlu listelenir."""
    shown = _shown(("Kumpir", "0.90"), ("Pirinç pilavı", "0.50"))
    assert shown == [("Pirinç pilavı", "0.50")]


def test_tc_u_71_tek_aday_0_90_veritabaninda() -> None:
    """V-03: tek aday eşlenemiyor → aday kalmaz → "Besin tanınamadı" (AC-03.3 metni)."""
    assert _shown(("Kumpir", "0.90")) == []
    assert NOT_RECOGNIZED_MESSAGE == "Besin tanınamadı"


def test_v03_eslesme_harf_duyarsiz_ve_ayni_besin_tek_kez_en_yuksek_skorla() -> None:
    shown = _shown(("mercimek ÇORBASI", "0.60"), ("Mercimek çorbası", "0.80"))
    assert shown == [("Mercimek çorbası", "0.80")]
    assert _shown(("Mercimek çorbası", "0.80"), ("mercimek çorbası", "0.60")) == [
        ("Mercimek çorbası", "0.80")
    ]
