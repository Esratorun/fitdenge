"""M4 Uzman doğrulama – FR-09, FR-10, BR-02, BR-07, BR-09, SRS 6.3, NFR-06, UC-03, V-04, V-06,
V-08, V-09, V-10, V-11, V-25, V-26, V-27, V-28.

* Uzman alanları (FR-09): uzmanlık açıklaması ve özgeçmiş kırpılarak sayılır (V-27), aylık ücret
  100-10000 TL, en fazla iki ondalık, Decimal (V-28). Kayıtta FR-01 alanlarıyla birlikte
  (``ExpertRegistrationData``, V-06), yeniden başvuruda yalnızca uzman alanları (V-25).
* Belgeler (BR-09): başvuruda 1-3 belge; PDF, JPG veya PNG, her biri en fazla 5 MB
  (5.242.880 bayt, V-09). Tür içerikten (magic byte) belirlenir ve dosya adının uzantısıyla
  uyuşmalıdır (TC-I-58); boyut aşımı 413 (AC-06.2, V-10), diğer hatalar 400.
* BR-07 (V-25): PENDING başvuru varken, APPROVED olduktan sonra, 3 başvuru yapılmışsa ve ret
  tarihinden 7 takvim günü geçmeden yeni başvuru yapılamaz (409, V-11). Her başvuru ayrı kayıttır
  ve kendi belgeleriyle saklanır; uzman alanları profilde tutulur ve yeniden başvuruda
  güncellenir. Profil güncellemesi ve başvuru tek transaction'dadır: herhangi bir ret profili
  değiştirmez.
* FR-10: admin PENDING başvuruyu onaylar veya en az 10 karakterlik gerekçeyle reddeder; son
  durumdaki başvuruya işlem 409 (SRS 6.3).
"""

import logging
import uuid
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Any, BinaryIO, Protocol

from pydantic import AfterValidator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from fitdenge.core.clock import local_date
from fitdenge.core.errors import (
    AppError,
    ConflictError,
    NotFoundError,
    PayloadTooLargeError,
    ValidationAppError,
)
from fitdenge.models import (
    EXPERT_ROLES,
    ApplicationDocument,
    ApplicationStatus,
    ExpertApplication,
    ExpertProfile,
    Subscription,
    SubscriptionStatus,
    User,
)
from fitdenge.services.registration import ApiModel, RegistrationData, validate_registration

logger = logging.getLogger("fitdenge.experts")

# AC'lerdeki mesajlar birebir (UI-04).
UNDER_REVIEW_MESSAGE = "Başvurunuz incelemede"  # AC-06.1
DOCUMENT_TOO_LARGE_MESSAGE = "Dosya en fazla 5 MB olabilir"  # AC-06.2
REASON_TOO_SHORT_MESSAGE = "Gerekçe en az 10 karakter olmalı"  # AC-07.2

# AC'de metni olmayan mesajlar AC üslubunda Türkçe (V-07).
SPECIALTY_REQUIRED = "Uzmanlık alanı zorunludur"
SPECIALTY_TOO_LONG = "Uzmanlık alanı en fazla 100 karakter olabilir"
BIO_LENGTH = "Özgeçmiş 50-1000 karakter olmalı"
FEE_RANGE = "Aylık ücret 100-10000 TL arasında olmalı"
FEE_PLACES = "Aylık ücret en fazla iki ondalık basamak içermeli"
DOCUMENT_COUNT = "En az 1, en fazla 3 belge yüklenmeli"
DOCUMENT_TYPE = "Belge PDF, JPG veya PNG olmalı"
PENDING_EXISTS_MESSAGE = "İncelemede bir başvurunuz var; yeni başvuru yapılamaz"
ALREADY_APPROVED_MESSAGE = "Başvurunuz onaylandı; yeniden başvuru yapılamaz"
LIMIT_REACHED_MESSAGE = "En fazla 3 başvuru yapılabilir; başvuru hakkınız bitti"
ALREADY_DECIDED_MESSAGE = "Bu başvuru sonuçlandırılmış; yeniden işlem yapılamaz"
APPLICATION_NOT_FOUND = "Başvuru bulunamadı"
DOCUMENT_NOT_FOUND = "Belge bulunamadı"

