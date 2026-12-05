"""FR-04 fotoğraf boyutu (BVA) – TC-U-72..74; V-09, V-10, NFR-06 (Test_Design §2.12).

10 MB = 10.485.760 bayt (V-09). Sınırın üstü 413 (V-10); tür içerikten (magic byte) denetlenir.
"""

import io

import pytest

from fitdenge.core.errors import PayloadTooLargeError, ValidationAppError
from fitdenge.services.food_recognition import (
    MAX_PHOTO_BYTES,
    PHOTO_TOO_LARGE_MESSAGE,
    PHOTO_TYPE_MESSAGE,
    photo_mime,
    read_photo,
    recognize_photo,
)
from fitdenge.services.food_recognizer import MockFoodRecognizer
from tests.factories import jpeg_bytes, png_bytes

pytestmark = pytest.mark.unit


def test_tc_u_72_jpg_10_485_759_bayt() -> None:
    data = jpeg_bytes(10_485_759)
    assert read_photo(io.BytesIO(data)) == data


def test_tc_u_73_jpg_10_485_760_bayt() -> None:
    assert MAX_PHOTO_BYTES == 10_485_760
    data = jpeg_bytes(10_485_760)
    assert read_photo(io.BytesIO(data)) == data


def test_tc_u_74_jpg_10_485_761_bayt() -> None:
    """413; servis çağrılmaz (SRS 6.2 K1).

    Çağrıyı kaydeden sahte tanıyıcı (``MockFoodRecognizer.calls``) üretim akışı
    ``recognize_photo``'ya verilir: doğrulama servisten sonra yapılsaydı ya da hiç yapılmasaydı
    ``calls`` dolu olur ve test KIRMIZI olurdu (PR #5 onay notu 4; eski sürüm ``mock.recognize``'ı
    ``read_photo`` sonucuyla kendisi çağırdığı için bu durumu yakalayamıyordu).
    """
    kaydeden = MockFoodRecognizer(candidates=[("Elma", "0.9")])
    with pytest.raises(PayloadTooLargeError) as raised:
        recognize_photo(io.BytesIO(jpeg_bytes(10_485_761)), lambda: kaydeden, 10)
    assert raised.value.status_code == 413
    assert raised.value.field_errors == {"photo": PHOTO_TOO_LARGE_MESSAGE}
    assert kaydeden.calls == []


def test_tc_u_74_kontrol_gecerli_fotografta_kaydeden_sahte_cagriyi_gorur() -> None:
    """Sahte nesnenin çağrıyı gerçekten kaydettiğinin kontrolü: geçerli fotoğrafta servis bir kez
    çağrılır (``calls`` boş kalsaydı TC-U-74'teki ``calls == []`` anlamsız olurdu)."""
    kaydeden = MockFoodRecognizer(candidates=[("Elma", "0.9")])
    data = jpeg_bytes(100)
    assert [c.name for c in recognize_photo(io.BytesIO(data), lambda: kaydeden, 10)] == ["Elma"]
    assert kaydeden.calls == [data]


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (jpeg_bytes(10), "image/jpeg"),
        (png_bytes(10), "image/png"),
        (b"GIF89a" + b"\0" * 10, None),
        (b"%PDF-1.7" + b"\0" * 10, None),
        (b"MZ" + b"\0" * 10, None),
        (b"", None),
    ],
    ids=["jpg", "png", "gif", "pdf", "exe", "bos"],
)
def test_nfr06_fotograf_turu_icerikten_belirlenir(data: bytes, expected: str | None) -> None:
    assert photo_mime(data) == expected


def test_nfr06_gecersiz_tur_400_alan_photo() -> None:
    with pytest.raises(ValidationAppError) as raised:
        read_photo(io.BytesIO(b"GIF89a" + b"\0" * 100))
    assert raised.value.status_code == 400
    assert raised.value.field_errors == {"photo": PHOTO_TYPE_MESSAGE}
