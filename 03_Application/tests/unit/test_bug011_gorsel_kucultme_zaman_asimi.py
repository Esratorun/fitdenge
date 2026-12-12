"""BUG-011 (Issue #27) regresyon testleri – FR-04, NFR-02, NFR-03, V-05, V-62.

TC-U-121: Gemini'ye gitmeden önce uzun kenarı 1600 px'ten büyük görsel 1600 px'e küçültülür
(EXIF yönü korunur, JPEG kalitesi makul, küçük görsel büyütülmez ve olduğu gibi gider).
TC-U-122: toplam süre sınırı aşılınca 504 (mesaj aynı); arka plandaki işin sonucu yok sayılır,
sonraki isteği etkilemez.

Gemini çağrılmaz: SDK istemcisinin yerine ``generate_content`` çağrısını kaydeden sahte istemci
verilir; zaman aşımı testlerinde ``MockFoodRecognizer`` kullanılır (CO-04).
"""

import io
import logging
import threading
import time
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest
from PIL import Image

from fitdenge.core.errors import GatewayTimeoutError
from fitdenge.services.food_recognition import TIMEOUT_MESSAGE, recognize_with_timeout
from fitdenge.services.food_recognizer import (
    FoodCandidate,
    MockFoodRecognizer,
    RecognizerError,
)
from fitdenge.services.gemini_recognizer import GeminiFoodRecognizer

pytestmark = pytest.mark.unit

ORIENTATION = 0x0112  # EXIF yön etiketi
RED, BLUE = (220, 20, 20), (20, 20, 220)


