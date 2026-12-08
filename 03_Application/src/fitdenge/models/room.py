"""M6 Özel oda – FR-13, FR-14, FR-15, FR-16, BR-05, BR-08, BR-13, SRS 6.3."""

import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from fitdenge.core.datetime_type import UTCDateTime
from fitdenge.core.decimal_type import DecimalText
from fitdenge.models.base import Base, created_at_column, enum_column


class Room(Base):
    """Aboneliğe bağlı özel oda (FR-13). Abonelikle aynı transaction'da oluşur (NFR-08)."""

    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    subscription_id: Mapped[int] = mapped_column(
        ForeignKey("subscriptions.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    created_at: Mapped[datetime] = created_at_column()


class DailySummaryCard(Base):
    """Danışanın odaya gönderdiği "Günlük özet" kartı (FR-15, AC-09.3). Oda ve gün başına tek kart
    (V-40, migration 0004); değerler gönderim anındakilerdir, sonradan değişmez."""

    __tablename__ = "daily_summary_cards"
    __table_args__ = (
        Index("uq_daily_summary_cards_room_date", "room_id", "summary_date", unique=True),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    summary_date: Mapped[date] = mapped_column(Date, nullable=False)
    kcal_in: Mapped[Decimal] = mapped_column(DecimalText(1), nullable=False)
    kcal_burned: Mapped[int] = mapped_column(Integer, nullable=False)
    water_ml: Mapped[int] = mapped_column(Integer, nullable=False)
    note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()


class Message(Base):
    """Odadaki mesaj (FR-13: 1-1000 karakter). Uzmanın günlük özet kartına yanıtı
    ``reply_to_card_id`` ile karta bağlanır (FR-15)."""

    __tablename__ = "messages"
    __table_args__ = (Index("ix_messages_room_created", "room_id", "created_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    reply_to_card_id: Mapped[int | None] = mapped_column(
        ForeignKey("daily_summary_cards.id", ondelete="CASCADE")
    )
    created_at: Mapped[datetime] = created_at_column()


class ProgramType(enum.StrEnum):
    """FR-14: diyet veya spor programı."""

    DIET = "DIET"
    EXERCISE = "EXERCISE"


class Program(Base):
    """Uzmanın odada atadığı program (FR-14): tarih aralığı ve günlük maddeler."""

    __tablename__ = "programs"
    __table_args__ = (CheckConstraint("start_date <= end_date", name="date_range"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    program_type: Mapped[ProgramType] = mapped_column(
        enum_column(ProgramType, "program_type"), nullable=False
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime | None] = mapped_column(UTCDateTime())


class ProgramItemStatus(enum.StrEnum):
    """SRS 6.3 program maddesi durumları: BEKLİYOR, TAMAMLANDI, ATLANDI."""

    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    SKIPPED = "SKIPPED"


class ProgramItem(Base):
    """Programın günlük maddesi ve durumu (FR-14, FR-16, BR-08).

    BUG-005, V-38 (migration 0005): güncellemede eşleşen madde yerinde kalır (kimlik değişmez);
    AUTOINCREMENT sayesinde silinen maddenin kimliği başka bir maddeye verilmez. ``position`` gün
    içindeki sıradır (istekteki sıra)."""

    __tablename__ = "program_items"
    __table_args__ = (
        Index("ix_program_items_program_date", "program_id", "item_date"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    program_id: Mapped[int] = mapped_column(
        ForeignKey("programs.id", ondelete="CASCADE"), nullable=False
    )
    item_date: Mapped[date] = mapped_column(Date, nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[ProgramItemStatus] = mapped_column(
        enum_column(ProgramItemStatus, "program_item_status"),
        nullable=False,
        default=ProgramItemStatus.PENDING,
    )
    status_updated_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
