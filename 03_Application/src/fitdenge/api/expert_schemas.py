"""M4 istek ve yanıt gövdeleri – FR-09, FR-10, BR-07, UC-03, V-04, V-25, V-26, V-28.

Alan adları camelCase'dir (``fieldErrors`` anahtarlarıyla aynı, UI-04); fazladan alan 400 ile
reddedilir (NFR-06). Aylık ücret JSON'da metin olarak döner ("750.00"); Decimal kayan noktaya
çevrilmez (V-28). Zamanlar Europe/Istanbul ofsetiyle döner (ör. "2026-12-08T10:00:00+03:00");
ekranda gösterilen gün Istanbul takvim günüdür (V-08).
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator

from fitdenge.api.nutrition_schemas import Out
from fitdenge.core.clock import to_istanbul
from fitdenge.models import ApplicationStatus, UserRole
from fitdenge.services.registration import ApiModel

# Veritabanından UTC okunan an, yanıtta Europe/Istanbul'a çevrilir (V-08).
IstanbulDateTime = Annotated[datetime, AfterValidator(to_istanbul)]


class RejectData(ApiModel):
    """FR-10: ret gerekçesi; eksik, null, boş veya kısa gerekçe AC-07.2 mesajıyla reddedilir
    (servis, V-29)."""

    reason: str | None = None


class ExpertProfileOut(Out):
    """FR-09 uzman alanları (V-25: profilde tutulur)."""

    specialty_description: str
    bio: str
    monthly_fee: Decimal


class FeeOut(Out):
    """V-26: güncel aylık ücret."""

    monthly_fee: Decimal


class ApplicationStatusOut(Out):
    """Başvuru durumu ekranı (V-04, UC-03 4a, BR-07, V-25).

    * ``message``: PENDING'de "Başvurunuz incelemede" (AC-06.1).
    * ``reapplyDate``: REJECTED'de ret günü + 7 (V-08).
    * ``reapplyBlock``: şu an yeniden başvurulamıyorsa nedeni (AC-06.3, BR-07); yoksa boş.
    """

    status: ApplicationStatus | None
    message: str | None
    submitted_at: IstanbulDateTime | None
    decided_at: IstanbulDateTime | None
    rejection_reason: str | None
    reapply_date: date | None
    application_count: int
    max_applications: int
    reapply_block: str | None
    approved_expert: bool
    profile: ExpertProfileOut | None


class DocumentOut(Out):
    """Başvuru belgesi; ``url`` admin görüntüleme adresi (FR-10)."""

    id: int
    filename: str
    content_type: str
    size_bytes: int
    url: str


class ApplicantOut(Out):
    id: int
    full_name: str
    email: str
    role: UserRole


class PendingApplicationOut(Out):
    """FR-10: bekleyen başvuru, başvuran, uzman alanları ve belgeler."""

    id: int
    submitted_at: IstanbulDateTime
    applicant: ApplicantOut
    profile: ExpertProfileOut | None
    documents: list[DocumentOut]


class PendingListOut(Out):
    applications: list[PendingApplicationOut]


class DecisionOut(Out):
    """FR-10: karar sonrası başvuru durumu."""

    id: int
    status: ApplicationStatus
    rejection_reason: str | None
    reapply_date: date | None


class ClientOut(Out):
    """Danışanlarım: ACTIVE abonelikteki danışan ve özel oda (M5, V-31)."""

    subscription_id: int
    client_id: int
    full_name: str
    started_at: IstanbulDateTime
    ends_at: IstanbulDateTime
    room_id: int | None


class ClientsOut(Out):
    clients: list[ClientOut]
