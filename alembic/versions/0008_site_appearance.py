"""Add site_appearance: the template and palette the public site uses (Phase 11).

No row is inserted: the API falls back to the original design (console / marigold) until the
admin saves a choice, so deploying this changes nothing visible.

Revision ID: 0008_site_appearance
Revises: 0007_contact_read_at
Create Date: 2026-12-09
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0008_site_appearance"
down_revision: str | Sequence[str] | None = "0007_contact_read_at"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "site_appearance",
        sa.Column("id", sa.Integer(), autoincrement=False, nullable=False),
        sa.Column("template", sa.String(length=30), nullable=False),
        sa.Column("palette", sa.String(length=30), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("id = 1", name=op.f("site_appearance_single_row_check")),
        sa.PrimaryKeyConstraint("id", name=op.f("site_appearance_pkey")),
    )


def downgrade() -> None:
    op.drop_table("site_appearance")
