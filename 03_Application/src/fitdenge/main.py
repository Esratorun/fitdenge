"""Uygulama fabrikası.

``create_app`` saat (Clock), AI tanıyıcı (FoodRecognizer) ve ayarları dışarıdan
alabilir; testlerde FixedClock ve MockFoodRecognizer verilir (AS-05, CO-04, STP §5.3).

Çalıştırma (03_Application klasöründe):
``uvicorn fitdenge.main:create_app --factory --app-dir src``
"""

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from fitdenge import __version__
from fitdenge.api import (
    admin,
    admin_users,
    auth,
    community,
    data_export,
    energy,
    experts,
    foods,
    health,
    meals,
    pages,
    profile,
    recognition,
    rooms,
    subscriptions,
    water,
    workouts,
)
from fitdenge.config import Settings, get_settings
from fitdenge.core.clock import Clock, SystemClock
from fitdenge.core.errors import register_error_handlers
from fitdenge.core.logging import configure_logging
from fitdenge.db import create_db_engine, create_session_factory
from fitdenge.services.food_recognizer import FoodRecognizer, build_food_recognizer
from fitdenge.services.subscriptions import run_expiry

STATIC_DIR = Path(__file__).resolve().parent / "static"
logger = logging.getLogger("fitdenge.scheduler")


async def expiry_loop(app: FastAPI, interval: float) -> None:
    """V-30 zamanlayıcı: her ``interval`` saniyede süresi dolan abonelikleri EXPIRED yapar.

    Bir çalışmanın hatası döngüyü durdurmaz (log'a yazılır, NFR-09); iptal edilince durur.
    """
    while True:
        await asyncio.sleep(interval)
        try:
            await run_in_threadpool(run_expiry, app.state.session_factory, app.state.clock)
        except Exception:
            logger.exception("Abonelik süre dolumu zamanlayıcısı başarısız (V-30)")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """V-30: zamanlayıcı uygulamayla başlar, kapanırken iptal edilip beklenir."""
    interval = app.state.settings.expiry_interval_seconds
    task = asyncio.create_task(expiry_loop(app, interval)) if interval > 0 else None
    app.state.expiry_task = task
    try:
        yield
    finally:
        if task is not None:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task


def create_app(
    settings: Settings | None = None,
    *,
    clock: Clock | None = None,
    food_recognizer: FoodRecognizer | None = None,
) -> FastAPI:
    """FitDenge uygulamasını kurar.

    ``food_recognizer`` verilmezse ayarlardaki ``AI_SERVICE_API_KEY`` ile gerçek servis
    (Gemini, ``AI_MODEL``) kurulur; anahtar yoksa tanıma isteği 503 döner, metinle arama ve
    diğer işlevler çalışır (V-05, NFR-09).
    """
    settings = settings or get_settings()
    configure_logging(settings.log_dir, settings.log_level)

    app = FastAPI(title="FitDenge", version=__version__, lifespan=lifespan)
    engine = create_db_engine(settings.database_url)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = create_session_factory(engine)
    app.state.clock = clock or SystemClock()
    app.state.food_recognizer = food_recognizer or build_food_recognizer(
        settings, app.state.session_factory
    )

    register_error_handlers(app)
    app.include_router(health.router)
    # M1 Hesap ve kimlik: FR-01, FR-02, NFR-05, UI-02.
    app.include_router(auth.router)
    app.include_router(profile.router)
    app.include_router(data_export.router)  # FR-21 (CR-01)
    app.include_router(pages.router)
    # M2 Kalori hesaplama: FR-03, FR-04, FR-05, BR-08, BR-11, BR-12.
    app.include_router(foods.router)
    app.include_router(meals.router)
    app.include_router(recognition.router)
    # M3 Su ve egzersiz günlüğü: FR-06, FR-07, FR-08, BR-08, BR-12.
    app.include_router(water.router)
    app.include_router(workouts.router)
    app.include_router(energy.router)
    # M4 Uzman doğrulama: FR-09, FR-10, BR-02, BR-07, BR-09.
    app.include_router(experts.router)
    app.include_router(admin.router)
    app.include_router(admin_users.router)  # FR-20
    # M5 Abonelik: FR-11, FR-12, BR-02..BR-06, NFR-08; zamanlayıcı V-30 (lifespan).
    app.include_router(subscriptions.router)
    # M6 Özel oda: FR-13..FR-16, BR-05, BR-08, BR-13, V-35..V-41.
    app.include_router(rooms.router)
    # M7 Topluluk: FR-17, FR-18, FR-19, BR-10, V-43..V-48.
    app.include_router(community.router)

    # UI-01..UI-04: mobil uyumlu statik arayüz iskeleti.
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    return app