SPECIALTY_MAX = 100  # V-27: expert_profiles.specialty_description sütunu
BIO_MIN, BIO_MAX = 50, 1000  # FR-09, V-27
FEE_MIN, FEE_MAX = Decimal(100), Decimal(10000)  # FR-09, V-28
FEE_EXPONENT = -2  # V-28: en fazla iki ondalık (kuruş)
KURUS = Decimal("0.01")
REASON_MIN = 10  # FR-10
MAX_APPLICATIONS = 3  # BR-07 (ilk başvuru dahil, V-25)
REAPPLY_AFTER_DAYS = 7  # BR-07, V-08: takvim günü
MEGABYTE = 1_048_576  # V-09
MAX_DOCUMENT_BYTES = 5 * MEGABYTE  # BR-09: 5.242.880 bayt
MIN_DOCUMENTS, MAX_DOCUMENTS = 1, 3  # BR-09

# İçerik (magic byte) → MIME türü ve izin verilen uzantılar (BR-09, TC-I-58).
_SIGNATURES: tuple[tuple[bytes, str, tuple[str, ...]], ...] = (
    (b"%PDF-", "application/pdf", (".pdf",)),
    (b"\xff\xd8\xff", "image/jpeg", (".jpg", ".jpeg")),
    (b"\x89PNG\r\n\x1a\n", "image/png", (".png",)),
)
_EXTENSIONS = {mime: extensions[0] for _magic, mime, extensions in _SIGNATURES}


# --- FR-09 alanları ------------------------------------------------------------------------
def check_specialty(value: str) -> str:
    """V-27: kırpılır; kırpılmış metin 1-100 karakter, yalnızca boşluk boş sayılır."""
    text = value.strip()
    if not text:
        raise ValueError(SPECIALTY_REQUIRED)
    if len(text) > SPECIALTY_MAX:
        raise ValueError(SPECIALTY_TOO_LONG)
    return text


def check_bio(value: str) -> str:
    """FR-09, V-27: özgeçmiş kırpılarak sayılır; 50-1000 karakter."""
    text = value.strip()
    if not BIO_MIN <= len(text) <= BIO_MAX:
        raise ValueError(BIO_LENGTH)
    return text


def check_fee(value: Decimal) -> Decimal:
    """FR-09, V-28: 100-10000 TL, en fazla iki ondalık; yuvarlanmaz, Decimal saklanır."""
    if not value.is_finite() or not FEE_MIN <= value <= FEE_MAX:
        raise ValueError(FEE_RANGE)
    exponent = value.as_tuple().exponent
    if isinstance(exponent, int) and exponent < FEE_EXPONENT:
        raise ValueError(FEE_PLACES)  # V-28: 3+ ondalık yuvarlanmaz, reddedilir
    return value.quantize(KURUS)


MonthlyFee = Annotated[Decimal, AfterValidator(check_fee)]


class ExpertFields(ApiModel):
    """FR-09 uzman alanları (V-25: yeniden başvuru gövdesi)."""

    specialty_description: Annotated[str, AfterValidator(check_specialty)]
    bio: Annotated[str, AfterValidator(check_bio)]
    monthly_fee: MonthlyFee


class ExpertRegistrationData(RegistrationData, ExpertFields):
    """FR-09: FR-01 kayıt alanları + uzman alanları (V-06: 18 yaş ve KVKK uzmana da)."""


class FeeUpdate(ApiModel):
    """V-26: uzman aylık ücretini profilinden değiştirir (V-28 doğrulaması)."""

    monthly_fee: MonthlyFee


# --- BR-09 belgeler ------------------------------------------------------------------------
class UploadLike(Protocol):
    """Yüklenen dosyanın kullanılan kısmı (Starlette ``UploadFile``)."""

    filename: str | None
    file: BinaryIO


