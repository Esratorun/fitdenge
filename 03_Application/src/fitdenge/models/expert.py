"""M4 Uzman doğrulama – FR-09, FR-10, BR-02, BR-07, BR-09, SRS 6.3."""

import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from fitdenge.core.datetime_type import UTCDateTime
from fitdenge.core.decimal_type import DecimalText
from fitdenge.models.base import Base, created_at_column, enum_column


class ExpertProfile(Base):
    """Uzman profili (FR-09). Ücret değişikliği yalnızca yeni abonelikleri etkiler (FR-12).

    V-15: Uzman TÜRÜ (Diyetisyen / Spor Koçu) ``users.role`` alanıdır; FR-11 filtresi
    ve BR-03 / SRS 6.1 "aynı uzmanlık alanı" kuralı yalnızca buna göre çalışır.
    ``specialty_description`` FR-09'daki serbest metin uzmanlık açıklamasıdır; profilde
    ve listede açıklama olarak gösterilir, filtrede kullanılmaz.
    """

    __tablename__ = "expert_profiles"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    specialty_description: Mapped[str] = mapped_column(String(100), nullable=False)
    # FR-09: özgeçmiş 50-1000 karakter.
    bio: Mapped[str] = mapped_column(Text, nullable=False)
    # FR-09: aylık ücret 100-10000 TL (simüle), kuruş hassasiyetinde Decimal.
    monthly_fee: Mapped[Decimal] = mapped_column(DecimalText(2), nullable=False)


class ApplicationStatus(enum.StrEnum):
    """SRS 6.3 uzman başvurusu durumları."""

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ExpertApplication(Base):
    """Uzman başvurusu (FR-09, FR-10). BR-07: aynı anda tek PENDING başvuru (kısmi tekil indeks)."""

    __tablename__ = "expert_applications"
    __table_args__ = (
        CheckConstraint(
            "status != 'REJECTED' OR rejection_reason IS NOT NULL",
            name="rejection_reason_required",
        ),
        Index(
            "uq_expert_applications_one_pending",
            "user_id",
            unique=True,
            sqlite_where=text("status = 'PENDING'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[ApplicationStatus] = mapped_column(
        enum_column(ApplicationStatus, "application_status"), nullable=False
    )
    submitted_at: Mapped[datetime] = created_at_column()
    decided_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    decided_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    # FR-10: ret gerekçesi en az 10 karakter.
    rejection_reason: Mapped[str | None] = mapped_column(Text)


class ApplicationDocument(Base):
    """Başvuru belgesi (FR-09, BR-09: PDF/JPG/PNG, en fazla 5 MB, başvuruda 1-3 belge)."""

    __tablename__ = "application_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(
        ForeignKey("expert_applications.id", ondelete="CASCADE"), nullable=False, index=True
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    content_type: Mapped[str] = mapped_column(String(50), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    uploaded_at: Mapped[datetime] = created_at_column()
