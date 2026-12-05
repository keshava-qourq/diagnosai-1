"""The clinician_decisions table: every decision a clinician records, never overwritten.

Revision ID: 0015
Revises: 0014
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0015"
down_revision: str | None = "0014"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "clinician_decisions",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("decision", sa.String(20), nullable=False),
        sa.Column("reason", sa.Text, nullable=True),
        sa.Column("author_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("tier_shown", sa.String(50), nullable=False),
        sa.Column("pack_version", sa.String(100), nullable=False),
    )
    op.create_index("ix_clinician_decisions_patient_id", "clinician_decisions", ["patient_id"])


def downgrade() -> None:
    op.drop_index("ix_clinician_decisions_patient_id", table_name="clinician_decisions")
    op.drop_table("clinician_decisions")
