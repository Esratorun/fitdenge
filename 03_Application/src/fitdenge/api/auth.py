"""Kimlik uç noktaları – FR-01, FR-02, BR-01, NFR-04, NFR-05, NFR-06, UI-02, V-06, V-16, V-19.

* ``POST /auth/register``: FR-01 kaydı (ortak kurallar ``services.registration``);
  başarılı kayıtta oturum otomatik açılır ve rolün ana sayfası döner (V-19; AC-01.1, UI-02).
* ``POST /auth/login``: FR-02 girişi; hatada alan belirtmeyen genel mesaj (AC-01.4).
* ``POST /auth/logout``: FR-02 çıkışı; sunucu oturumu silinir, çerez temizlenir.

Uzman kaydı (FR-09: uzmanlık açıklaması, özgeçmiş, ücret, belgeler; BR-07, BR-09) M4
kapsamındadır ve henüz yoktur. Diyetisyen / Spor Koçu rolüyle gelen istek, ortak FR-01
kuralları (V-06: 18 yaş, KVKK) geçtikten sonra açık bir mesajla 400 ile reddedilir; M4
uzman kaydını aynı ortak servisle ekleyecektir.
"""

from typing import Any

from fastapi import APIRouter, Body, Depends, Request, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from fitdenge.api.deps import current_session
from fitdenge.api.schemas import LoginData, MeResponse, me_response
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.core.errors import ValidationAppError
from fitdenge.db import get_db
from fitdenge.models import EXPERT_ROLES, UserSession
from fitdenge.services.auth import (
    SESSION_COOKIE,
    authenticate,
    close_session,
    open_session,
)
from fitdenge.services.registration import (
    create_user,
    email_taken_error,
    ensure_email_available,
    validate_registration,
)

router = APIRouter(prefix="/auth", tags=["kimlik"])

EXPERT_REGISTRATION_CLOSED = (
    "Diyetisyen ve Spor Koçu kaydı henüz açılmadı; şimdilik Kullanıcı rolüyle kaydolabilirsiniz"
)


def cookie_secure(request: Request) -> bool:
    """V-21: Secure bayrağı SESSION_COOKIE_SECURE ayarından gelir (varsayılan false)."""
    return bool(request.app.state.settings.session_cookie_secure)


def set_session_cookie(response: Response, token: str, *, secure: bool) -> None:
    """Oturum çerezi: JavaScript okuyamaz (HttpOnly), başka sitelerden gelen POST'ta
    gönderilmez (SameSite=Lax). Süre verilmez; tarayıcı oturumu boyunca geçerlidir.
    ``secure`` açıkken çerez yalnızca HTTPS üzerinden gönderilir (V-21, SRS 2.1)."""
    response.set_cookie(
        SESSION_COOKIE, token, httponly=True, samesite="lax", path="/", secure=secure
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    request: Request,
    response: Response,
    payload: Any = Body(...),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> MeResponse:
    """FR-01 kaydı. Geçersiz alan 400 (NFR-06), kayıtlı e-posta 409 (AC-01.2, V-11)."""
    data = validate_registration(payload, today=today(clock))
    if data.role in EXPERT_ROLES:
        raise ValidationAppError(
            EXPERT_REGISTRATION_CLOSED,
            code="EXPERT_REGISTRATION_CLOSED",
            field_errors={"role": EXPERT_REGISTRATION_CLOSED},
        )
    ensure_email_available(db, data.email)
    now = clock.now()
    try:
        user = create_user(db, data, now=now)
        token = open_session(db, user, now=now)
        db.commit()
    except IntegrityError:
        # Aynı e-postayla eşzamanlı iki kayıt: benzersizlik veritabanında korunur (V-16).
        db.rollback()
        raise email_taken_error() from None
    set_session_cookie(response, token, secure=cookie_secure(request))
    return me_response(db, user)


@router.post("/login")
def login(
    request: Request,
    response: Response,
    data: LoginData,
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> MeResponse:
    """FR-02 girişi; başarıda oturum açılır ve UI-02 hedef sayfası döner."""
    user = authenticate(db, data.email, data.password)
    token = open_session(db, user, now=clock.now())
    db.commit()
    set_session_cookie(response, token, secure=cookie_secure(request))
    return me_response(db, user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    user_session: UserSession = Depends(current_session),
    db: Session = Depends(get_db),
) -> None:
    """FR-02: oturum sunucuda silinir; çerez tarayıcıdan kaldırılır."""
    close_session(db, user_session)
    db.commit()
    response.delete_cookie(
        SESSION_COOKIE,
        path="/",
        httponly=True,
        samesite="lax",
        secure=cookie_secure(request),
    )
