"""Giriş, çıkış ve sunucu taraflı oturum – FR-02, NFR-04, NFR-05, UI-02, V-04, V-16.

* Oturum ``user_sessions`` tablosunda tutulur; tarayıcıya yalnızca rastgele bir token
  verilir (HttpOnly, SameSite=Lax çerez), veritabanında token'ın SHA-256 özeti saklanır.
  Çıkışta oturum kaydı silinir; silinmiş oturumun token'ı artık 401 alır (TC-N-09).
* Hatalı girişte hangi alanın yanlış olduğu söylenmez (FR-02, AC-01.4). Kayıtsız e-postada
  da parola özeti karşılaştırılır; yanıt süresi e-postanın kayıtlı olup olmadığını ele vermez.
* ``home_path``: UI-02 giriş sonrası yönlendirme (V-04).
"""

import hashlib
import secrets
from datetime import datetime
from functools import lru_cache

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from fitdenge.core.errors import UnauthorizedError
from fitdenge.core.security import hash_password, verify_password
from fitdenge.models import ApplicationStatus, ExpertApplication, User, UserRole, UserSession
from fitdenge.services.registration import normalize_email

SESSION_COOKIE = "fitdenge_session"
INVALID_CREDENTIALS_MESSAGE = "E-posta veya şifre hatalı"  # AC-01.4

# UI-02 hedef sayfaları (V-04).
HOME_USER = "/bugun"  # Kullanıcı → "Bugün"
HOME_EXPERT = "/danisanlarim"  # Onaylı uzman → "Danışanlarım"
HOME_APPLICATION = "/basvuru-durumu"  # PENDING / REJECTED uzman → "Başvuru durumu"
HOME_ADMIN = "/bekleyen-basvurular"  # Admin → "Bekleyen Başvurular"


def new_token() -> str:
    """Tahmin edilemez oturum token'ı (256 bit)."""
    return secrets.token_urlsafe(32)


def token_digest(token: str) -> str:
    """Veritabanında saklanan token özeti (64 karakter onaltılık)."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def open_session(session: Session, user: User, *, now: datetime) -> str:
    """Kullanıcı için oturum açar (flush eder) ve token'ı döndürür."""
    token = new_token()
    session.add(UserSession(user_id=user.id, token_hash=token_digest(token), created_at=now))
    session.flush()
    return token


def find_session(session: Session, token: str | None) -> UserSession | None:
    """Token'a ait oturum; yoksa None."""
    if not token:
        return None
    return session.scalar(select(UserSession).where(UserSession.token_hash == token_digest(token)))


def close_session(session: Session, user_session: UserSession) -> None:
    """FR-02: çıkışta oturum kaydı silinir."""
    session.execute(delete(UserSession).where(UserSession.id == user_session.id))


@lru_cache(maxsize=1)
def _dummy_hash() -> str:
    # Kayıtsız e-postada da bcrypt karşılaştırması yapılsın diye (süre farkı olmasın).
    return hash_password(new_token())


def authenticate(session: Session, email: str, password: str) -> User:
    """E-posta (V-16: küçük harfe çevrilir) ve parola doğruysa kullanıcıyı döndürür;
    değilse alan belirtmeyen 401 (FR-02, AC-01.4).

    FR-20, V-50: pasif hesap da aynı yoldan (bcrypt doğrulaması yapılarak) aynı 401'i alır;
    yanıt ve süre hesabın varlığını ele vermez."""
    user = session.scalar(select(User).where(User.email == normalize_email(email)))
    password_hash = user.password_hash if user is not None else _dummy_hash()
    if not verify_password(password, password_hash) or user is None or not user.is_active:
        raise UnauthorizedError(INVALID_CREDENTIALS_MESSAGE, code="INVALID_CREDENTIALS")
    return user


def latest_application_status(session: Session, user: User) -> ApplicationStatus | None:
    """Uzmanın en son başvurusunun durumu (SRS 6.3); başvurusu yoksa None."""
    return session.scalar(
        select(ExpertApplication.status)
        .where(ExpertApplication.user_id == user.id)
        .order_by(ExpertApplication.submitted_at.desc(), ExpertApplication.id.desc())
        .limit(1)
    )


def is_approved_expert(session: Session, user: User) -> bool:
    """BR-02: uzman rolünde ve son başvurusu APPROVED."""
    if user.role not in (UserRole.DIETITIAN, UserRole.COACH):
        return False
    return latest_application_status(session, user) == ApplicationStatus.APPROVED


def home_path(session: Session, user: User) -> str:
    """UI-02: role göre giriş sonrası sayfa. PENDING/REJECTED uzman → Başvuru durumu (V-04)."""
    if user.role == UserRole.ADMIN:
        return HOME_ADMIN
    if user.role == UserRole.USER:
        return HOME_USER
    return HOME_EXPERT if is_approved_expert(session, user) else HOME_APPLICATION
