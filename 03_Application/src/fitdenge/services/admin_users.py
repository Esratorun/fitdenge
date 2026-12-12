"""Admin kullanıcı yönetimi – FR-20, FR-01, FR-09, BR-01, NFR-04..NFR-06, NFR-08, V-49, V-50.

Admin üç rolü yönetir: Danışan (USER), Diyetisyen, Spor Koçu. Admin hesapları listede yer almaz
ve bu uç noktalarla değiştirilemez (404).

* Liste: ad / e-posta araması, rol ve durum (aktif / pasif) filtresi; en yeni kayıt üstte, sayfa
  başına 20, imleç ``before=<kullanıcı id>`` (V-43 ile aynı kalıp).
* Ekle (V-49): kayıtla aynı kurallar (FR-01, BR-01, V-16; uzmanda FR-09 alanları). KVKK açık
  rızasının kişiden alındığını admin beyan eder; rıza anı admin'in beyan anıdır (Clock). Admin'in
  eklediği uzman belgesiz ve doğrudan APPROVED olur; kararı veren admin'dir.
* Düzenle: ad, e-posta, doğum tarihi, boy, kilo; uzmanda uzmanlık açıklaması, özgeçmiş, aylık
  ücret. Rol ve şifre bu gövdeyle değişmez (fazladan alan 400, NFR-06).
* Şifre ata (V-50): yeni şifre FR-01 kurallarıyla, bcrypt (cost 12 ≥ 10, NFR-04) ile saklanır;
  kişinin açık oturumları kapatılır. Şifre hiçbir yerde gösterilmez ve log'a yazılmaz.
* Sil (V-50): hesap kalıcı silinmez, pasife alınır; geçmiş abonelik, oda, mesaj ve topluluk
  kayıtları korunur. Aktif aboneliği olan danışan veya uzman 409; admin kendini silemez (409).
  Pasif hesabın oturumları silinir, giriş AC-01.4 ile aynı 401'i alır, uzman listede görünmez.
"""

import logging
from dataclasses import dataclass
from datetime import date, datetime
from typing import Annotated, Any

from pydantic import AfterValidator, ValidationInfo, field_validator
from sqlalchemy import ColumnElement, delete, exists, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from fitdenge.core.errors import AppError, ConflictError, NotFoundError
from fitdenge.core.security import hash_password
from fitdenge.core.text import search_key
from fitdenge.db import begin_write
from fitdenge.models import (
    ApplicationStatus,
    ExpertApplication,
    ExpertProfile,
    Subscription,
    SubscriptionStatus,
    User,
    UserRole,
    UserSession,
)
from fitdenge.services.auth import latest_application_status
from fitdenge.services.experts import (
    ExpertFields,
    ExpertRegistrationData,
    save_profile,
)
from fitdenge.services.registration import (
    REGISTRATION_ROLES,
    ApiModel,
    HeightCm,
    RegistrationData,
    WeightKg,
    check_adult,
    check_email,
    check_full_name,
    check_password,
    create_user,
    email_taken_error,
    ensure_email_available,
    validate_registration,
)
from fitdenge.services.subscriptions import expire_due

logger = logging.getLogger("fitdenge.admin")

PAGE_SIZE = 20  # V-43 ile aynı sayfa boyu
SEARCH_MAX = 100

# AC'de metni olmayan mesajlar AC üslubunda Türkçe (V-07).
USER_NOT_FOUND = "Kullanıcı bulunamadı"
SELF_DELETE_MESSAGE = "Kendi hesabınızı silemezsiniz"
ACTIVE_SUBSCRIPTION_MESSAGE = "Aktif aboneliği olan hesap silinemez"
ALREADY_PASSIVE_MESSAGE = "Hesap zaten pasif"
PASSIVE_ACCOUNT_MESSAGE = "Pasif hesapta değişiklik yapılamaz"

EXPERT_ROLE_VALUES = frozenset({UserRole.DIETITIAN.value, UserRole.COACH.value})


# --- Gövdeler ------------------------------------------------------------------------------
class AdminUserUpdate(ApiModel):
    """FR-20 düzenleme: rol ve şifre dışındaki kayıt alanları (FR-01 kuralları, V-17, V-13)."""

    full_name: Annotated[str, AfterValidator(check_full_name)]
    email: Annotated[str, AfterValidator(check_email)]
    birth_date: date
    height_cm: HeightCm
    weight_kg: WeightKg

    @field_validator("birth_date", mode="after")
    @classmethod
    def _adult(cls, value: date, info: ValidationInfo) -> date:
        return check_adult(value, (info.context or {})["today"])  # BR-01


