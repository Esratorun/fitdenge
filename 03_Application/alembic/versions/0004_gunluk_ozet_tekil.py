"""Günlük özet kartı: oda ve gün başına tek kart (V-40, FR-15, AC-09.3).

Danışan aynı Europe/Istanbul takvim günü için odaya tek "Günlük özet" kartı gönderebilir; ikinci
gönderim uygulamada 409 ile reddedilir. Tekil indeks, kilit dışı bir yoldan (ör. ileride eklenecek
bir betik) ikinci kart yazılmasını da engeller. Mevcut veride aynı oda ve gün için iki kart varsa
yükseltme başarısız olur (M6 öncesinde kart oluşturan bir yol yoktu).

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-07 10:00:00
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004"
down_revision: str | Sequence[str] | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index(
        "uq_daily_summary_cards_room_date",
        "daily_summary_cards",
        ["room_id", "summary_date"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("uq_daily_summary_cards_room_date", table_name="daily_summary_cards")
