"""Fotoğraftan besin tanıma – FR-04, BR-11, NFR-02, NFR-06, NFR-09, SRS 5.3, SRS 6.2, V-03, V-05,
V-09, V-10, V-62 (UC-01 1a, 1a-1..1a-4).

SRS 6.2 karar tablosu:

* K1 – dosya geçersiz: JPG/PNG değil (türe içerikten, magic byte ile bakılır; NFR-06) → 400,
  10 MB'tan (10.485.760 bayt, V-09) büyük → 413 (V-10). AI servisi ÇAĞRILMAZ.
* K2 – servis 10 sn içinde yanıt vermedi → istek kesilir, 504; servis hata verdi veya
  erişilemez → 503 (V-05). 10 sn toplam süredir; süre dolunca arka plan işi iptal edilir,
  geç gelen sonucu yok sayılır (BUG-011). Metinle arama ve diğer işlevler etkilenmez (NFR-09).
* K3 – eşik ve eşleme sonrası aday yok → "Besin tanınamadı", metinle aramaya yönlendirme (AC-03.3).
* K4 – skoru en az 0.40 olan, besin veritabanına eşlenen (V-03) adaylardan en yüksek skorlu
  en fazla 3'ü skorlarıyla listelenir; kullanıcı seçip miktarı onaylayana kadar kayıt
  OLUŞMAZ (BR-11, AC-03.2). Bu modül veritabanına yazmaz; fotoğraf saklanmaz.
"""

import itertools
import logging
import threading
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from decimal import Decimal
from typing import BinaryIO

from fitdenge.core.errors import (
    GatewayTimeoutError,
    PayloadTooLargeError,
    ServiceUnavailableError,
    ValidationAppError,
)
from fitdenge.models import Food
from fitdenge.services.food_recognizer import (
    FoodCandidate,
    FoodRecognizer,
    RecognizerTimeoutError,
)
from fitdenge.services.foods import fold

logger = logging.getLogger("fitdenge.recognition")

MEGABYTE = 1_048_576  # V-09
MAX_PHOTO_BYTES = 10 * MEGABYTE  # FR-04: en fazla 10 MB = 10.485.760 bayt
SCORE_THRESHOLD = Decimal("0.40")  # BR-11
MAX_SHOWN = 3  # FR-04: en fazla 3 aday

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# Mesajlar: AC-03.3 birebir; diğerleri AC üslubunda (V-07).
NOT_RECOGNIZED_MESSAGE = "Besin tanınamadı"  # AC-03.3, BR-11
PHOTO_TOO_LARGE_MESSAGE = "Fotoğraf en fazla 10 MB olabilir"
PHOTO_TYPE_MESSAGE = "Yalnızca JPG veya PNG fotoğraf yüklenebilir"
TIMEOUT_MESSAGE = "Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın."
UNAVAILABLE_MESSAGE = "Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın."


@dataclass(frozen=True)
class RecognizedCandidate:
    """Kullanıcıya gösterilen aday: veritabanındaki besin ve AI güven skoru."""

    food: Food
    score: Decimal


def photo_mime(data: bytes) -> str | None:
    """İçerikten (magic byte) dosya türü: JPG, PNG veya None (NFR-06, TC-I-58)."""
    if data.startswith(JPEG_MAGIC):
        return "image/jpeg"
    if data.startswith(PNG_MAGIC):
        return "image/png"
    return None


def read_photo(stream: BinaryIO) -> bytes:
    """K1: boyut (413) ve tür (400) denetimi; geçerli fotoğrafın baytları.

    Sınırın bir bayt fazlası okunur; dosyanın geri kalanı belleğe alınmaz.
    """
    data = stream.read(MAX_PHOTO_BYTES + 1)
    if len(data) > MAX_PHOTO_BYTES:
        raise PayloadTooLargeError(
            PHOTO_TOO_LARGE_MESSAGE, field_errors={"photo": PHOTO_TOO_LARGE_MESSAGE}
        )
    if photo_mime(data) is None:
        raise ValidationAppError(PHOTO_TYPE_MESSAGE, field_errors={"photo": PHOTO_TYPE_MESSAGE})
    return data


