"""M5 Abonelik – FR-11, FR-12, BR-03, BR-04, BR-05, BR-06, V-01, V-02."""

import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column

from fitdenge.core.datetime_type import UTCDateTime
from fitdenge.core.decimal_type import DecimalText
from fitdenge.models.account import UserRole
from fitdenge.models.base import Base, enum_column


class SubscriptionStatus(enum.StrEnum):
    """SRS 6.3 abonelik durumları."""

    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"


class Subscription(Base):
    """Danışan-uzman aboneliği (FR-12).

    * ``monthly_fee``: başlangıçtaki aylık ücret; iade bu tutardan hesaplanır (FR-12).
    * ``ends_at``: başlangıç + 30 gün (V-02).
    * ``refund_amount``: iptalde kaydedilen iade (BR-06, AS-04).
    * ``expert_role``: abonelik anındaki uzman türü (V-15: "uzmanlık alanı" = Diyetisyen /
      Spor Koçu).
    * Kısmi tekil indeksler: aynı danışan-uzman için tek ACTIVE abonelik (BR-03) ve
      aynı uzman türünde tek ACTIVE abonelik (BR-03, SRS 6.1 K4: 1 diyetisyen + 1 spor koçu).
    """

    __tablename__ = "subscriptions"
    __table_args__ = (
        CheckConstraint("client_id != expert_id", name="client_not_expert"),
        CheckConstraint("expert_role IN ('DIETITIAN', 'COACH')", name="expert_role_is_expert"),
        CheckConstraint(
            "status != 'CANCELLED' OR (cancelled_at IS NOT NULL AND refund_amount IS NOT NULL)",
            name="cancel_fields_required",
        ),
        Index(
            "uq_subscriptions_active_client_expert",
            "client_id",
            "expert_id",
            unique=True,
            sqlite_where=text("status = 'ACTIVE'"),
        ),
        Index(
            "uq_subscriptions_active_client_role",
            "client_id",
            "expert_role",
            unique=True,
            sqlite_where=text("status = 'ACTIVE'"),
        ),
        Index("ix_subscriptions_expert_status", "expert_id", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    expert_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    expert_role: Mapped[UserRole] = mapped_column(
        enum_column(UserRole, "subscription_expert_role"), nullable=False
    )
    status: Mapped[SubscriptionStatus] = mapped_column(
        enum_column(SubscriptionStatus, "subscription_status"), nullable=False
    )
    monthly_fee: Mapped[Decimal] = mapped_column(DecimalText(2), nullable=False)
    started_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    cancelled_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    refund_amount: Mapped[Decimal | None] = mapped_column(DecimalText(2))
