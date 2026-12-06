"""BR-09 belge doğrulaması – TC-U-01..TC-U-03, TC-U-52..TC-U-58; FR-09, AC-06.2, NFR-06, V-09,
V-10 (Test_Design §1.2, §2.9).

Tür içerikten (magic byte) belirlenir ve uzantıyla uyuşmalıdır; boyut 5 MB = 5.242.880 bayt
(V-09); aşım 413 (V-10); sayı 1-3.
"""

import io
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import pytest

from fitdenge.core.errors import PayloadTooLargeError, ValidationAppError
from fitdenge.services.experts import (
    DOCUMENT_COUNT,
    DOCUMENT_TOO_LARGE_MESSAGE,
    DOCUMENT_TYPE,
    MAX_DOCUMENT_BYTES,
    document_mime,
    read_document,
    read_documents,
)
from tests.factories import JPEG_MAGIC, MB, PDF_MAGIC, PNG_MAGIC

pytestmark = pytest.mark.unit


@dataclass
class FakeUpload:
    filename: str | None
    file: BinaryIO


def _upload(magic: bytes, name: str, size: int = MB) -> FakeUpload:
    return FakeUpload(name, io.BytesIO(magic + b"\0" * (size - len(magic))))


@pytest.mark.parametrize(
    ("magic", "name", "mime"),
    [
        (PDF_MAGIC, "diploma.pdf", "application/pdf"),
        (JPEG_MAGIC, "sertifika.jpg", "image/jpeg"),
        (JPEG_MAGIC, "sertifika.JPEG", "image/jpeg"),
        (PNG_MAGIC, "sertifika.png", "image/png"),
    ],
)
def test_tc_u_01_pdf_jpg_png_belge_kabul(magic: bytes, name: str, mime: str) -> None:
    """TC-U-01: 1 MB PDF, JPG, PNG (her biri ayrı) doğrulamayı geçer."""
    document = read_document(_upload(magic, name))
    assert document.content_type == mime
    assert len(document.data) == MB
    assert document.filename == name


def _type_error(upload: FakeUpload) -> None:
    with pytest.raises(ValidationAppError) as raised:
        read_document(upload)
    assert raised.value.status_code == 400
    assert raised.value.field_errors == {"documents": DOCUMENT_TYPE}


def test_tc_u_02_docx_belge_reddedilir() -> None:
    """TC-U-02: DOCX (ZIP imzası) – alan hatası (belge türü)."""
    _type_error(_upload(b"PK\x03\x04", "diploma.docx"))


def test_tc_u_03_gif_belge_reddedilir() -> None:
    """TC-U-03: GIF – alan hatası (belge türü)."""
    _type_error(_upload(b"GIF89a", "sertifika.gif"))


@pytest.mark.parametrize(
    ("magic", "name"),
    [
        (PDF_MAGIC, "diploma.jpg"),  # TC-I-58: içerik PDF, uzantı .jpg
        (b"MZ\x90\x00", "diploma.jpg"),  # TC-I-58: içerik EXE
        (JPEG_MAGIC, "sertifika.pdf"),
        (PNG_MAGIC, "sertifika"),  # uzantı yok
    ],
)
def test_tc_i_58_uzanti_icerikle_uyusmazsa_ret(magic: bytes, name: str) -> None:
    _type_error(_upload(magic, name))


def test_document_mime_uzanti_buyuk_kucuk_harf_duyarsiz() -> None:
    assert document_mime(PDF_MAGIC, "DIPLOMA.PDF") == "application/pdf"
    assert document_mime(b"", "bos.pdf") is None


def test_v09_sinir_5_mb_5242880_bayt() -> None:
    assert MAX_DOCUMENT_BYTES == 5 * 1_048_576 == 5_242_880


@pytest.mark.parametrize("size", [MAX_DOCUMENT_BYTES - 1, MAX_DOCUMENT_BYTES])
def test_tc_u_52_53_belge_5_mb_eksi_1_ve_tam_5_mb_kabul(size: int) -> None:
    """TC-U-52: 5.242.879 bayt; TC-U-53: 5.242.880 bayt (tam 5 MB) kabul."""
    assert len(read_document(_upload(PDF_MAGIC, "diploma.pdf", size)).data) == size


def test_tc_u_54_belge_5_mb_arti_1_bayt_413() -> None:
    """TC-U-54, AC-06.2: 5.242.881 bayt → 413, "Dosya en fazla 5 MB olabilir"."""
    with pytest.raises(PayloadTooLargeError) as raised:
        read_document(_upload(PDF_MAGIC, "diploma.pdf", MAX_DOCUMENT_BYTES + 1))
    assert raised.value.status_code == 413
    assert raised.value.message == DOCUMENT_TOO_LARGE_MESSAGE == "Dosya en fazla 5 MB olabilir"
    assert raised.value.field_errors == {"documents": DOCUMENT_TOO_LARGE_MESSAGE}


def _uploads(count: int) -> list[FakeUpload]:
    return [_upload(PDF_MAGIC, f"belge{i}.pdf", 1024) for i in range(count)]


@pytest.mark.parametrize("count", [0, 4])
def test_tc_u_55_58_belge_sayisi_0_ve_4_ret(count: int) -> None:
    """TC-U-55: 0 belge; TC-U-58: 4 belge → alan: belgeler."""
    with pytest.raises(ValidationAppError) as raised:
        read_documents(_uploads(count))
    assert raised.value.field_errors == {"documents": DOCUMENT_COUNT}


@pytest.mark.parametrize("count", [1, 3])
def test_tc_u_56_57_belge_sayisi_1_ve_3_kabul(count: int) -> None:
    """TC-U-56: 1 belge; TC-U-57: 3 belge kabul."""
    assert len(read_documents(_uploads(count))) == count


# --- Belge deposu: tek transaction (FR-09, V-25) -------------------------------------------
class _FailingSession:
    """Commit'te hata veren en küçük oturum (rollback çağrısını kaydeder)."""

    def __init__(self) -> None:
        self.rolled_back = False

    def commit(self) -> None:
        raise RuntimeError("benzetilmiş commit hatası")

    def rollback(self) -> None:
        self.rolled_back = True


def test_v25_commit_basarisizsa_geri_alinir_ve_yazilan_belgeler_silinir(tmp_path: Path) -> None:
    from fitdenge.services.experts import DocumentStore, DocumentUpload, commit_or_discard

    store = DocumentStore(tmp_path)
    relative = store.save(7, DocumentUpload("diploma.pdf", "application/pdf", PDF_MAGIC))
    assert (tmp_path / relative).is_file()
    session = _FailingSession()
    with pytest.raises(RuntimeError):
        commit_or_discard(session, store)  # type: ignore[arg-type]
    assert session.rolled_back is True
    assert not (tmp_path / relative).exists()
    assert store.written == []
