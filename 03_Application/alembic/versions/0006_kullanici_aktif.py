"""Kullanıcı durumu: aktif / pasif (FR-20, V-50).

Admin'in "Sil" işlemi hesabı kalıcı silmez, pasife alır: geçmiş abonelik, oda, mesaj, program,
topluluk kayıtları kullanıcıya yabancı anahtarla bağlıdır ve korunur. Pasif hesap giriş yapamaz
(AC-01.4 ile aynı 401), oturumları silinir, uzman listesinde görünmez. Mevcut tüm hesaplar aktif
başlar (server_default 1).

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-12 10:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: str | Sequence[str] | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
    )


def downgrade() -> None:
    with op.batch_alter_table("users") as batch:
        batch.drop_column("is_active")
