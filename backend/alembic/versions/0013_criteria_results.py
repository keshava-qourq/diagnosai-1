"""Stored ASAS and SPARTAN criteria results of scored patients.

Revision ID: 0013
Revises: 0012
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "criteria_results",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("as_of", sa.Date, nullable=True),
        sa.Column("results", sa.JSON, nullable=False),
        sa.Column("pack_checksum", sa.String(64), nullable=False),
        sa.Column("scored_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_criteria_results_patient_id", "criteria_results", ["patient_id"])


def downgrade() -> None:
    op.drop_index("ix_criteria_results_patient_id", table_name="criteria_results")
    op.drop_table("criteria_results")