class AdminExpertUpdate(AdminUserUpdate, ExpertFields):
    """FR-20 uzman düzenlemesi: FR-09 alanları da (V-27, V-28)."""


class PasswordReset(ApiModel):
    """V-50: admin'in atadığı yeni şifre (FR-01: 8-64 karakter, harf + rakam)."""

    password: Annotated[str, AfterValidator(check_password)]


@dataclass(frozen=True)
class UserFilter:
    """Liste filtresi: arama metni, rol, durum (True aktif / False pasif), imleç."""

    q: str | None = None
    role: UserRole | None = None
    active: bool | None = None
    before: int | None = None


@dataclass(frozen=True)
class ManagedUser:
    """Listede ve ayrıntıda gösterilen hesap: kullanıcı, uzman profili, son başvuru durumu."""

    user: User
    profile: ExpertProfile | None
    application_status: ApplicationStatus | None


# --- Okuma ---------------------------------------------------------------------------------
def view(session: Session, user: User) -> ManagedUser:
    if user.role not in (UserRole.DIETITIAN, UserRole.COACH):
        return ManagedUser(user, None, None)
    status = latest_application_status(session, user)
    return ManagedUser(user, session.get(ExpertProfile, user.id), status)


def _conditions(filters: UserFilter) -> list[ColumnElement[bool]]:
    conditions: list[ColumnElement[bool]] = [User.role.in_(REGISTRATION_ROLES)]
    # SQLite lower() yalnızca ASCII küçültür (Issue #22); sütun ve metin Türkçe kurala göre
    # aynı anahtara çevrilir (V-55: I → ı, İ → i, ardından ı = i).
    text = search_key((filters.q or "").strip())
    if text:
        conditions.append(
            or_(
                func.tr_search_key(User.full_name).contains(text, autoescape=True),
                func.tr_search_key(User.email).contains(text, autoescape=True),
            )
        )
    if filters.role is not None:
        conditions.append(User.role == filters.role)
    if filters.active is not None:
        conditions.append(User.is_active.is_(filters.active))
    if filters.before is not None:
        conditions.append(User.id < filters.before)
    return conditions


def list_users(session: Session, filters: UserFilter) -> tuple[list[ManagedUser], int | None]:
    """FR-20 listesi: en yeni üstte 20 hesap ve sonraki sayfanın imleci (son sayfada None)."""
    users = list(
        session.scalars(
            select(User).where(*_conditions(filters)).order_by(User.id.desc()).limit(PAGE_SIZE + 1)
        )
    )
    next_before = None
    if len(users) > PAGE_SIZE:
        users = users[:PAGE_SIZE]
        next_before = users[-1].id
    return [view(session, u) for u in users], next_before


def managed_user(session: Session, user_id: int) -> User:
    """Yönetilen hesap (Danışan / Diyetisyen / Spor Koçu); yoksa veya admin ise 404."""
    user = session.get(User, user_id)
    if user is None or user.role not in REGISTRATION_ROLES:
        raise NotFoundError(USER_NOT_FOUND, code="USER_NOT_FOUND")
    return user


def _active_user(session: Session, user_id: int) -> User:
    user = managed_user(session, user_id)
    if not user.is_active:
        raise ConflictError(PASSIVE_ACCOUNT_MESSAGE, code="USER_PASSIVE")
    return user


# --- Ekle (V-49) ---------------------------------------------------------------------------
def _approved_application(user: User, admin: User, now: datetime) -> ExpertApplication:
    """V-49: belgesiz, doğrudan APPROVED başvuru kaydı; kararı veren admin (BR-02)."""
    return ExpertApplication(
        user_id=user.id,
        status=ApplicationStatus.APPROVED,
        submitted_at=now,
        decided_at=now,
        decided_by_id=admin.id,
    )


def is_expert_payload(payload: Any) -> bool:
    return isinstance(payload, dict) and payload.get("role") in EXPERT_ROLE_VALUES


