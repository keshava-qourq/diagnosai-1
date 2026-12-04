"""Imported pre-computed model scores, one row per patient and import.

Revision ID: 0010
Revises: 0009
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "model_scores",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("model_name", sa.String(100), nullable=False),
        sa.Column("model_version", sa.String(50), nullable=False),
        sa.Column("score", sa.Float, nullable=False),
        sa.Column("source_file", sa.Text, nullable=False),
        sa.Column("loaded_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_model_scores_patient_id", "model_scores", ["patient_id"])


def downgrade() -> None:
    op.drop_index("ix_model_scores_patient_id", table_name="model_scores")
    op.drop_table("model_scores")