@dataclass(frozen=True)
class DocumentUpload:
    """Doğrulanmış belge: özgün ad, içerikten türü ve baytlar."""

    filename: str
    content_type: str
    data: bytes


def document_mime(data: bytes, filename: str) -> str | None:
    """BR-09, TC-I-58: içerik PDF/JPG/PNG ve uzantı içerikle uyuşuyorsa MIME türü; değilse None."""
    extension = Path(filename).suffix.lower()
    for magic, mime, extensions in _SIGNATURES:
        if data.startswith(magic):
            return mime if extension in extensions else None
    return None


def read_document(upload: UploadLike) -> DocumentUpload:
    """Tek belge: boyut (413, V-10) ve tür (400). Sınırın bir bayt fazlası okunur."""
    data = upload.file.read(MAX_DOCUMENT_BYTES + 1)
    if len(data) > MAX_DOCUMENT_BYTES:
        raise PayloadTooLargeError(
            DOCUMENT_TOO_LARGE_MESSAGE, field_errors={"documents": DOCUMENT_TOO_LARGE_MESSAGE}
        )
    filename = Path(upload.filename or "").name
    mime = document_mime(data, filename)
    if mime is None:
        raise ValidationAppError(field_errors={"documents": DOCUMENT_TYPE})
    return DocumentUpload(filename=filename[:255], content_type=mime, data=data)


def read_documents(uploads: list[UploadLike]) -> list[DocumentUpload]:
    """BR-09: başvuruda 1-3 belge; her biri ``read_document`` kurallarıyla."""
    if not MIN_DOCUMENTS <= len(uploads) <= MAX_DOCUMENTS:
        raise ValidationAppError(field_errors={"documents": DOCUMENT_COUNT})
    return [read_document(upload) for upload in uploads]


def _attempt[T](action: Callable[[], T]) -> tuple[T | None, AppError | None]:
    try:
        return action(), None
    except (ValidationAppError, PayloadTooLargeError) as exc:
        return None, exc


def _combined_error(errors: list[AppError]) -> AppError:
    """Alan ve belge hataları tek yanıtta (NFR-06, UI-04); belge boyutu varsa 413 (V-10)."""
    field_errors: dict[str, str] = {}
    for error in errors:
        field_errors.update(error.field_errors)
    too_large = [e for e in errors if isinstance(e, PayloadTooLargeError)]
    if too_large:
        return PayloadTooLargeError(too_large[0].message, field_errors=field_errors)
    return ValidationAppError(errors[0].message, field_errors=field_errors)


def validate_application[T: ApiModel](
    payload: Any, uploads: list[UploadLike], *, today: date, model: type[T]
) -> tuple[T, list[DocumentUpload]]:
    """Gövde (``model``) ve belgeler birlikte doğrulanır; tüm hatalar tek seferde döner."""
    data, data_error = _attempt(lambda: validate_registration(payload, today=today, model=model))
    documents, document_error = _attempt(lambda: read_documents(uploads))
    errors = [e for e in (data_error, document_error) if e is not None]
    if errors:
        raise _combined_error(errors)
    assert data is not None and documents is not None
    return data, documents


# --- BR-07 yeniden başvuru (V-25) ----------------------------------------------------------
def applications_of(session: Session, user: User) -> list[ExpertApplication]:
    """Hesabın başvuruları, en yeniden eskiye (SRS 6.3)."""
    return list(
        session.scalars(
            select(ExpertApplication)
            .where(ExpertApplication.user_id == user.id)
            .order_by(ExpertApplication.submitted_at.desc(), ExpertApplication.id.desc())
        )
    )


def reapply_date(application: ExpertApplication) -> date | None:
    """V-04, V-08: REJECTED başvuruda yeniden başvurulabilecek ilk gün (ret günü + 7)."""
    if application.status != ApplicationStatus.REJECTED or application.decided_at is None:
        return None
    return local_date(application.decided_at) + timedelta(days=REAPPLY_AFTER_DAYS)


