"""Sağlık kontrolü – NFR-08, NFR-09.

``GET /health`` uygulamanın ve veritabanı bağlantısının çalıştığını gösterir.
Veritabanına erişilemezse 503 ve genel mesaj döner; ayrıntı yalnızca log'a yazılır.
"""

import logging

from fastapi import APIRouter, Request
from sqlalchemy.exc import SQLAlchemyError

from fitdenge.core.errors import ServiceUnavailableError
from fitdenge.db import check_database

router = APIRouter(tags=["health"])
logger = logging.getLogger("fitdenge.health")

DATABASE_UNAVAILABLE_MESSAGE = "Veritabanına şu anda erişilemiyor."


@router.get("/health")
def health(request: Request) -> dict[str, str]:
    """Uygulama ve veritabanı durumu."""
    try:
        check_database(request.app.state.engine)
    except SQLAlchemyError:
        logger.exception("Sağlık kontrolünde veritabanı hatası")
        raise ServiceUnavailableError(
            DATABASE_UNAVAILABLE_MESSAGE, code="DATABASE_UNAVAILABLE"
        ) from None
    return {"status": "ok", "database": "ok"}
