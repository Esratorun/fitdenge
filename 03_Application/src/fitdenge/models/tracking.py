"""M3 Su ve egzersiz günlüğü – FR-06, FR-07, FR-08, BR-08, BR-12, SRS Ek A."""

import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Index, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column

from fitdenge.core.decimal_type import DecimalText
from fitdenge.models.base import Base, created_at_column, enum_column

DEFAULT_GLASS_SIZE_ML = 250  # FR-06: bardak boyutu varsayılan 250 ml


class WaterSetting(Base):
    """Kullanıcının su hedefi ve bardak boyutu (FR-06)."""

    __tablename__ = "water_settings"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    # FR-06: 500-5000 ml; hedef henüz belirlenmemişse boş.
    daily_goal_ml: Mapped[int | None] = mapped_column(Integer)
    # FR-06: 100-1000 ml, varsayılan 250 ml.
    glass_size_ml: Mapped[int] = mapped_column(
        Integer, nullable=False, default=DEFAULT_GLASS_SIZE_ML, server_default=text("250")
    )


class WaterLog(Base):
    """Bir bardak su kaydı (FR-06). "Son kayıt" sırası created_at ve id ile belirlenir."""

    __tablename__ = "water_logs"
    __table_args__ = (Index("ix_water_logs_user_date", "user_id", "entry_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount_ml: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = created_at_column()


class WorkoutType(enum.StrEnum):
    """FR-07 egzersiz türleri (SRS Ek A)."""

    WALKING = "WALKING"
    RUNNING = "RUNNING"
    CYCLING = "CYCLING"
    FITNESS = "FITNESS"
    SWIMMING = "SWIMMING"
    OTHER = "OTHER"


class MetValue(Base):
    """SRS Ek A MET tablosu (BR-12); seed ile doldurulur."""

    __tablename__ = "met_values"

    workout_type: Mapped[WorkoutType] = mapped_column(
        enum_column(WorkoutType, "workout_type"), primary_key=True
    )
    label: Mapped[str] = mapped_column(String(50), nullable=False)
    met: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)


class Workout(Base):
    """Egzersiz kaydı (FR-07). Kayıt anındaki kilo ve MET saklanır; profil kilosu
    sonradan değişse de geçmiş kayıt yeniden hesaplanmaz."""

    __tablename__ = "workouts"
    __table_args__ = (Index("ix_workouts_user_date", "user_id", "entry_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    workout_type: Mapped[WorkoutType] = mapped_column(
        enum_column(WorkoutType, "workout_type"),
        ForeignKey("met_values.workout_type"),
        nullable=False,
    )
    # FR-07: 1-600 dakika.
    duration_min: Mapped[int] = mapped_column(Integer, nullable=False)
    weight_kg_at_entry: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    met_at_entry: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    # BR-12: tahmin tam sayıya half-up; kullanıcı 0-3000 kcal arasında değiştirebilir.
    estimated_kcal: Mapped[int] = mapped_column(Integer, nullable=False)
    burned_kcal: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = created_at_column()
