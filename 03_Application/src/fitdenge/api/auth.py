"""Kimlik uç noktaları – FR-01, FR-02, BR-01, NFR-04, NFR-05, NFR-06, UI-02, V-06, V-16, V-19.

* ``POST /auth/register``: FR-01 kaydı (ortak kurallar ``services.registration``);
  başarılı kayıtta oturum otomatik açılır ve rolün ana sayfası döner (V-19; AC-01.1, UI-02).
* ``POST /auth/login``: FR-02 girişi; hatada alan belirtmeyen genel mesaj (AC-01.4).
* ``POST /auth/logout``: FR-02 çıkışı; sunucu oturumu silinir, çerez temizlenir.

Uzman kaydı (M4, FR-09, BR-09, V-06): Diyetisyen / Spor Koçu rolüyle gövde
``multipart/form-data`` olarak gönderilir; FR-01 alanlarına ek olarak ``specialtyDescription``,
``bio``, ``monthlyFee`` ve 1-3 ``documents`` dosyası. Kullanıcı rolü JSON (veya form) gönderir.
Ortak kurallar ``services.registration``, uzman kuralları ``services.experts``. Hesap, uzman
profili, PENDING başvuru ve belgeler tek transaction'da oluşur; hata olursa hiçbiri kalmaz.
"""

import json
from datetime import date, datetime
from typing import Any

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.datastructures import UploadFile

from fitdenge.api.deps import current_session
from fitdenge.api.schemas import LoginData, MeResponse, me_response
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.core.errors import ValidationAppError
from fitdenge.db import get_db
from fitdenge.models import EXPERT_ROLES, User, UserSession
from fitdenge.services.auth import (
    SESSION_COOKIE,
    authenticate,
    close_session,
    open_session,
)
from fitdenge.services.experts import (
    DocumentStore,
    DocumentUpload,
    ExpertRegistrationData,
    UploadLike,
    commit_or_discard,
    create_application,
    save_profile,
    validate_application,
)
from fitdenge.services.registration import (
    RegistrationData,
    create_user,
    email_taken_error,
    ensure_email_available,
    validate_registration,
)

router = APIRouter(prefix="/auth", tags=["kimlik"])

INVALID_JSON_MESSAGE = "Geçersiz JSON gövdesi."
DOCUMENTS_FIELD = "documents"
FORM_CONTENT_TYPES = ("multipart/form-data", "application/x-www-form-urlencoded")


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


async def read_body(request: Request) -> tuple[Any, list[UploadLike]]:
    """Kayıt gövdesi: form (``multipart/form-data``: alanlar + ``documents`` dosyaları) veya JSON.

    Bozuk JSON, FastAPI'nin gövde hatasıyla aynı biçimde ``body`` alanına bağlanır (NFR-06).
    """
    if request.headers.get("content-type", "").startswith(FORM_CONTENT_TYPES):
        form = await request.form()
        fields = {k: v for k, v in form.multi_items() if not isinstance(v, UploadFile)}
        files: list[UploadLike] = [
            v for k, v in form.multi_items() if isinstance(v, UploadFile) and k == DOCUMENTS_FIELD
        ]
        return fields, files
    try:
        return await request.json(), []
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValidationAppError(field_errors={"body": INVALID_JSON_MESSAGE}) from None


def is_expert_payload(payload: Any) -> bool:
    """FR-09: Diyetisyen / Spor Koçu rolü uzman alanlarıyla doğrulanır."""
    return isinstance(payload, dict) and payload.get("role") in {r.value for r in EXPERT_ROLES}


def validate_register_body(
    payload: Any, files: list[UploadLike], *, on: date
) -> tuple[RegistrationData, list[DocumentUpload]]:
    """FR-01 / FR-09 doğrulaması; uzman olmayan kayıtta belge kabul edilmez (NFR-06)."""
    if is_expert_payload(payload):
        return validate_application(payload, files, today=on, model=ExpertRegistrationData)
    data = validate_registration(payload, today=on)
    if files:
        raise ValidationAppError(field_errors={DOCUMENTS_FIELD: "Bu alan kabul edilmiyor."})
    return data, []


def create_account(
    db: Session,
    data: RegistrationData,
    documents: list[DocumentUpload],
    store: DocumentStore,
    *,
    now: datetime,
) -> User:
    """Hesap; uzmansa profil, PENDING başvuru ve belgeler (tek transaction, FR-09)."""
    user = create_user(db, data, now=now)
    if isinstance(data, ExpertRegistrationData):
        save_profile(db, user, data)
        create_application(db, user, documents, store, now=now)
    return user


def register_sync(
    request: Request,
    response: Response,
    payload: Any,
    files: list[UploadLike],
    db: Session,
    clock: Clock,
) -> MeResponse:
    data, documents = validate_register_body(payload, files, on=today(clock))
    ensure_email_available(db, data.email)
    now = clock.now()
    store = DocumentStore(request.app.state.settings.upload_dir)
    try:
        user = create_account(db, data, documents, store, now=now)
        token = open_session(db, user, now=now)
        commit_or_discard(db, store)
    except IntegrityError:
        # Aynı e-postayla eşzamanlı iki kayıt: benzersizlik veritabanında korunur (V-16).
        db.rollback()
        store.discard()
        raise email_taken_error() from None
    set_session_cookie(response, token, secure=cookie_secure(request))
    return me_response(db, user)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> MeResponse:
    """FR-01 / FR-09 kaydı. Geçersiz alan 400 (NFR-06), belge boyutu 413 (AC-06.2, V-10),
    kayıtlı e-posta 409 (AC-01.2, V-11). Uzman kaydında yanıt ``homePath`` Başvuru durumu
    (V-04) olur ve orada "Başvurunuz incelemede" gösterilir (AC-06.1)."""
    payload, files = await read_body(request)
    # Parola özeti (bcrypt) ve veritabanı işi olay döngüsünü bloklamasın.
    return await run_in_threadpool(register_sync, request, response, payload, files, db, clock)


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
