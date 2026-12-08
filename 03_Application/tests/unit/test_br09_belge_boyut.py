"""FR-17 gönderi görseli boyut ve tür doğrulaması – TC-U-110; NFR-06, V-09, V-10
(Test_Design §2.9).

5 MB = 5.242.880 bayt (V-09): sınır kabul, bir bayt fazlası 413 (V-10). Tür içerikten (magic
byte) belirlenir ve uzantıyla uyuşmalıdır; yalnızca JPG/PNG (PDF belge türü görselde kabul edilmez).
"""

import io
from dataclasses import dataclass
from typing import BinaryIO

import pytest

from fitdenge.core.errors import PayloadTooLargeError, ValidationAppError
from fitdenge.services.community import (
    IMAGE_COUNT,
    IMAGE_TOO_LARGE,
    IMAGE_TYPE,
    MAX_IMAGE_BYTES,
    read_image,
    read_images,
)
from tests.factories import JPEG_MAGIC, MB, PDF_MAGIC, PNG_MAGIC

pytestmark = pytest.mark.unit


@dataclass
class FakeUpload:
    filename: str | None
    file: BinaryIO


def _upload(magic: bytes, name: str, size: int = MB) -> FakeUpload:
    return FakeUpload(name, io.BytesIO(magic + b"\0" * (size - len(magic))))


def test_tc_u_110_gonderi_gorseli_5_242_880() -> None:
    assert MAX_IMAGE_BYTES == 5_242_880
    accepted = read_image(_upload(JPEG_MAGIC, "ogun.jpg", 5_242_880))
    assert (accepted.content_type, len(accepted.data)) == ("image/jpeg", 5_242_880)
    with pytest.raises(PayloadTooLargeError) as exc:
        read_image(_upload(JPEG_MAGIC, "ogun.jpg", 5_242_881))
    assert exc.value.status_code == 413
    assert exc.value.field_errors == {"image": IMAGE_TOO_LARGE}


@pytest.mark.parametrize(
    ("magic", "name"),
    [
        (PDF_MAGIC, "ogun.jpg"),  # içerik PDF, uzantı JPG (TC-I-58)
        (PDF_MAGIC, "ogun.pdf"),  # belge türü görsel değildir
        (PNG_MAGIC, "ogun.jpg"),  # uzantı içerikle uyuşmuyor
        (b"GIF89a", "ogun.gif"),
        (b"MZ\x90\x00", "ogun.jpg"),
    ],
)
def test_fr17_nfr06_gorsel_turu_icerikle_denetlenir(magic: bytes, name: str) -> None:
    with pytest.raises(ValidationAppError) as exc:
        read_image(_upload(magic, name))
    assert exc.value.field_errors == {"image": IMAGE_TYPE}


def test_fr17_png_kabul_ve_en_fazla_bir_gorsel() -> None:
    assert read_image(_upload(PNG_MAGIC, "kart.PNG")).content_type == "image/png"
    assert read_images([]) is None
    with pytest.raises(ValidationAppError) as exc:
        read_images([_upload(JPEG_MAGIC, "a.jpg"), _upload(JPEG_MAGIC, "b.jpg")])
    assert exc.value.field_errors == {"image": IMAGE_COUNT}
