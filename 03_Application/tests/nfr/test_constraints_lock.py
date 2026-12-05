"""Kilit dosyası (constraints.txt) – PR#2 onay notu 2; NFR-10, CO-01, STP §6."""

from pathlib import Path

import pytest

from scripts.check_constraints import DEFAULT_FILE, main, problems, read_pins

pytestmark = pytest.mark.nfr


def test_nfr10_kilit_satirlari_ad_normalize_edilerek_okunur() -> None:
    text = (
        "# yorum\n\nFlask==3.1.3\ntyping_extensions==4.16.0\n"
        "pywin32==312; sys_platform == 'win32'\n"
    )
    assert read_pins(text) == {"flask": "3.1.3", "typing-extensions": "4.16.0", "pywin32": "312"}


def test_nfr10_kilitte_olmayan_dolayli_bagimlilik_yakalanir() -> None:
    found = problems([("opentelemetry-api", "1.46.0")], {"fastapi": "0.165.1"})
    assert found == ["Kilitte yok: opentelemetry-api==1.46.0"]


def test_nfr10_kilitten_farkli_surum_yakalanir() -> None:
    found = problems([("opentelemetry_api", "1.46.0")], {"opentelemetry-api": "1.45.3"})
    assert found == ["Sürüm farklı: opentelemetry_api kurulu 1.46.0, kilit 1.45.3"]


def test_nfr10_kurulum_araci_ve_uygulama_paketi_kilitlenmez() -> None:
    assert (
        problems([("pip", "26.3"), ("fitdenge", "0.1.0"), ("Flask", "3.1.3")], {"flask": "3.1.3"})
        == []
    )


def test_nfr10_dogrudan_bagimliliklar_kilitte_ayni_surumle() -> None:
    pins = read_pins(DEFAULT_FILE.read_text(encoding="utf-8"))
    root = DEFAULT_FILE.parent
    direct = read_pins(
        (root / "requirements.txt").read_text(encoding="utf-8")
        + (root / "requirements-dev.txt").read_text(encoding="utf-8")
    )
    assert direct
    assert {name: pins.get(name) for name in direct} == direct


def test_nfr10_kilit_dosyasi_yoksa_hata_kodu(tmp_path: Path) -> None:
    assert main([str(tmp_path / "yok.txt")]) == 1


def test_nfr10_kilitsiz_paket_varsa_hata_kodu(tmp_path: Path) -> None:
    path = tmp_path / "constraints.txt"
    path.write_text("fastapi==0.165.1\n", encoding="utf-8")
    assert main([str(path)]) == 1
