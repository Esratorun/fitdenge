"""Parola özeti (NFR-04), log yapılandırması (NFR-09) ve ayarlar (kural 10)."""

import logging
import re
from pathlib import Path

import pytest

from fitdenge.config import Settings
from fitdenge.core.logging import LOG_FILE_NAME, LOGGER_NAME, configure_logging
from fitdenge.core.security import BCRYPT_COST, hash_password, verify_password

pytestmark = pytest.mark.unit

ISO_ISTANBUL = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}\+03:00 ")


def test_nfr04_parola_bcrypt_cost_en_az_10_ile_ozetlenir() -> None:
    """TC-N-07 (altyapı): düz metin yok, bcrypt cost ≥ 10."""
    hashed = hash_password("Denge2026")
    assert "Denge2026" not in hashed
    assert hashed.startswith(f"$2b${BCRYPT_COST:02d}$")
    assert BCRYPT_COST >= 10
    assert verify_password("Denge2026", hashed)
    assert not verify_password("Denge2027", hashed)


def test_nfr04_ayni_parola_farkli_tuzla_farkli_ozet_verir() -> None:
    assert hash_password("Denge2026") != hash_password("Denge2026")


def test_fr01_nfr04_64_karakterlik_turkce_parola_72_bayti_assa_da_ozetlenir() -> None:
    """PR#2 inceleme bulgusu 3: FR-01'in izin verdiği 64 karakter (128 bayt) kabul edilir."""
    password = "ş" * 63 + "1"
    assert len(password) == 64
    assert len(password.encode("utf-8")) > 72
    hashed = hash_password(password)
    assert hashed.startswith(f"$2b${BCRYPT_COST:02d}$")
    assert verify_password(password, hashed)


def test_nfr04_72_bayttan_sonraki_fark_kesilmez() -> None:
    """bcrypt 72 baytta keser; ön özet sayesinde 72. bayttan sonraki fark da ayırt edilir."""
    base = "a1" * 36  # 72 bayt
    hashed = hash_password(base + "X")
    assert verify_password(base + "X", hashed)
    assert not verify_password(base + "Y", hashed)


def test_nfr09_log_dosyaya_ve_konsola_istanbul_zaman_damgasiyla_yazilir(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    logger = configure_logging(tmp_path / "logs", "info")
    logger.getChild("test").warning("deneme kaydı")
    for handler in logger.handlers:
        handler.flush()
    content = (tmp_path / "logs" / LOG_FILE_NAME).read_text(encoding="utf-8")
    assert ISO_ISTANBUL.match(content)
    assert "WARNING fitdenge.test deneme kaydı" in content
    assert "deneme kaydı" in capsys.readouterr().err


def test_nfr09_log_tekrar_kurulunca_islemci_cogalmaz(tmp_path: Path) -> None:
    configure_logging(tmp_path / "a")
    logger = configure_logging(tmp_path / "b", "DEBUG")
    own_handlers = [h for h in logger.handlers if getattr(h, "_fitdenge_handler", False)]
    assert len(own_handlers) == 2
    assert logger.level == logging.DEBUG
    assert logging.getLogger(LOGGER_NAME) is logger


def test_kural10_bos_ortam_degiskeni_varsayilani_kullanir(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("AI_TIMEOUT_SECONDS", "10")
    monkeypatch.setenv("ADMIN_PASSWORD", "gizli-test-degeri")
    settings = Settings(_env_file=None)
    assert settings.database_url.startswith("sqlite:///")
    assert settings.ai_timeout_seconds == 10
    # Gizli değer repr/str içinde görünmez.
    assert "gizli-test-degeri" not in repr(settings)
    assert settings.admin_password is not None
    assert settings.admin_password.get_secret_value() == "gizli-test-degeri"
