"""Imaging findings extracted from radiology report text.

Revision ID: 0011
Revises: 0010
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "imaging_findings",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("report_id", sa.String(36), sa.ForeignKey("fhir_resources.id"), nullable=False),
        sa.Column("phrase", sa.String(100), nullable=False),
        sa.Column("sentence", sa.Text, nullable=False),
        sa.Column("start_offset", sa.Integer, nullable=False),
        sa.Column("end_offset", sa.Integer, nullable=False),
        sa.Column("report_date", sa.Date, nullable=True),
        sa.Column("modality", sa.String(50), nullable=False),
    )
    op.create_index("ix_imaging_findings_patient_id", "imaging_findings", ["patient_id"])
    op.create_index("ix_imaging_findings_report_id", "imaging_findings", ["report_id"])


def downgrade() -> None:
    op.drop_index("ix_imaging_findings_report_id", table_name="imaging_findings")
    op.drop_index("ix_imaging_findings_patient_id", table_name="imaging_findings")
    op.drop_table("imaging_findings")
