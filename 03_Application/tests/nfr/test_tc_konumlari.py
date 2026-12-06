"""Test_Cases "Planlanan test" sütunu – NFR-10 (izlenebilirlik), STP §5.3, PR #9 onay notu 3.

``02_Test_Planning/source/tc_source.py`` içindeki ``ACTUAL_TESTS`` tablosu, planlanan addan farklı
yazılmış testlerin gerçek konumunu verir. Belge üretim araçları (openpyxl) CI'da kurulu olmadığı
için modül içe aktarılmaz; yalnızca tablo ve kullandığı yol sabitleri ``ast`` ile okunur.
Tam denetim (her ``test_tc_*`` testinin sütunda yazılı olması) ``tc_source.validate()`` içindedir
ve belge script'leri her çalıştığında uygulanır.
"""

import ast
from pathlib import Path

import pytest

pytestmark = pytest.mark.nfr

APP_DIR = Path(__file__).resolve().parents[2]
TC_SOURCE = APP_DIR.parent / "02_Test_Planning" / "source" / "tc_source.py"


def _actual_tests() -> dict[str, list[str]]:
    tree = ast.parse(TC_SOURCE.read_text(encoding="utf-8"))
    wanted: list[ast.stmt] = []
    for node in tree.body:
        target = node.targets[0] if isinstance(node, ast.Assign) else getattr(node, "target", None)
        name = getattr(target, "id", "")
        is_path_constant = isinstance(getattr(node, "value", None), ast.Constant | ast.BinOp)
        if name == "ACTUAL_TESTS" or (name.startswith("_") and name.isupper() and is_path_constant):
            wanted.append(node)
    namespace: dict[str, object] = {}
    exec(compile(ast.Module(body=wanted, type_ignores=[]), str(TC_SOURCE), "exec"), namespace)
    return namespace["ACTUAL_TESTS"]  # type: ignore[return-value]


def _written_tests() -> set[str]:
    found = set()
    for path in (APP_DIR / "tests").rglob("test_*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                found.add(f"{path.relative_to(APP_DIR).as_posix()}::{node.name}")
    return found


def test_nfr10_planlanan_test_sutunundaki_gercek_konumlar_vardir() -> None:
    """PR #9 notu 3: ``ACTUAL_TESTS``'teki her ``dosya::fonksiyon`` depoda vardır."""
    actual = _actual_tests()
    assert "TC-U-52" in actual  # tablo gerçekten okundu
    written = _written_tests()
    missing = [
        f"{tc}: {path}" for tc, paths in actual.items() for path in paths if path not in written
    ]
    assert missing == []