class FakeModels:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def generate_content(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        return SimpleNamespace(text="[]")


def _sent(image_bytes: bytes) -> tuple[bytes, str]:
    """Görseli sahte istemcili tanıyıcıdan geçirir; Gemini'ye giden bayt ve MIME türü."""
    models = FakeModels()
    GeminiFoodRecognizer(
        api_key="test-anahtari-gercek-degil",
        model="gemini-test",
        food_names=lambda: ["Elma"],
        timeout_seconds=10,
        client=SimpleNamespace(models=models),
    ).recognize(image_bytes)
    part = models.calls[0]["contents"][0]
    return part.inline_data.data, part.inline_data.mime_type


def _image(size: tuple[int, int], fmt: str = "JPEG", orientation: int | None = None) -> bytes:
    """Sol yarısı kırmızı, sağ yarısı mavi görsel (yön denetimi için)."""
    image = Image.new("RGB", size, BLUE)
    image.paste(RED, (0, 0, size[0] // 2, size[1]))
    out = io.BytesIO()
    options: dict[str, Any] = {}
    if orientation is not None:
        exif = Image.Exif()
        exif[ORIENTATION] = orientation
        options["exif"] = exif.tobytes()
    image.save(out, fmt, **options)
    return out.getvalue()


def _open(data: bytes) -> Image.Image:
    image = Image.open(io.BytesIO(data))
    image.load()
    return image


def _close(pixel: tuple[int, ...], color: tuple[int, int, int]) -> bool:
    return all(abs(a - b) <= 40 for a, b in zip(pixel[:3], color, strict=True))


# --- TC-U-121: görsel küçültme (FR-04, NFR-02, NFR-03, V-62) ----------------------------


@pytest.mark.parametrize(
    ("size", "expected"),
    [((3200, 2400), (1600, 1200)), ((2400, 3600), (1067, 1600)), ((1601, 900), (1600, 899))],
)
def test_bug011_tc_u_121_buyuk_jpeg_uzun_kenari_1600_px_e_kuculur(
    size: tuple[int, int], expected: tuple[int, int]
) -> None:
    data, mime = _sent(_image(size))
    assert mime == "image/jpeg"
    sent = _open(data)
    assert sent.format == "JPEG"
    assert sent.size == expected  # en-boy oranı korunur, uzun kenar 1600 px


def test_bug011_tc_u_121_buyuk_png_kucultulur_jpeg_gider() -> None:
    data, mime = _sent(_image((3000, 2000), "PNG"))
    assert mime == "image/jpeg"
    assert _open(data).size == (1600, 1067)


def test_bug011_tc_u_121_exif_yonu_korunur() -> None:
    # Yön 6: görüntüleyici 90° saat yönünde döndürür; sol (kırmızı) yarı üstte görünür.
    data, _ = _sent(_image((3200, 2400), orientation=6))
    sent = _open(data)
    assert sent.size == (1200, 1600)
    assert _close(sent.getpixel((600, 200)), RED)
    assert _close(sent.getpixel((600, 1400)), BLUE)
    # Pikseller döndürüldüğü için yön etiketi yeniden uygulanmaz.
    assert sent.getexif().get(ORIENTATION, 1) == 1


def test_bug011_tc_u_121_jpeg_kalitesi_makul() -> None:
    original = _image((3200, 2400))
    data, _ = _sent(original)
    sent = _open(data)
    assert sent.size == (1600, 1200)  # küçültülmüş görselin kalitesi denetlenir
    # Nicemleme tabloları Pillow'un 75..95 kalite aralığındaki tablolarından biriyle aynı olmalı.
    reference = Image.new("RGB", (16, 16))
    tables = []
    for quality in range(75, 96):
        out = io.BytesIO()
        reference.save(out, "JPEG", quality=quality)
        tables.append(_open(out.getvalue()).quantization)
    assert sent.quantization in tables


@pytest.mark.parametrize(
    ("size", "fmt"), [((800, 600), "JPEG"), ((1600, 1200), "JPEG"), ((1200, 1600), "PNG")]
)
def test_bug011_tc_u_121_kucuk_gorsel_buyutulmez_oldugu_gibi_gider(
    size: tuple[int, int], fmt: str
) -> None:
    original = _image(size, fmt)
    data, mime = _sent(original)
    assert data == original
    assert mime == ("image/png" if fmt == "PNG" else "image/jpeg")


def test_bug011_tc_u_121_kucuk_gorselde_exif_yonu_baytlarla_korunur() -> None:
    original = _image((1200, 900), orientation=6)
    data, _ = _sent(original)
    assert data == original
    assert _open(data).getexif()[ORIENTATION] == 6


# --- TC-U-122: toplam süre sınırı ve arka plan işi (NFR-02, V-05) -----------------------


def _wait_workers() -> None:
    for thread in threading.enumerate():
        if thread.name.startswith("besin-tanima"):
            thread.join(2)


def test_bug011_tc_u_122_sure_asiminda_504_gec_gelen_sonuc_yok_sayilir(
    caplog: pytest.LogCaptureFixture,
) -> None:
    release = threading.Event()
    mock = MockFoodRecognizer(candidates=[("Elma", "0.9")], delay_seconds=30, sleep=release.wait)
    with caplog.at_level(logging.INFO, logger="fitdenge.recognition"):
        try:
            with pytest.raises(GatewayTimeoutError) as raised:
                recognize_with_timeout(mock, b"\xff\xd8\xff yavas", 0.05)
        finally:
            release.set()
        _wait_workers()
    assert raised.value.status_code == 504
    assert raised.value.message == TIMEOUT_MESSAGE  # mesaj değişmedi
    late = [r for r in caplog.records if "yok sayıldı" in r.getMessage()]
    assert len(late) == 1
    assert late[0].levelno == logging.INFO


def test_bug011_tc_u_122_gec_gelen_hata_servis_hatasi_olarak_loglanmaz(
    caplog: pytest.LogCaptureFixture,
) -> None:
    release = threading.Event()
    mock = MockFoodRecognizer(error=RecognizerError(), delay_seconds=30, sleep=release.wait)
    with caplog.at_level(logging.INFO, logger="fitdenge.recognition"):
        try:
            with pytest.raises(GatewayTimeoutError):
                recognize_with_timeout(mock, b"\xff\xd8\xff yavas", 0.05)
        finally:
            release.set()
        _wait_workers()
    assert not [r for r in caplog.records if r.levelno >= logging.ERROR]
    late = [r for r in caplog.records if "yok sayıldı" in r.getMessage()]
    assert len(late) == 1
    assert "RecognizerError" in late[0].getMessage()


def test_bug011_tc_u_122_takilan_istek_sonraki_istegi_etkilemez() -> None:
    release = threading.Event()
    slow = MockFoodRecognizer(candidates=[("Muz", "0.8")], delay_seconds=30, sleep=release.wait)
    fast = MockFoodRecognizer(candidates=[("Elma", "0.9")])
    try:
        with pytest.raises(GatewayTimeoutError):
            recognize_with_timeout(slow, b"\xff\xd8\xff ilk", 0.05)
        # Birinci istek arka planda takılıyken ikinci istek kendi sonucunu alır.
        assert recognize_with_timeout(fast, b"\xff\xd8\xff ikinci", 1) == [
            FoodCandidate("Elma", Decimal("0.9"))
        ]
    finally:
        release.set()
    _wait_workers()
    assert recognize_with_timeout(fast, b"\xff\xd8\xff ucuncu", 1) == [
        FoodCandidate("Elma", Decimal("0.9"))
    ]


class SteppedRecognizer:
    """Her adımı süre sınırından kısa, toplamı uzun süren çağrı (httpx'in adım başına
    zaman aşımını taklit eder: yazma adımlarının her biri ayrı süre alır)."""

    def __init__(self, steps: int, step_seconds: float) -> None:
        self.steps, self.step_seconds = steps, step_seconds

    def recognize(self, image_bytes: bytes) -> list[FoodCandidate]:
        for _ in range(self.steps):
            time.sleep(self.step_seconds)
        return [FoodCandidate("Elma", Decimal("0.9"))]


def test_bug011_tc_u_122_sure_siniri_adim_basina_degil_toplamdir() -> None:
    started = time.monotonic()
    with pytest.raises(GatewayTimeoutError):
        recognize_with_timeout(SteppedRecognizer(steps=6, step_seconds=0.05), b"\xff\xd8\xff", 0.12)
    assert time.monotonic() - started < 0.25
    _wait_workers()


# --- Düzeltmenin iç dalları (BUG-011, V-62) -----------------------------------------------


def test_bug011_v62_saydam_png_beyaz_zeminle_jpeg_olur() -> None:
    image = Image.new("RGBA", (3200, 1600), (0, 0, 0, 0))
    image.paste((*RED, 255), (0, 0, 1600, 1600))
    out = io.BytesIO()
    image.save(out, "PNG")
    data, mime = _sent(out.getvalue())
    sent = _open(data)
    assert (mime, sent.mode, sent.size) == ("image/jpeg", "RGB", (1600, 800))
    assert _close(sent.getpixel((400, 400)), RED)
    assert _close(sent.getpixel((1200, 400)), (255, 255, 255))


def test_bug011_nfr02_iptal_edilen_is_baslamadiysa_servis_cagrilmaz(
    caplog: pytest.LogCaptureFixture,
) -> None:
    from fitdenge.services.food_recognition import _RecognitionJob

    mock = MockFoodRecognizer(candidates=[("Elma", "0.9")])
    job = _RecognitionJob(mock, b"\xff\xd8\xff")
    assert job.finish() is False  # süre doldu, iş henüz başlamadı → iptal
    with caplog.at_level(logging.INFO, logger="fitdenge.recognition"):
        job.run()
    assert mock.calls == []
    assert job.outcome == {}
    assert "servis çağrılmadı" in caplog.text


def test_bug011_nfr02_sonuc_suresinde_geldiyse_kullanilir() -> None:
    from fitdenge.services.food_recognition import _RecognitionJob

    job = _RecognitionJob(MockFoodRecognizer(candidates=[("Elma", "0.9")]), b"\xff\xd8\xff")
    job.run()
    assert job.finish() is True
    assert job.outcome == {"candidates": [FoodCandidate("Elma", Decimal("0.9"))]}
