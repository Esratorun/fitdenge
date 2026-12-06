"""Uygulama fabrikası.

``create_app`` saat (Clock), AI tanıyıcı (FoodRecognizer) ve ayarları dışarıdan
alabilir; testlerde FixedClock ve MockFoodRecognizer verilir (AS-05, CO-04, STP §5.3).

Çalıştırma (03_Application klasöründe):
``uvicorn fitdenge.main:create_app --factory --app-dir src``
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from fitdenge import __version__
from fitdenge.api import (
    admin,
    auth,
    energy,
    experts,
    foods,
    health,
    meals,
    pages,
    profile,
    recognition,
    water,
    workouts,
)
from fitdenge.config import Settings, get_settings
from fitdenge.core.clock import Clock, SystemClock
from fitdenge.core.errors import register_error_handlers
from fitdenge.core.logging import configure_logging
from fitdenge.db import create_db_engine, create_session_factory
from fitdenge.services.food_recognizer import FoodRecognizer, build_food_recognizer

STATIC_DIR = Path(__file__).resolve().parent / "static"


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

    app = FastAPI(title="FitDenge", version=__version__)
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

    # UI-01..UI-04: mobil uyumlu statik arayüz iskeleti.
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    return app
