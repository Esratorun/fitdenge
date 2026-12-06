"""Admin uç noktaları – FR-10, BR-02, NFR-05, SRS 6.3, UC-03, AC-07.1, AC-07.2, AC-07.3, V-11.

* ``GET /admin/applications``: bekleyen başvurular, başvuranın uzman alanları ve belgeleri.
* ``GET /admin/applications/{id}/documents/{doc}``: belgeyi tarayıcıda görüntüleme (inline).
* ``POST /admin/applications/{id}/approve`` ve ``/reject``: karar; gerekçe en az 10 karakter
  (AC-07.2), son durumdaki başvuruya işlem 409 (V-11).

Tüm uç noktalar yalnızca admin rolüne açıktır; diğer roller 403 alır ve başvuru değişmez
(AC-07.3, TC-N-10, TC-N-11).
"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from fitdenge.api.deps import require_role
from fitdenge.api.expert_schemas import (
    ApplicantOut,
    DecisionOut,
    DocumentOut,
    PendingApplicationOut,
    PendingListOut,
    RejectData,
)
from fitdenge.api.experts import profile_out
from fitdenge.core.clock import Clock, get_clock
from fitdenge.core.errors import NotFoundError
from fitdenge.db import get_db
from fitdenge.models import (
    ApplicationDocument,
    ExpertApplication,
    ExpertProfile,
    User,
    UserRole,
)
from fitdenge.services.experts import (
    DOCUMENT_NOT_FOUND,
    DocumentStore,
    approve,
    documents_of,
    get_application,
    pending_applications,
    reapply_date,
    reject,
)

router = APIRouter(prefix="/admin/applications", tags=["admin"])

require_admin = require_role(UserRole.ADMIN)


def document_out(document: ApplicationDocument) -> DocumentOut:
    return DocumentOut(
        id=document.id,
        filename=document.original_filename,
        content_type=document.content_type,
        size_bytes=document.size_bytes,
        url=f"/admin/applications/{document.application_id}/documents/{document.id}",
    )


def pending_out(db: Session, application: ExpertApplication) -> PendingApplicationOut:
    applicant = db.get_one(User, application.user_id)
    return PendingApplicationOut(
        id=application.id,
        submitted_at=application.submitted_at,
        applicant=ApplicantOut(
            id=applicant.id,
            full_name=applicant.full_name,
            email=applicant.email,
            role=applicant.role,
        ),
        profile=profile_out(db.get(ExpertProfile, applicant.id)),
        documents=[document_out(d) for d in documents_of(db, application)],
    )


def decision_out(application: ExpertApplication) -> DecisionOut:
    return DecisionOut(
        id=application.id,
        status=application.status,
        rejection_reason=application.rejection_reason,
        reapply_date=reapply_date(application),
    )


@router.get("")
def list_pending(
    _admin: User = Depends(require_admin), db: Session = Depends(get_db)
) -> PendingListOut:
    """FR-10: Bekleyen Başvurular (UI-02)."""
    return PendingListOut(applications=[pending_out(db, a) for a in pending_applications(db)])


@router.get("/{application_id}/documents/{document_id}")
def view_document(
    application_id: int,
    document_id: int,
    request: Request,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> FileResponse:
    """FR-10: belge tarayıcıda açılır (PDF/JPG/PNG, BR-09)."""
    application = get_application(db, application_id)
    document = db.get(ApplicationDocument, document_id)
    if document is None or document.application_id != application.id:
        raise NotFoundError(DOCUMENT_NOT_FOUND)
    path = DocumentStore(request.app.state.settings.upload_dir).resolve(document.stored_path)
    return FileResponse(
        path,
        media_type=document.content_type,
        filename=document.original_filename,
        content_disposition_type="inline",
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.post("/{application_id}/approve")
def approve_application(
    application_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> DecisionOut:
    """FR-10, AC-07.1: APPROVED; "Onaylı Uzman" rozeti ve listelenme (BR-02)."""
    return decision_out(approve(db, application_id, admin, now=clock.now()))


@router.post("/{application_id}/reject")
def reject_application(
    application_id: int,
    data: RejectData,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> DecisionOut:
    """FR-10, AC-07.2, UC-03 4a: gerekçe ≥ 10 karakter; REJECTED, ret + 7 gün (V-04)."""
    return decision_out(reject(db, application_id, admin, data.reason, now=clock.now()))
