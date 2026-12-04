"""Uzmanlık açıklaması ile uzman türü ayrımı (V-15).

``expert_profiles.specialty`` → ``specialty_description``: FR-09'daki serbest metin
uzmanlık açıklamasıdır. FR-11 filtresi ve BR-03 / SRS 6.1 K4 "aynı uzmanlık alanı"
kuralı uzman türüne (``users.role``: DIETITIAN / COACH; abonelikte ``expert_role``)
göre çalışır. Veri korunur; yalnızca sütun adı değişir.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-03 22:30:00
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("expert_profiles", schema=None) as batch_op:
        batch_op.alter_column("specialty", new_column_name="specialty_description")


def downgrade() -> None:
    with op.batch_alter_table("expert_profiles", schema=None) as batch_op:
        batch_op.alter_column("specialty_description", new_column_name="specialty")