def create_account(
    session: Session, admin: User, payload: Any, *, today: date, now: datetime
) -> User:
    """V-49: kayıt kurallarıyla hesap; uzman belgesiz APPROVED (karar veren admin). Commit eder."""
    model = ExpertRegistrationData if is_expert_payload(payload) else RegistrationData
    data = validate_registration(payload, today=today, model=model)
    ensure_email_available(session, data.email)
    try:
        user = create_user(session, data, now=now)  # kvkk_consent_at = beyan anı (Clock)
        if isinstance(data, ExpertRegistrationData):
            save_profile(session, user, data)
            session.add(_approved_application(user, admin, now))
        session.commit()
    except IntegrityError:
        session.rollback()  # eşzamanlı aynı e-posta: benzersizlik veritabanında korunur (V-16)
        raise email_taken_error() from None
    logger.info("FR-20: admin %d, %d numaralı hesabı ekledi (%s)", admin.id, user.id, user.role)
    return user


# --- Düzenle -------------------------------------------------------------------------------
def _ensure_email_free(session: Session, user: User, email: str) -> None:
    taken = session.scalar(select(User.id).where(User.email == email, User.id != user.id))
    if taken is not None:
        raise email_taken_error()  # AC-01.2, V-16


def update_account(
    session: Session, admin: User, user_id: int, payload: Any, *, today: date
) -> User:
    """FR-20: rol ve şifre dışındaki alanlar (Pydantic doğrulaması, fieldErrors). Commit eder."""
    user = _active_user(session, user_id)
    is_expert = user.role in (UserRole.DIETITIAN, UserRole.COACH)
    model = AdminExpertUpdate if is_expert else AdminUserUpdate
    data = validate_registration(payload, today=today, model=model)
    _ensure_email_free(session, user, data.email)
    user.full_name = data.full_name
    user.email = data.email
    user.birth_date = data.birth_date
    user.height_cm = data.height_cm
    user.weight_kg = data.weight_kg
    if isinstance(data, AdminExpertUpdate):
        save_profile(session, user, data)  # FR-12: ücret yalnızca yeni abonelikleri etkiler
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise email_taken_error() from None
    logger.info("FR-20: admin %d, %d numaralı hesabı güncelledi", admin.id, user.id)
    return user


# --- Şifre ata (V-50) ----------------------------------------------------------------------
def _close_sessions(session: Session, user: User) -> None:
    session.execute(delete(UserSession).where(UserSession.user_id == user.id))


def reset_password(session: Session, admin: User, user_id: int, data: PasswordReset) -> None:
    """V-50: yeni şifre bcrypt ile saklanır, açık oturumlar kapanır. Şifre log'a yazılmaz."""
    user = _active_user(session, user_id)
    user.password_hash = hash_password(data.password)
    _close_sessions(session, user)
    session.commit()
    logger.info("FR-20: admin %d, %d numaralı hesaba yeni şifre atadı", admin.id, user.id)


# --- Sil = pasife al (V-50) ----------------------------------------------------------------
def _has_active_subscription(session: Session, user: User) -> bool:
    return bool(
        session.scalar(
            select(
                exists().where(
                    Subscription.status == SubscriptionStatus.ACTIVE,
                    or_(Subscription.client_id == user.id, Subscription.expert_id == user.id),
                )
            )
        )
    )


def _ensure_deletable(session: Session, user: User) -> None:
    if not user.is_active:
        raise ConflictError(ALREADY_PASSIVE_MESSAGE, code="USER_PASSIVE")
    if _has_active_subscription(session, user):
        raise ConflictError(ACTIVE_SUBSCRIPTION_MESSAGE, code="ACTIVE_SUBSCRIPTION")


def deactivate(session: Session, admin: User, user_id: int, *, now: datetime) -> User:
    """V-50: kilit altında (NFR-08) süresi dolanlar EXPIRED yapılır, aktif abonelik denetlenir,
    hesap pasife alınır ve oturumları silinir. Eşzamanlı abone olma isteği kilidi bekler."""
    if user_id == admin.id:
        raise ConflictError(SELF_DELETE_MESSAGE, code="SELF_DELETE")
    session.rollback()  # önceki okumalar kapanır; kilit denetimlerden önce alınır
    begin_write(session)
    try:
        expire_due(session, now)  # V-30: süresi dolan abonelik aktif sayılmaz
        user = managed_user(session, user_id)
        _ensure_deletable(session, user)
        user.is_active = False
        _close_sessions(session, user)
        session.commit()
    except AppError:
        session.commit()  # yalnızca süre dolumu yazılmış olabilir; hesap değişmez
        raise
    except Exception:
        session.rollback()
        raise
    logger.info("FR-20: admin %d, %d numaralı hesabı pasife aldı", admin.id, user.id)
    return user
