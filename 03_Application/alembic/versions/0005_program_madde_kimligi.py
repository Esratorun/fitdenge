"""Program maddesi kimliği ve sırası: AUTOINCREMENT + ``position`` (BUG-005, V-38, FR-16).

Program güncellemesinde eşleşen maddeler (aynı gün + aynı metin) yerinde kalır; silinen maddenin
kimliği SQLite'ın varsayılan rowid davranışıyla (en büyük kimlik silinince yeniden verilir) başka
bir maddeye geçmesin diye tablo ``AUTOINCREMENT`` ile yeniden oluşturulur. ``position`` gün içi
sırayı saklar; mevcut satırlarda gün içi kimlik sırasından doldurulur (eski davranışla aynı sıra).

``program_items`` tablosuna başka tablo bağlı değildir; yeniden oluşturma veri kaybetmez.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-07 23:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str | Sequence[str] | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

FILL_POSITION = """
UPDATE program_items SET position = (
    SELECT COUNT(*) FROM program_items AS p
    WHERE p.program_id = program_items.program_id
      AND p.item_date = program_items.item_date
      AND p.id < program_items.id
)
"""


def upgrade() -> None:
    with op.batch_alter_table(
        "program_items", recreate="always", table_kwargs={"sqlite_autoincrement": True}
    ) as batch:
        batch.add_column(sa.Column("position", sa.Integer(), server_default="0", nullable=False))
    op.execute(FILL_POSITION)


def downgrade() -> None:
    with op.batch_alter_table("program_items", recreate="always") as batch:
        batch.drop_column("position")
