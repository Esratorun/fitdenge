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
# Depoda olmayan yerel not dosyası adı ve "kural N" biçimli atıflar. Sol sınır \b
# değil (?<![a-z]): alt çizgi kelime karakteri olduğu için \b, "test_" ön ekli test
# adlarındaki atıfı kaçırıyordu (PR#2 onay notu 1).
FORBIDDEN = re.compile(r"CLAUDE" r"\.md|(?<![a-z])kural[ _]?\d+", re.IGNORECASE)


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


# Örnek dizgiler yer tutucuyla kurulur; düz yazılsalar bu dosyanın kendisi taramaya takılır.
K, C = "kural", "CLAUDE"


@pytest.mark.parametrize(
    "line",
    [f"def test_{K}9_migration_fk() -> None:", f"# {K} 4 gereği", f"{K.title()}_10", f"{C}.md"],
)
def test_nfr10_yasak_atif_deseni_test_adlarini_da_yakalar(line: str) -> None:
    assert FORBIDDEN.search(line)


@pytest.mark.parametrize("line", ["iş kuralı BR-12", "Kurallar bölümü", f"an{K}9 (sözcük içi)"])
def test_nfr10_yasak_atif_deseni_normal_metni_yakalamaz(line: str) -> None:
    assert FORBIDDEN.search(line) is None
