"""Gerçek AI servisi: Google Gemini (google-genai SDK) – CO-04, SRS 5.3, FR-04, NFR-02, V-03, V-05.

``GeminiFoodRecognizer``, ``FoodRecognizer`` arabirimini uygular; uygulama servisi yalnızca bu
arabirim üzerinden çağırır, testlerde ``MockFoodRecognizer`` kullanılır.

* Modele besin veritabanındaki adların listesi yönergede verilir; yapılandırılmış JSON çıktı
  istenir: en fazla 5 aday, her biri bir ad ve güven skoru. Şemada ad listesi (``enum``) ve
  skor sınırları (``minimum``/``maximum``) YOKTUR: 285 adlık ``enum`` ile sayı sınırları
  Gemini'de "too many states for serving" (400) hatası verdi (NFR-03 ön denemesi,
  05.12.2026). Adın listede olması V-03 eşlemesiyle, skorun 0–1 aralığı ``parse_candidates``
  ile, eşik BR-11 ile sunucuda denetlenir (``services.food_recognition``).
* API anahtarı yalnızca ayarlardan (``AI_SERVICE_API_KEY``, .env) gelir; hiçbir yere
  loglanmaz veya yazdırılmaz. Hata log'larına yalnızca hata türü ve HTTP kodu yazılır.
* İstek zaman aşımı ``AI_TIMEOUT_SECONDS`` (10 sn, NFR-02); SDK yeniden denemesi kapalıdır
  (tek deneme), böylece süre aşılmaz. Zaman aşımı ``RecognizerTimeoutError`` (504), diğer
  hatalar ``RecognizerError`` (503) olur (V-05).
* Skorlar JSON'dan doğrudan ``Decimal`` olarak okunur; float kullanılmaz (BR-12).
* Görsel modele gitmeden önce ``prepare_image`` ile hazırlanır (V-62, BUG-011): uzun kenarı
  1600 px'ten büyükse EXIF yönü piksellere uygulanarak 1600 px'e küçültülür ve JPEG (kalite 85)
  olarak gönderilir; 1600 px ve altı görsel büyütülmez, baytları olduğu gibi gider.
"""

import io
import json
import logging
from collections.abc import Callable, Sequence
from decimal import Decimal
from typing import Any

from google import genai
from google.genai import types
from PIL import Image, ImageOps

from fitdenge.services.food_recognizer import (
    FoodCandidate,
    RecognizerError,
    RecognizerTimeoutError,
)

logger = logging.getLogger("fitdenge.recognition.gemini")

MAX_CANDIDATES = 5
MAX_IMAGE_EDGE = 1600  # V-62: Gemini'ye giden görselin en uzun kenarı (px)
JPEG_QUALITY = 85  # V-62: küçültülen görselin JPEG kalitesi (TC-N-04 ön denemesiyle aynı)
_SCORE_MIN = Decimal("0")
_SCORE_MAX = Decimal("1")

PROMPT = (
    "Bir kalori takip uygulaması için yemek fotoğrafını tanıyorsun. Fotoğraftaki ana yiyeceği "
    "aşağıdaki besin listesinden seç. Yalnızca listedeki adları, yazıldığı gibi kullan. En olası "
    "en fazla {max_candidates} adayı, her biri için 0 ile 1 arasında bir güven skoruyla, en "
    "olasıdan başlayarak döndür. Skor, adayın fotoğraftaki yiyecek olma olasılığını yansıtsın. "
    "Fotoğrafta listedeki yiyeceklerden biri yoksa boş liste döndür.\n\nBesin listesi:\n{names}"
)


def build_prompt(food_names: Sequence[str]) -> str:
    """Modele gönderilen yönerge; besin adları satır satır."""
    return PROMPT.format(max_candidates=MAX_CANDIDATES, names="\n".join(food_names))


def response_schema() -> types.Schema:
    """Yapılandırılmış çıktı: [{name, score}], en fazla 5 öğe (kısıtlar sunucuda denetlenir)."""
    return types.Schema(
        type=types.Type.ARRAY,
        max_items=MAX_CANDIDATES,
        items=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "name": types.Schema(type=types.Type.STRING),
                "score": types.Schema(type=types.Type.NUMBER),
            },
            required=["name", "score"],
            property_ordering=["name", "score"],
        ),
    )


def _candidate(item: Any) -> FoodCandidate | None:
    if not isinstance(item, dict):
        return None
    name, score = item.get("name"), item.get("score")
    if not isinstance(name, str) or not name.strip() or not isinstance(score, Decimal):
        return None
    if not _SCORE_MIN <= score <= _SCORE_MAX:
        return None
    return FoodCandidate(name=name.strip(), score=score)


