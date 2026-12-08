"""Test_Cases "Planlanan test" sütunu – NFR-10 (izlenebilirlik), STP §5.3, PR #9 onay notu 3,
PR #12 onay notu 4.

``02_Test_Planning/source/tc_source.py`` Test_Cases ve RTM'nin tek kaynağıdır. Belge araçları
openpyxl'i yalnızca dosya yazarken yükler (``build_risk``); bu yüzden modül CI'da openpyxl
olmadan içe aktarılır ve ``check_test_locations`` iki yönü de denetler:

* ``ACTUAL_TESTS``'teki her ``dosya::fonksiyon`` depoda vardır;
* ``test_tc_<seviye>_<no>_`` ile başlayan her test, o TC'nin "Planlanan test" sütununda yazılıdır
  (adı veya yeri plandan ayrılan test ``ACTUAL_TESTS``'e eklenmeden CI yeşil kalmaz).
"""

import importlib
import subprocess
import sys
import types
from pathlib import Path

import pytest

pytestmark = pytest.mark.nfr

APP_DIR = Path(__file__).resolve().parents[2]
SOURCE_DIR = APP_DIR.parent / "02_Test_Planning" / "source"


@pytest.fixture(scope="module")
def tc_source() -> types.ModuleType:
    sys.path.insert(0, str(SOURCE_DIR))
    try:
        return importlib.import_module("tc_source")
    finally:
        sys.path.remove(str(SOURCE_DIR))


def test_nfr10_tc_source_openpyxl_olmadan_ice_aktarilir() -> None:
    """PR #12 notu 4: denetim CI'da çalışabilsin diye veri modülleri openpyxl yüklemez
    (openpyxl içe aktarımı engellenmiş ayrı süreçte TC listesi üretilir)."""
    code = (
        "import sys; sys.modules['openpyxl'] = None; sys.path.insert(0, sys.argv[1]); "
        "import tc_source; print(len(tc_source.test_cases()), 'TC-U-52' in tc_source.ACTUAL_TESTS)"
    )
    result = subprocess.run(
        [sys.executable, "-c", code, str(SOURCE_DIR)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    count, found = result.stdout.split()
    assert int(count) > 200 and found == "True"


def test_nfr10_planlanan_test_sutunu_iki_yonlu_tutarli(tc_source: types.ModuleType) -> None:
    """PR #9 notu 3, PR #12 notu 4: ACTUAL_TESTS yolları vardır ve her ``test_tc_*`` testi
    sütunda yazılıdır."""
    assert tc_source.check_test_locations(tc_source.test_cases()) == []


def test_nfr10_sutunda_olmayan_test_tc_testi_yakalanir(
    tc_source: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ters yön gerçekten denetleniyor: plandan farklı adlı yeni bir ``test_tc_*`` hata verir."""
    extra = "tests/unit/test_yeni.py::test_tc_u_52_plandan_farkli_ad"
    written = tc_source.written_tests() | {extra}
    monkeypatch.setattr(tc_source, "written_tests", lambda: written)
    errors = tc_source.check_test_locations(tc_source.test_cases())
    assert errors == [f"TC-U-52: '{extra}' Planlanan test sütununda yok"]