class _RecognitionJob:
    """Tek tanıma isteğinin arka plan işi – NFR-02, V-05, BUG-011 (TC-U-122).

    Süre dolunca iş iptal edilir: henüz başlamadıysa servis çağrılmaz; çağrı sürüyorsa (Python
    iş parçacığı dışarıdan durdurulamaz) geç gelen sonuç veya hata yok sayılır ve yalnızca
    bilgi olarak log'a yazılır. Her isteğin kendi işi olduğundan sonraki istek etkilenmez.
    """

    def __init__(self, recognizer: FoodRecognizer, data: bytes) -> None:
        self._recognizer, self._data = recognizer, data
        self._lock = threading.Lock()
        self._cancelled = False
        self.outcome: dict[str, object] = {}

    def run(self) -> None:
        with self._lock:
            if self._cancelled:
                logger.info("Besin tanıma işi süre aşımından önce başlamadı; servis çağrılmadı")
                return
        result: dict[str, object]
        try:
            result = {"candidates": self._recognizer.recognize(self._data)}
        except Exception as exc:  # Servis hatası 503'e çevrilir.
            result = {"error": exc}
        with self._lock:
            if not self._cancelled:
                self.outcome = result
                return
        error = result.get("error")
        detail = type(error).__name__ if error is not None else "aday listesi"
        logger.info("Besin tanıma işi süre aşımından sonra bitti; sonuç yok sayıldı (%s)", detail)

    def finish(self) -> bool:
        """Süre doldu: sonuç geldiyse True; gelmediyse iş iptal edilir, False."""
        with self._lock:
            if self.outcome:
                return True
            self._cancelled = True
            return False


_job_numbers = itertools.count(1)


def recognize_with_timeout(
    recognizer: FoodRecognizer, data: bytes, timeout_seconds: float
) -> list[FoodCandidate]:
    """K2: servis ``timeout_seconds`` içinde yanıt vermezse istek kesilir (504); hata 503.

    Süre toplam süredir (NFR-02): çağrı ayrı bir arka plan iş parçacığında yapılır, süre
    dolunca yanıt beklenmez ve iş iptal edilir; geç gelen sonuç yok sayılır (BUG-011, V-62).
    Hata ayrıntısı yalnızca log'a yazılır (NFR-09).
    """
    job = _RecognitionJob(recognizer, data)
    worker = threading.Thread(
        target=job.run, name=f"besin-tanima-{next(_job_numbers)}", daemon=True
    )
    worker.start()
    worker.join(timeout_seconds)
    if not job.finish():
        logger.warning("Besin tanıma servisi %s sn içinde yanıt vermedi", timeout_seconds)
        raise GatewayTimeoutError(TIMEOUT_MESSAGE)
    error = job.outcome.get("error")
    if isinstance(error, RecognizerTimeoutError):
        logger.warning("Besin tanıma servisi zaman aşımı: %s", type(error).__name__)
        raise GatewayTimeoutError(TIMEOUT_MESSAGE)
    if error is not None:
        logger.error("Besin tanıma servisi hatası: %s", type(error).__name__)
        raise ServiceUnavailableError(UNAVAILABLE_MESSAGE)
    return list(job.outcome["candidates"])  # type: ignore[call-overload]


def recognize_photo(
    stream: BinaryIO, recognizer: Callable[[], FoodRecognizer], timeout_seconds: float
) -> list[FoodCandidate]:
    """K1 → K2 sırası: önce dosya doğrulanır (413 / 400), ancak geçerliyse tanıyıcı alınır ve
    servis çağrılır (SRS 6.2 K1 "servis çağrılmaz"; TC-U-74, TC-I-30). Tanıyıcı yoksa 503 (V-05).
    """
    data = read_photo(stream)
    return recognize_with_timeout(recognizer(), data, timeout_seconds)


def select_candidates(
    candidates: Iterable[FoodCandidate], foods: Iterable[Food]
) -> list[RecognizedCandidate]:
    """V-03 + BR-11: veritabanına eşlenemeyen aday elenir, skoru 0.40'ın altındaki aday
    gösterilmez; aynı besin birden çok kez gelirse en yüksek skoru alınır; kalanların en
    yüksek skorlu en fazla 3'ü yüksekten düşüğe döner (TC-U-65..71)."""
    by_key = {fold(food.name): food for food in foods}
    best: dict[int, RecognizedCandidate] = {}
    for candidate in candidates:
        food = by_key.get(fold(candidate.name))
        if food is None or candidate.score < SCORE_THRESHOLD:
            continue
        current = best.get(food.id)
        if current is None or candidate.score > current.score:
            best[food.id] = RecognizedCandidate(food=food, score=candidate.score)
    ranked = sorted(best.values(), key=lambda item: (-item.score, item.food.name))
    return ranked[:MAX_SHOWN]
