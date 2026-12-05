"""AI görüntü tanıma arabirimi – CO-04, SRS 5.3.

Sunucu AI servisini yalnızca ``FoodRecognizer`` arabirimi üzerinden çağırır.
Girdi: fotoğraf baytları; çıktı: aday listesi (besin adı, 0-1 güven skoru).
Testlerde ``MockFoodRecognizer`` kullanılır (aday listesi, gecikme ve hata
ayarlanabilir; STP §7). Gerçek servis ``GeminiFoodRecognizer``'dır
(``services.gemini_recognizer``); ``build_food_recognizer`` onu ayarlardan kurar.

Zaman aşımı (10 sn, NFR-02), eşik (BR-11) ve eşleme (V-03) kuralları bu arabirimi
çağıran katmanda (``services.food_recognition``) uygulanır.
"""

import time
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Protocol, runtime_checkable

from fastapi import Request
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from fitdenge.config import Settings
from fitdenge.core.decimal_type import to_decimal
from fitdenge.core.errors import ServiceUnavailableError

_SCORE_MIN = Decimal("0")
_SCORE_MAX = Decimal("1")


class RecognizerError(Exception):
    """AI servisi hata verdi veya erişilemiyor (V-05: 503)."""


class RecognizerTimeoutError(RecognizerError):
    """AI servisi zamanında yanıt vermedi (V-05: 504)."""


@dataclass(frozen=True)
class FoodCandidate:
    """AI servisinin önerdiği aday besin (SRS 1.3 "Aday besin")."""

    name: str
    score: Decimal

    def __post_init__(self) -> None:
        score = to_decimal(self.score)
        if not _SCORE_MIN <= score <= _SCORE_MAX:
            raise ValueError("Güven skoru 0-1 arasında olmalı")
        if not self.name.strip():
            raise ValueError("Aday besin adı boş olamaz")
        object.__setattr__(self, "score", score)


@runtime_checkable
class FoodRecognizer(Protocol):
    """Fotoğraftan besin tanıma arabirimi (CO-04)."""

    def recognize(self, image_bytes: bytes) -> list[FoodCandidate]:
        """Fotoğraftaki aday besinleri döndürür."""
        ...


@dataclass
class MockFoodRecognizer:
    """Testler için ayarlanabilir sahte tanıyıcı (CO-04).

    * ``candidates``: döndürülecek adaylar, ``(ad, skor)`` çiftleri veya ``FoodCandidate``.
    * ``delay_seconds``: yanıt öncesi bekleme (ör. 15 sn – TC-N-03).
    * ``error``: verilirse bekleme sonrası fırlatılır (ör. ``RecognizerError()``).
    * ``sleep``: bekleme fonksiyonu; testlerde gerçek bekleme olmadan ölçmek için değiştirilebilir.
    """

    candidates: Iterable[FoodCandidate | tuple[str, Decimal | str]] = ()
    delay_seconds: float = 0
    error: Exception | None = None
    sleep: Callable[[float], None] = time.sleep
    calls: list[bytes] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.candidates = [self._as_candidate(item) for item in self.candidates]

    @staticmethod
    def _as_candidate(item: FoodCandidate | tuple[str, Decimal | str]) -> FoodCandidate:
        if isinstance(item, FoodCandidate):
            return item
        name, score = item
        return FoodCandidate(name=name, score=to_decimal(score))

    def recognize(self, image_bytes: bytes) -> list[FoodCandidate]:
        self.calls.append(image_bytes)
        if self.delay_seconds > 0:
            self.sleep(self.delay_seconds)
        if self.error is not None:
            raise self.error
        return list(self.candidates)


def get_food_recognizer(request: Request) -> FoodRecognizer:
    """FastAPI bağımlılığı: yapılandırılmış tanıyıcı; yoksa 503 (V-05, NFR-09)."""
    recognizer: FoodRecognizer | None = request.app.state.food_recognizer
    if recognizer is None:
        raise ServiceUnavailableError()
    return recognizer


def food_names_loader(session_factory: sessionmaker[Session]) -> Callable[[], Sequence[str]]:
    """Besin veritabanındaki adları okuyan fonksiyon (Gemini'ye verilen liste, V-03)."""

    def load() -> list[str]:
        from fitdenge.models import Food

        with session_factory() as session:
            return list(session.scalars(select(Food.name).order_by(Food.name)))

    return load


def build_food_recognizer(
    settings: Settings, session_factory: sessionmaker[Session]
) -> FoodRecognizer | None:
    """AI_SERVICE_API_KEY tanımlıysa Gemini tanıyıcısı; değilse None (istek 503, NFR-09).

    SDK yalnızca anahtar varken içe aktarılır; anahtar hiçbir yere yazılmaz.
    """
    if settings.ai_service_api_key is None:
        return None
    from fitdenge.services.gemini_recognizer import GeminiFoodRecognizer

    return GeminiFoodRecognizer(
        api_key=settings.ai_service_api_key.get_secret_value(),
        model=settings.ai_model,
        food_names=food_names_loader(session_factory),
        timeout_seconds=settings.ai_timeout_seconds,
    )
