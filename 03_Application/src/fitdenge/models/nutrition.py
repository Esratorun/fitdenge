"""M2 Kalori hesaplama – FR-03, FR-04, FR-05, BR-08, BR-12, AS-02."""

import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from fitdenge.core.decimal_type import DecimalText
from fitdenge.models.base import Base, created_at_column, enum_column


class Food(Base):
    """Besin veritabanı kaydı; değerler 100 g başınadır (AS-02, SRS 1.3)."""

    __tablename__ = "foods"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    kcal_per_100g: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    protein_per_100g: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    carb_per_100g: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    fat_per_100g: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)


class MealType(enum.StrEnum):
    """FR-05 öğünleri: kahvaltı / öğle / akşam / ara öğün."""

    BREAKFAST = "BREAKFAST"
    LUNCH = "LUNCH"
    DINNER = "DINNER"
    SNACK = "SNACK"


class MealItem(Base):
    """Öğün kalemi (FR-05). Kalori ve makrolar kayıt anında BR-12 ile hesaplanıp saklanır."""

    __tablename__ = "meal_items"
    __table_args__ = (Index("ix_meal_items_user_date", "user_id", "entry_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    food_id: Mapped[int] = mapped_column(ForeignKey("foods.id"), nullable=False)
    meal_type: Mapped[MealType] = mapped_column(enum_column(MealType, "meal_type"), nullable=False)
    # BR-08: Europe/Istanbul takvim günü (V-08).
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    # FR-03: miktar gram (1-2000).
    quantity_g: Mapped[int] = mapped_column(Integer, nullable=False)
    kcal: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    protein_g: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    carb_g: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    fat_g: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    created_at: Mapped[datetime] = created_at_column()
