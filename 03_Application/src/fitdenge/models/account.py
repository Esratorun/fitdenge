"""M1 Hesap ve kimlik – FR-01, FR-02, FR-20, BR-01, NFR-04, V-13, V-16, V-50."""

import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, Date, ForeignKey, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column

from fitdenge.core.datetime_type import UTCDateTime
from fitdenge.core.decimal_type import DecimalText
from fitdenge.models.base import Base, created_at_column, enum_column


class UserRole(enum.StrEnum):
    """FR-01 rolleri ve AS-05 admin.

    DIETITIAN ve COACH uzman türüdür (V-15): FR-11 filtresi ve BR-03 bu değere göre çalışır.
    """

    USER = "USER"
    DIETITIAN = "DIETITIAN"
    COACH = "COACH"
    ADMIN = "ADMIN"


EXPERT_ROLES = (UserRole.DIETITIAN, UserRole.COACH)


class User(Base):
    """Kullanıcı (FR-01). Admin seed ile oluşur (AS-05); profil alanları yalnızca
    admin için boş olabilir."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "role = 'ADMIN' OR (birth_date IS NOT NULL AND height_cm IS NOT NULL "
            "AND weight_kg IS NOT NULL AND kvkk_consent_at IS NOT NULL)",
            name="profile_required",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    # V-16 (FR-01, AC-01.2): e-posta büyük/küçük harfe duyarsız benzersizdir
    # ("Ali@ornek.com" = "ali@ornek.com"). SQLite NOCASE ASCII harfleri eşler.
    email: Mapped[str] = mapped_column(String(254, collation="NOCASE"), nullable=False, unique=True)
    # NFR-04: yalnızca bcrypt özeti saklanır.
    password_hash: Mapped[str] = mapped_column(String(60), nullable=False)
    role: Mapped[UserRole] = mapped_column(enum_column(UserRole, "user_role"), nullable=False)
    birth_date: Mapped[date | None] = mapped_column(Date)
    # V-13: boy tam sayı (cm), kilo en fazla bir ondalık (kg).
    height_cm: Mapped[int | None] = mapped_column(Integer)
    weight_kg: Mapped[Decimal | None] = mapped_column(DecimalText(1))
    # FR-01: KVKK aydınlatma ve açık rıza onayının anı (UTC).
    kvkk_consent_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    created_at: Mapped[datetime] = created_at_column()
    # FR-20, V-50: admin'in "Sil" işlemi hesabı pasife alır (migration 0006); kayıtlar korunur.
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("1")
    )


class UserSession(Base):
    """Sunucu taraflı oturum (FR-02). Çıkışta kayıt silinir; token yalnızca özetiyle saklanır."""

    __tablename__ = "user_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    created_at: Mapped[datetime] = created_at_column()