def tr_date(value: date) -> str:
    """Kullanıcıya gösterilen tarih (GG.AA.YYYY)."""
    return value.strftime("%d.%m.%Y")


def reapply_too_early_message(available_on: date) -> str:
    """AC-06.3: yeniden başvurulabilecek tarih gösterilir."""
    return f"Yeniden başvuru {tr_date(available_on)} tarihinden itibaren yapılabilir"


def reapply_block(applications: list[ExpertApplication], today: date) -> ConflictError | None:
    """BR-07 karar tablosu (Test_Design §3.3, R1-R5); engel yoksa None."""
    if any(a.status == ApplicationStatus.PENDING for a in applications):
        return ConflictError(PENDING_EXISTS_MESSAGE, code="APPLICATION_PENDING")  # R1
    if applications and applications[0].status == ApplicationStatus.APPROVED:
        return ConflictError(ALREADY_APPROVED_MESSAGE, code="ALREADY_APPROVED")  # R2
    if len(applications) >= MAX_APPLICATIONS:
        return ConflictError(LIMIT_REACHED_MESSAGE, code="APPLICATION_LIMIT")  # R3
    available_on = reapply_date(applications[0]) if applications else None
    if available_on is not None and today < available_on:
        return ConflictError(  # R4
            reapply_too_early_message(available_on), code="REAPPLY_TOO_EARLY"
        )
    return None  # R5


def ensure_can_apply(session: Session, user: User, today: date) -> None:
    """BR-07: koşul sağlanmıyorsa 409; başvuru ve profil değişmez (V-25)."""
    block = reapply_block(applications_of(session, user), today)
    if block is not None:
        raise block


# --- Kayıt ve başvuru oluşturma -----------------------------------------------------------
def save_profile(session: Session, user: User, fields: ExpertFields) -> ExpertProfile:
    """FR-09, V-25: uzman alanları profilde tutulur; yeniden başvuruda güncellenir."""
    profile = session.get(ExpertProfile, user.id)
    if profile is None:
        profile = ExpertProfile(user_id=user.id)
        session.add(profile)
    profile.specialty_description = fields.specialty_description
    profile.bio = fields.bio
    profile.monthly_fee = fields.monthly_fee
    return profile