def parse_candidates(text: str | None) -> list[FoodCandidate]:
    """Model yanıtı → aday listesi (en fazla 5). Biçimi bozuk öğe atlanır; yanıtın tamamı
    çözülemezse servis hatası sayılır (503)."""
    try:
        data = json.loads(text or "", parse_float=Decimal, parse_int=Decimal)
    except json.JSONDecodeError:
        raise RecognizerError("Model yanıtı JSON değil") from None
    if not isinstance(data, list):
        raise RecognizerError("Model yanıtı liste değil")
    candidates = [c for c in (_candidate(item) for item in data) if c is not None]
    return candidates[:MAX_CANDIDATES]


def is_timeout(exc: BaseException) -> bool:
    """HTTP istemcisinin zaman aşımı istisnaları (httpx/httpx2 ``*Timeout*``)."""
    return any("Timeout" in cls.__name__ for cls in type(exc).__mro__)


def _mime_type(image_bytes: bytes) -> str:
    return "image/png" if image_bytes.startswith(b"\x89PNG") else "image/jpeg"


def _rgb(image: Image.Image) -> Image.Image:
    """JPEG için RGB; saydam alanlar beyaz zemine oturtulur."""
    if image.mode == "RGB":
        return image
    rgba = image.convert("RGBA")
    background = Image.new("RGB", rgba.size, (255, 255, 255))
    background.paste(rgba, mask=rgba.getchannel("A"))
    return background


def _shrink(image: Image.Image) -> bytes:
    image.draft("RGB", (MAX_IMAGE_EDGE, MAX_IMAGE_EDGE))  # JPEG: kod çözmeyi hızlandırır
    oriented = ImageOps.exif_transpose(image)
    oriented.thumbnail((MAX_IMAGE_EDGE, MAX_IMAGE_EDGE), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    _rgb(oriented).save(out, "JPEG", quality=JPEG_QUALITY)
    return out.getvalue()


def prepare_image(image_bytes: bytes) -> tuple[bytes, str]:
    """V-62 (BUG-011, TC-U-121): Gemini'ye gönderilecek baytlar ve MIME türü.

    Uzun kenarı ``MAX_IMAGE_EDGE``'den büyük görsel küçültülür (EXIF yönü uygulanır, en-boy
    oranı korunur, JPEG kalite 85). Küçük görsel ve Pillow'un açamadığı içerik değişmeden
    gider; açılamayan içerik için karar servisindir (503, V-05).
    """
    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            if max(image.size) <= MAX_IMAGE_EDGE:
                return image_bytes, _mime_type(image_bytes)
            return _shrink(image), "image/jpeg"
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        logger.info("Görsel küçültülemedi, olduğu gibi gönderiliyor: %s", type(exc).__name__)
        return image_bytes, _mime_type(image_bytes)


class GeminiFoodRecognizer:
    """Gemini ile fotoğraftan besin tanıma (FoodRecognizer, CO-04)."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        food_names: Callable[[], Sequence[str]],
        timeout_seconds: int,
        client: Any = None,
    ) -> None:
        self.model = model
        self._food_names = food_names
        self._names_cache: list[str] | None = None
        self._client = client or genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=timeout_seconds * 1000,
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )

    def names(self) -> list[str]:
        """Besin veritabanındaki adlar (ilk çağrıda okunur ve saklanır)."""
        if self._names_cache is None:
            self._names_cache = list(self._food_names())
        return self._names_cache

    def config(self) -> types.GenerateContentConfig:
        return types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=response_schema(),
            temperature=0,
            # NFR-02 (5 sn): sınıflandırma görevi için en düşük düşünme düzeyi ("minimal":
            # neredeyse kapalı, en düşük gecikme; Gemini 3.5 / 3.1 Flash Lite destekler).
            thinking_config=types.ThinkingConfig(thinking_level=types.ThinkingLevel.MINIMAL),
        )

    def recognize(self, image_bytes: bytes) -> list[FoodCandidate]:
        names = self.names()
        data, mime_type = prepare_image(image_bytes)
        try:
            response = self._client.models.generate_content(
                model=self.model,
                contents=[
                    types.Part.from_bytes(data=data, mime_type=mime_type),
                    build_prompt(names),
                ],
                config=self.config(),
            )
        except Exception as exc:
            # Anahtar veya istek içeriği log'a yazılmaz; yalnızca tür ve HTTP kodu.
            logger.warning("Gemini isteği başarısız: %s (%s)", type(exc).__name__, _code(exc))
            if is_timeout(exc):
                raise RecognizerTimeoutError() from None
            raise RecognizerError() from None
        return parse_candidates(response.text)


def _code(exc: BaseException) -> object:
    return getattr(exc, "code", None)
