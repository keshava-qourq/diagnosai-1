"""Claim lines loaded from the synthetic claims file, linked to a patient.

Revision ID: 0008
Revises: 0007
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "claim_lines",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("claim_id", sa.String(255), nullable=True),
        sa.Column("service_date", sa.Date, nullable=True),
        sa.Column("diagnosis_codes", sa.JSON, nullable=False),
        sa.Column("procedure_codes", sa.JSON, nullable=False),
        sa.Column("place_of_service", sa.String(100), nullable=True),
        sa.Column("provider", sa.String(255), nullable=True),
        sa.Column("source_file", sa.Text, nullable=False),
        sa.Column("loaded_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_claim_lines_patient_id", "claim_lines", ["patient_id"])


def downgrade() -> None:
    op.drop_index("ix_claim_lines_patient_id", table_name="claim_lines")
    op.drop_table("claim_lines")
