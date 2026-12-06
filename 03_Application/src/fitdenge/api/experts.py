"""Uzman uç noktaları – FR-09, BR-02, BR-07, BR-09, NFR-05, UC-03, UI-02, V-04, V-25, V-26.

* ``GET /me/application``: Başvuru durumu ekranı (V-04): durum, "Başvurunuz incelemede"
  (AC-06.1), ret gerekçesi ve yeniden başvuru tarihi (UC-03 4a), BR-07 engeli (AC-06.3).
* ``POST /expert-applications``: yeniden başvuru (V-25), ``multipart/form-data``: uzman alanları
  ve 1-3 ``documents``. BR-07 sağlanmazsa 409, başvuru oluşmaz ve profil değişmez.
* ``PUT /me/monthly-fee``: V-26, başvuru durumundan bağımsız ücret değişikliği (V-28).
* ``GET /experts/me/clients``: Danışanlarım; yalnızca onaylı uzman (``require_approved_expert``,
  BR-02, V-04); PENDING/REJECTED uzman ve diğer roller 403. M5: ACTIVE abonelikler ve oda kimliği.

Uzman olmayan roller ilk üç uç noktada 403 alır (NFR-05).
"""

from datetime import date

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from fitdenge.api.auth import read_body
from fitdenge.api.deps import require_approved_expert, require_role
from fitdenge.api.expert_schemas import (
    ApplicationStatusOut,
    ClientOut,
    ClientsOut,
    ExpertProfileOut,
    FeeOut,
)
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.core.errors import NotFoundError
from fitdenge.db import begin_write, get_db
from fitdenge.models import (
    EXPERT_ROLES,
    ApplicationStatus,
    ExpertApplication,
    ExpertProfile,
    User,
)
from fitdenge.services.auth import is_approved_expert
from fitdenge.services.experts import (
    MAX_APPLICATIONS,
    UNDER_REVIEW_MESSAGE,
    DocumentStore,
    ExpertFields,
    FeeUpdate,
    UploadLike,
    active_clients,
    applications_of,
    commit_or_discard,
    create_application,
    ensure_can_apply,
    reapply_block,
    reapply_date,
    save_profile,
    validate_application,
)
from fitdenge.services.subscriptions import expire_and_commit

router = APIRouter(tags=["uzman"])

require_expert = require_role(*EXPERT_ROLES)
PROFILE_NOT_FOUND = "Uzman profili bulunamadı"


def profile_out(profile: ExpertProfile | None) -> ExpertProfileOut | None:
    if profile is None:
        return None
    return ExpertProfileOut(
        specialty_description=profile.specialty_description,
        bio=profile.bio,
        monthly_fee=profile.monthly_fee,
    )


def latest_fields(latest: ExpertApplication | None) -> dict[str, object]:
    """En son başvurunun ekranda gösterilen alanları (V-04, UC-03 4a)."""
    if latest is None:
        return {
            "status": None,
            "message": None,
            "submitted_at": None,
            "decided_at": None,
            "rejection_reason": None,
            "reapply_date": None,
        }
    pending = latest.status == ApplicationStatus.PENDING
    return {
        "status": latest.status,
        "message": UNDER_REVIEW_MESSAGE if pending else None,  # AC-06.1
        "submitted_at": latest.submitted_at,
        "decided_at": latest.decided_at,
        "rejection_reason": latest.rejection_reason,
        "reapply_date": reapply_date(latest),
    }


def application_status(db: Session, user: User, on: date) -> ApplicationStatusOut:
    """V-04: en son başvurunun durumu ve BR-07'ye göre yeniden başvuru bilgisi."""
    applications = applications_of(db, user)
    block = reapply_block(applications, on)
    return ApplicationStatusOut.model_validate(
        {
            **latest_fields(applications[0] if applications else None),
            "application_count": len(applications),
            "max_applications": MAX_APPLICATIONS,
            "reapply_block": block.message if block else None,
            "approved_expert": is_approved_expert(db, user),
            "profile": profile_out(db.get(ExpertProfile, user.id)),
        }
    )


@router.get("/me/application")
def get_application_status(
    user: User = Depends(require_expert),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ApplicationStatusOut:
    """Başvuru durumu (V-04, UC-03 4a)."""
    return application_status(db, user, today(clock))


def reapply_sync(
    request: Request,
    payload: object,
    files: list[UploadLike],
    user: User,
    db: Session,
    clock: Clock,
) -> ApplicationStatusOut:
    on = today(clock)
    # PR #9 notu 4, BR-07, SRS 6.3: PENDING/APPROVED veya BR-07 engeli alan hatalarından önce
    # 409 ile reddedilir. V-25: ret olursa hiçbir şey yazılmaz (profil değişmez).
    ensure_can_apply(db, user, on)
    fields, documents = validate_application(payload, files, today=on, model=ExpertFields)
    store = DocumentStore(request.app.state.settings.upload_dir)
    # BUG-003: yazma kilidi alınıp BR-07 yeniden denetlenir; eşzamanlı ikinci istek ilkinin
    # PENDING kaydını görür ve 409 alır (V-11), tekil indeks hatasına (500) düşmez.
    db.rollback()
    begin_write(db)
    try:
        ensure_can_apply(db, user, on)
        save_profile(db, user, fields)
        create_application(db, user, documents, store, now=clock.now())
        commit_or_discard(db, store)
    except Exception:
        db.rollback()
        store.discard()
        raise
    return application_status(db, user, on)


@router.post("/expert-applications", status_code=status.HTTP_201_CREATED)
async def reapply(
    request: Request,
    response: Response,
    user: User = Depends(require_expert),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ApplicationStatusOut:
    """V-25: reddedilen uzmanın yeniden başvurusu (BR-07, BR-09; 409, 400, 413)."""
    payload, files = await read_body(request)
    return await run_in_threadpool(reapply_sync, request, payload, files, user, db, clock)


@router.put("/me/monthly-fee")
def update_monthly_fee(
    data: FeeUpdate,
    user: User = Depends(require_expert),
    db: Session = Depends(get_db),
) -> FeeOut:
    """V-26: uzman ücretini her durumda değiştirebilir (100-10000 TL, V-28)."""
    profile = db.get(ExpertProfile, user.id)
    if profile is None:
        raise NotFoundError(PROFILE_NOT_FOUND)
    profile.monthly_fee = data.monthly_fee
    db.commit()
    return FeeOut(monthly_fee=profile.monthly_fee)


@router.get("/experts/me/clients")
def my_clients(
    user: User = Depends(require_approved_expert),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ClientsOut:
    """Danışanlarım (UI-02): yalnızca onaylı uzman (BR-02, V-04); ACTIVE abonelikler (M5, V-30)."""
    expire_and_commit(db, clock.now())
    return ClientsOut(
        clients=[
            ClientOut(
                subscription_id=subscription.id,
                client_id=client.id,
                full_name=client.full_name,
                started_at=subscription.started_at,
                ends_at=subscription.ends_at,
                room_id=room_id,
            )
            for subscription, client, room_id in active_clients(db, user)
        ]
    )
