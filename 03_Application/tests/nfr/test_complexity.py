"""Cyclomatic complexity kontrolü – NFR-10, TC-N-25 (CC kısmı), CLAUDE.md kural 8."""

from pathlib import Path

import pytest

from scripts.check_complexity import (
    DEFAULT_ROOT,
    MAX_COMPLEXITY,
    BlockComplexity,
    main,
    measure,
    violations,
)

pytestmark = pytest.mark.nfr

COMPLEX_SOURCE = (
    "def f(x):\n"
    + "".join(f"    if x == {i}:\n        return {i}\n" for i in range(11))
    + "    return -1\n"
)


def test_nfr10_uygulama_kodunda_cc_10u_asan_fonksiyon_yok() -> None:
    results = measure(DEFAULT_ROOT)
    assert results, "ölçülecek fonksiyon bulunamadı"
    assert violations(results) == []
    assert MAX_COMPLEXITY == 10


def test_nfr10_sinir_10_kabul_11_ret() -> None:
    path = Path("x.py")
    items = [BlockComplexity(path, "a", 1, 10), BlockComplexity(path, "b", 2, 11)]
    assert [item.name for item in violations(items)] == ["b"]


def test_nfr10_kontrol_scripti_asimda_basarisiz_olur(tmp_path: Path, capsys) -> None:
    (tmp_path / "karmasik.py").write_text(COMPLEX_SOURCE, encoding="utf-8")
    assert main([str(tmp_path)]) == 1
    assert "CC=12" in capsys.readouterr().out


def test_nfr10_kontrol_scripti_metotlari_da_olcer(tmp_path: Path) -> None:
    (tmp_path / "sinif.py").write_text(
        "class A:\n    def m(self, x):\n        return 1 if x else 2\n", encoding="utf-8"
    )
    assert [item.name for item in measure(tmp_path)] == ["A.m"]
    assert main([str(tmp_path)]) == 0


def test_nfr10_kontrol_scripti_bos_klasorde_basarisiz_olur(tmp_path: Path) -> None:
    assert main([str(tmp_path)]) == 1