class DocumentStore:
    """Belge dosyaları ``upload_dir/<başvuru id>/<rastgele ad>`` altında; veritabanında göreli
    yol. Transaction geri alınırsa yazılan dosyalar ``discard`` ile silinir."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.written: list[Path] = []

    def save(self, application_id: int, document: DocumentUpload) -> str:
        relative = f"{application_id}/{uuid.uuid4().hex}{_EXTENSIONS[document.content_type]}"
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(document.data)
        self.written.append(target)
        return relative

    def discard(self) -> None:
        for path in self.written:
            path.unlink(missing_ok=True)
        self.written.clear()

    def resolve(self, stored_path: str) -> Path:
        """Saklanan göreli yol; kök dışına çıkan yol reddedilir (404)."""
        root = self.root.resolve()
        path = (root / stored_path).resolve()
        if root not in path.parents or not path.is_file():
            raise NotFoundError(DOCUMENT_NOT_FOUND)
        return path


def create_application(
    session: Session,
    user: User,
    documents: Iterable[DocumentUpload],
    store: DocumentStore,
    *,
    now: datetime,
) -> ExpertApplication:
    """PENDING başvuru ve belgeleri (flush eder, commit etmez; FR-09, SRS 6.3)."""
    application = ExpertApplication(
        user_id=user.id, status=ApplicationStatus.PENDING, submitted_at=now
    )
    session.add(application)
    session.flush()
    for document in documents:
        session.add(
            ApplicationDocument(
                application_id=application.id,
                original_filename=document.filename,
                stored_path=store.save(application.id, document),
                content_type=document.content_type,
                size_bytes=len(document.data),
                uploaded_at=now,
            )
        )
    session.flush()
    return application


def commit_or_discard(session: Session, store: DocumentStore) -> None:
    """Tek transaction: commit başarısızsa geri alınır ve yazılan belgeler silinir (NFR-08)."""
    try:
        session.commit()
    except Exception:
        session.rollback()
        store.discard()
        raise


# --- FR-10 admin ----------------------------------------------------------------------------
def pending_applications(session: Session) -> list[ExpertApplication]:
    """FR-10: bekleyen başvurular, en eskiden yeniye."""
    return list(
        session.scalars(
            select(ExpertApplication)
            .where(ExpertApplication.status == ApplicationStatus.PENDING)
            .order_by(ExpertApplication.submitted_at, ExpertApplication.id)
        )
    )


def documents_of(session: Session, application: ExpertApplication) -> list[ApplicationDocument]:
    return list(
        session.scalars(
            select(ApplicationDocument)
            .where(ApplicationDocument.application_id == application.id)
            .order_by(ApplicationDocument.id)
        )
    )


def get_application(session: Session, application_id: int) -> ExpertApplication:
    application = session.get(ExpertApplication, application_id)
    if application is None:
        raise NotFoundError(APPLICATION_NOT_FOUND)
    return application


def _pending(session: Session, application_id: int) -> ExpertApplication:
    """SRS 6.3: yalnızca PENDING başvuru karara bağlanır; son durum 409 (V-11)."""
    application = get_application(session, application_id)
    if application.status != ApplicationStatus.PENDING:
        raise ConflictError(ALREADY_DECIDED_MESSAGE, code="APPLICATION_DECIDED")
    return application


def approve(
    session: Session, application_id: int, admin: User, *, now: datetime
) -> ExpertApplication:
    """FR-10, AC-07.1: APPROVED; uzman "Onaylı Uzman" olur ve listelenir (BR-02)."""
    application = _pending(session, application_id)
    application.status = ApplicationStatus.APPROVED
    application.decided_at = now
    application.decided_by_id = admin.id
    session.commit()
    return application


def check_reason(reason: str | None) -> str:
    """FR-10, AC-07.2: gerekçe kırpılarak en az 10 karakter (V-29)."""
    text = (reason or "").strip()
    if len(text) < REASON_MIN:
        raise ValidationAppError(
            REASON_TOO_SHORT_MESSAGE, field_errors={"reason": REASON_TOO_SHORT_MESSAGE}
        )
    return text


def reject(
    session: Session, application_id: int, admin: User, reason: str | None, *, now: datetime
) -> ExpertApplication:
    """FR-10, UC-03 4a: REJECTED; gerekçe ve ret + 7 gün uzmana gösterilir (V-04)."""
    application = _pending(session, application_id)
    application.rejection_reason = check_reason(reason)
    application.status = ApplicationStatus.REJECTED
    application.decided_at = now
    application.decided_by_id = admin.id
    session.commit()
    return application


# --- Uzman ekranları -----------------------------------------------------------------------
def is_expert(user: User) -> bool:
    return user.role in EXPERT_ROLES


def active_clients(session: Session, expert: User) -> list[tuple[Subscription, User]]:
    """Danışanlarım: uzmanın ACTIVE abonelikleri ve danışanları (aboneliklerle M5'te dolar)."""
    rows = session.execute(
        select(Subscription, User)
        .join(User, User.id == Subscription.client_id)
        .where(
            Subscription.expert_id == expert.id,
            Subscription.status == SubscriptionStatus.ACTIVE,
        )
        .order_by(Subscription.started_at, Subscription.id)
    )
    return [(subscription, client) for subscription, client in rows.tuples()]


def application_count(session: Session, user: User) -> int:
    return (
        session.scalar(
            select(func.count())
            .select_from(ExpertApplication)
            .where(ExpertApplication.user_id == user.id)
        )
        or 0
    )
