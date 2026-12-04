"""M7 Topluluk – FR-17, FR-18, FR-19, BR-10."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Integer,
    PrimaryKeyConstraint,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from fitdenge.core.decimal_type import DecimalText
from fitdenge.models.base import Base, created_at_column


class Post(Base):
    """Topluluk gönderisi (FR-17): metin (1-500), isteğe bağlı tek görsel ve isteğe
    bağlı günlük ilerleme kartı (o günün kalori, su, egzersiz özeti; paylaşım anındaki
    değerler saklanır). Kart alanları ya hepsi dolu ya hepsi boştur."""

    __tablename__ = "posts"
    __table_args__ = (
        CheckConstraint(
            "(progress_date IS NULL AND progress_kcal_in IS NULL "
            "AND progress_kcal_burned IS NULL AND progress_water_ml IS NULL) OR "
            "(progress_date IS NOT NULL AND progress_kcal_in IS NOT NULL "
            "AND progress_kcal_burned IS NOT NULL AND progress_water_ml IS NOT NULL)",
            name="progress_card_complete",
        ),
        Index("ix_posts_created", "created_at"),
        Index("ix_posts_author_created", "author_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    body: Mapped[str] = mapped_column(Text, nullable=False)
    image_path: Mapped[str | None] = mapped_column(String(500))
    progress_date: Mapped[date | None] = mapped_column(Date)
    progress_kcal_in: Mapped[Decimal | None] = mapped_column(DecimalText(1))
    progress_kcal_burned: Mapped[int | None] = mapped_column(Integer)
    progress_water_ml: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = created_at_column()


class Like(Base):
    """Beğeni (FR-19): kullanıcı başına gönderi başına en fazla 1 (birleşik birincil anahtar)."""

    __tablename__ = "likes"
    __table_args__ = (PrimaryKeyConstraint("user_id", "post_id", name="pk_likes"),)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = created_at_column()


class Comment(Base):
    """Yorum (FR-19, BR-10: 1-300 karakter)."""

    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(
        ForeignKey("posts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = created_at_column()


class Follow(Base):
    """Takip (FR-18): (takip eden, takip edilen) tekil; kendini takip yasak."""

    __tablename__ = "follows"
    __table_args__ = (
        PrimaryKeyConstraint("follower_id", "followee_id", name="pk_follows"),
        CheckConstraint("follower_id != followee_id", name="no_self_follow"),
    )

    follower_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    followee_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = created_at_column()
