"""Cyclomatic complexity kontrolü – NFR-10, TC-N-25 (fonksiyon başına CC ≤ 10).

Radon ile ``src/fitdenge`` altındaki her fonksiyon ve metodun karmaşıklığını
ölçer; 10'u aşan varsa listeleyip 1 koduyla çıkar (CI'da adımı başarısız yapar).

Kullanım (03_Application klasöründe): ``python scripts/check_complexity.py``
"""

import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from radon.complexity import cc_rank, cc_visit
from radon.visitors import Function

MAX_COMPLEXITY = 10
DEFAULT_ROOT = Path(__file__).resolve().parents[1] / "src" / "fitdenge"


@dataclass(frozen=True)
class BlockComplexity:
    """Bir fonksiyon/metodun karmaşıklık ölçümü."""

    path: Path
    name: str
    line: int
    complexity: int


def _functions(blocks: list[object]) -> Iterator[Function]:
    # cc_visit fonksiyonları ve metotları ayrı ayrı, sınıfları da ayrıca döndürür;
    # sınıf toplamı çift sayım olmasın diye yalnızca fonksiyon/metot alınır.
    for block in blocks:
        if isinstance(block, Function):
            yield block


def measure(root: Path) -> list[BlockComplexity]:
    """Kök altındaki tüm .py dosyalarındaki fonksiyonları ölçer."""
    results: list[BlockComplexity] = []
    for path in sorted(root.rglob("*.py")):
        source = path.read_text(encoding="utf-8")
        for block in _functions(cc_visit(source)):
            results.append(BlockComplexity(path, block.fullname, block.lineno, block.complexity))
    return results


def violations(
    results: list[BlockComplexity], limit: int = MAX_COMPLEXITY
) -> list[BlockComplexity]:
    """Sınırı aşan ölçümler."""
    return [item for item in results if item.complexity > limit]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    root = Path(args[0]) if args else DEFAULT_ROOT
    results = measure(root)
    if not results:
        print(f"HATA: {root} altında ölçülecek fonksiyon bulunamadı.")
        return 1
    worst = max(results, key=lambda item: item.complexity)
    average = sum(item.complexity for item in results) / len(results)
    print(f"Ölçülen fonksiyon/metot: {len(results)}")
    print(f"Ortalama CC: {average:.2f} ({cc_rank(round(average))})")
    print(f"En yüksek CC: {worst.complexity} – {worst.path.name}:{worst.line} {worst.name}")
    failed = violations(results)
    if failed:
        print(f"HATA: CC > {MAX_COMPLEXITY} olan {len(failed)} fonksiyon var (NFR-10):")
        for item in failed:
            print(f"  {item.path}:{item.line} {item.name} CC={item.complexity}")
        return 1
    print(f"Tamam: hiçbir fonksiyonun CC'si {MAX_COMPLEXITY}'u aşmıyor (NFR-10).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
