"""Kapsam kapısı – NFR-10, STP §4 (statement ≥ %80, branch ≥ %70).

pytest-cov'un ürettiği Cobertura XML'inden (``coverage.xml``) statement ve branch
kapsamını AYRI AYRI hesaplar; hedeflerden biri karşılanmazsa 1 koduyla çıkar
(CI'da adımı başarısız yapar). ``[tool.coverage.report] fail_under`` statement ve
branch'i birleşik tek yüzdeye uyguladığı için NFR-10'un iki ayrı hedefini
denetleyemez (PR#2 inceleme bulgusu 6).

Kullanım (03_Application klasöründe, ``python -m pytest`` sonrası):
``python scripts/check_coverage.py [coverage.xml]``

Çıktı UTF-8'e zorlanır: Windows konsolunun varsayılan kodlaması (ör. cp1254) "≥" karakterini
yazamaz ve script ``PYTHONIOENCODING=utf-8`` olmadan UnicodeEncodeError ile çökerdi.
"""

import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

MIN_STATEMENT = Decimal("80")
MIN_BRANCH = Decimal("70")
DEFAULT_XML = (
    Path(__file__).resolve().parents[2] / "05_Dynamic_Testing" / "Coverage_Report" / "coverage.xml"
)


@dataclass(frozen=True)
class CoverageResult:
    """Ölçülen kapsam yüzdeleri (iki ondalık, half-up)."""

    statement: Decimal
    branch: Decimal


def _percent(covered: str | None, valid: str | None) -> Decimal:
    total = int(valid or 0)
    if total == 0:
        return Decimal("100.00")
    ratio = Decimal(int(covered or 0)) * 100 / Decimal(total)
    return ratio.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def read_coverage(path: Path) -> CoverageResult:
    """coverage.xml kök öğesindeki sayılardan yüzdeleri hesaplar."""
    root = ET.parse(path).getroot()
    return CoverageResult(
        statement=_percent(root.get("lines-covered"), root.get("lines-valid")),
        branch=_percent(root.get("branches-covered"), root.get("branches-valid")),
    )


def failures(result: CoverageResult) -> list[str]:
    """Karşılanmayan hedeflerin açıklamaları."""
    messages = []
    if result.statement < MIN_STATEMENT:
        messages.append(f"Statement kapsamı %{result.statement} < %{MIN_STATEMENT}")
    if result.branch < MIN_BRANCH:
        messages.append(f"Branch kapsamı %{result.branch} < %{MIN_BRANCH}")
    return messages


def use_utf8_output() -> None:
    """Konsol kodlamasından bağımsız olarak stdout/stderr'i UTF-8 yapar (Windows cp1254)."""
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else DEFAULT_XML
    if not path.is_file():
        print(f"Kapsam raporu bulunamadı: {path}")
        return 1
    result = read_coverage(path)
    print(f"Statement %{result.statement} (hedef ≥ %{MIN_STATEMENT})")
    print(f"Branch %{result.branch} (hedef ≥ %{MIN_BRANCH})")
    problems = failures(result)
    for message in problems:
        print(message)
    return 1 if problems else 0


if __name__ == "__main__":
    use_utf8_output()
    sys.exit(main())
