"""E-posta büyük/küçük harfe duyarsız benzersiz (V-16).

``users.email`` COLLATE NOCASE olur: FR-01 "benzersiz e-posta" ve AC-01.2 "Kayıtlı
e-postayla ikinci kayıt reddedilmelidir" kuralı "Ali@ornek.com" ile "ali@ornek.com"u
aynı e-posta sayar. SQLite'ta sütun harmanlaması ALTER ile değişmediği için tablo
batch kipinde yeniden oluşturulur; yabancı anahtar denetimi migration boyunca
kapalıdır (``fitdenge.db.migration_connection``), bağlı satırlar korunur. Veri
değişmez; yalnızca harf farkıyla çakışan iki e-posta varsa yükseltme başarısız olur.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-04 21:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.alter_column(
            "email",
            existing_type=sa.String(length=254),
            type_=sa.String(length=254, collation="NOCASE"),
            existing_nullable=False,
        )


def downgrade() -> None:
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.alter_column(
            "email",
            existing_type=sa.String(length=254, collation="NOCASE"),
            type_=sa.String(length=254),
            existing_nullable=False,
        )
