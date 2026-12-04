"""Log yapılandırması – NFR-09.

Log kayıtları hem konsola hem dosyaya (``<log_dir>/fitdenge.log``) yazılır.
Her satır Europe/Istanbul saat dilimli ISO 8601 zaman damgası taşır.
Parola, token gibi gizli değerler log'a yazılmaz (NFR-04, TC-N-07).
"""

import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path

from fitdenge.core.clock import ISTANBUL

LOGGER_NAME = "fitdenge"
LOG_FILE_NAME = "fitdenge.log"
_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"
_HANDLER_MARK = "_fitdenge_handler"


class IstanbulFormatter(logging.Formatter):
    """Zaman damgasını Europe/Istanbul saatiyle, saat dilimi ofsetiyle yazar."""

    def formatTime(self, record: logging.LogRecord, datefmt: str | None = None) -> str:  # noqa: N802
        moment = datetime.fromtimestamp(record.created, ISTANBUL)
        return moment.isoformat(timespec="milliseconds")


def configure_logging(log_dir: Path, level: str = "INFO") -> logging.Logger:
    """``fitdenge`` logger'ını konsol ve dosya çıktısıyla kurar.

    Tekrar çağrıldığında (ör. testlerde birden çok uygulama) eski işleyiciler
    kapatılıp yenileriyle değiştirilir; aynı satır iki kez yazılmaz.
    """
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        if getattr(handler, _HANDLER_MARK, False):
            logger.removeHandler(handler)
            handler.close()

    log_dir.mkdir(parents=True, exist_ok=True)
    formatter = IstanbulFormatter(_FORMAT)

    console = logging.StreamHandler()
    file_handler = RotatingFileHandler(
        log_dir / LOG_FILE_NAME, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    for handler in (console, file_handler):
        handler.setFormatter(formatter)
        setattr(handler, _HANDLER_MARK, True)
        logger.addHandler(handler)

    logger.setLevel(level.upper())
    logger.propagate = False
    return logger
