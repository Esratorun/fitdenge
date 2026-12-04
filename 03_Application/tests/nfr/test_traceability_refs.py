"""İzlenebilirlik atıfları – NFR-10 (bakım yapılabilirlik), STP §5.3.

Kod ve testlerdeki gerekçe atıfları depoda bulunan belgelere (SRS, STP, Test_Design
maddeleri: FR/NFR/BR/AS/CO, V-xx, STP §n) yapılır; okuyan kişinin kontrol edemeyeceği,
depoda olmayan yerel çalışma notlarına atıf yapılmaz (PR#2 inceleme bulgusu 4).
"""

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.nfr

APP_ROOT = Path(__file__).resolve().parents[2]
SCANNED = ("src", "tests", "alembic", "scripts", "seed")
SUFFIXES = {".py", ".ini", ".toml"}
# Depoda olmayan yerel not dosyası adı ve "kural N" biçimli atıflar.
FORBIDDEN = re.compile(r"CLAUDE" r"\.md|\bkural[ _]?\d+", re.IGNORECASE)


def _scanned_files() -> list[Path]:
    files = [p for p in APP_ROOT.glob("*") if p.suffix in SUFFIXES]
    for folder in SCANNED:
        files += [p for p in (APP_ROOT / folder).rglob("*") if p.suffix in SUFFIXES]
    return files


def test_nfr10_atiflar_depoda_olmayan_yerel_notlara_yapilmaz() -> None:
    offending = [
        f"{path.relative_to(APP_ROOT)}:{number}"
        for path in _scanned_files()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if FORBIDDEN.search(line)
    ]
    assert offending == []
