"""The workup_outcomes table: each recorded outcome with the tier before and after it.

Revision ID: 0016
Revises: 0015
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0016"
down_revision: str | None = "0015"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "workup_outcomes",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("outcome", sa.String(20), nullable=False),
        sa.Column("hla_b27_result", sa.String(20), nullable=False),
        sa.Column("crp_result", sa.String(20), nullable=False),
        sa.Column("crp_value_mg_l", sa.Float, nullable=True),
        sa.Column("si_joint_mri_result", sa.String(20), nullable=False),
        sa.Column("workup_date", sa.String(10), nullable=True),
        sa.Column("previous_tier", sa.String(50), nullable=False),
        sa.Column("tier", sa.String(50), nullable=False),
        sa.Column("reason", sa.String(100), nullable=False),
        sa.Column("applied_rule", sa.String(100), nullable=True),
        sa.Column("patient_update_text", sa.Text, nullable=False),
        sa.Column("recorded_by", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_workup_outcomes_patient_id", "workup_outcomes", ["patient_id"])


def downgrade() -> None:
    op.drop_index("ix_workup_outcomes_patient_id", table_name="workup_outcomes")
    op.drop_table("workup_outcomes")
