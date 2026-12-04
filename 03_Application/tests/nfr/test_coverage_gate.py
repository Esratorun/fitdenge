"""Kapsam kapısı – NFR-10, TC-N-25 (kapsam kısmı), STP §4."""

from decimal import Decimal
from pathlib import Path

import pytest

from scripts.check_coverage import (
    MIN_BRANCH,
    MIN_STATEMENT,
    CoverageResult,
    failures,
    main,
    read_coverage,
)

pytestmark = pytest.mark.nfr


def _xml(tmp_path: Path, lines: tuple[int, int], branches: tuple[int, int]) -> Path:
    path = tmp_path / "coverage.xml"
    path.write_text(
        f'<?xml version="1.0" ?><coverage lines-valid="{lines[1]}" lines-covered="{lines[0]}" '
        f'branches-valid="{branches[1]}" branches-covered="{branches[0]}"></coverage>',
        encoding="utf-8",
    )
    return path


def test_nfr10_hedefler_statement_80_branch_70() -> None:
    assert str(MIN_STATEMENT) == "80"
    assert str(MIN_BRANCH) == "70"


def test_nfr10_yuzdeler_sayilardan_ayri_ayri_hesaplanir(tmp_path: Path) -> None:
    result = read_coverage(_xml(tmp_path, (683, 683), (58, 60)))
    assert result == CoverageResult(Decimal("100.00"), Decimal("96.67"))


@pytest.mark.parametrize(
    ("statement", "branch", "expected"),
    [
        ("80.00", "70.00", []),
        ("79.99", "70.00", ["Statement kapsamı %79.99 < %80"]),
        ("80.00", "69.99", ["Branch kapsamı %69.99 < %70"]),
    ],
)
def test_nfr10_sinir_degerleri(statement: str, branch: str, expected: list[str]) -> None:
    assert failures(CoverageResult(Decimal(statement), Decimal(branch))) == expected


def test_nfr10_birlesik_yuzde_yuksek_olsa_da_statement_dusukse_basarisiz(tmp_path: Path) -> None:
    """Birleşik yüzde (fail_under) %80'i geçse de statement %79 ise kapı kapanır."""
    path = _xml(tmp_path, (79, 100), (100, 100))  # birleşik (79+100)/200 = %89,5
    assert main([str(path)]) == 1


def test_nfr10_hedefler_saglaninca_basarili(tmp_path: Path, capsys) -> None:
    assert main([str(_xml(tmp_path, (80, 100), (7, 10)))]) == 0
    assert "Statement %80.00" in capsys.readouterr().out


def test_nfr10_branch_yoksa_yuzde_100_sayilir(tmp_path: Path) -> None:
    assert read_coverage(_xml(tmp_path, (8, 10), (0, 0))).branch == Decimal("100.00")


def test_nfr10_rapor_yoksa_basarisiz(tmp_path: Path) -> None:
    assert main([str(tmp_path / "yok.xml")]) == 1
