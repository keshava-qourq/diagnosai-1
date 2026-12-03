"""The ingest tables: patients, fhir_resources and ingest_runs.

Revision ID: 0002
Revises: 0001
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "patients",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("dataset_patient_id", sa.String(255), nullable=False),
        sa.Column("display_name", sa.String(255), nullable=True),
        sa.Column("birth_date", sa.Date(), nullable=True),
        sa.Column("dataset_version", sa.String(100), nullable=True),
        sa.Column("is_synthetic", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.create_unique_constraint(
        "uq_patients_dataset_patient_id", "patients", ["dataset_patient_id"]
    )

    op.create_table(
        "fhir_resources",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("resource_type", sa.String(50), nullable=False),
        sa.Column("resource_fhir_id", sa.String(255), nullable=False),
        sa.Column("effective_date", sa.Date(), nullable=True),
        sa.Column("resource", sa.JSON(), nullable=False),
        sa.Column("source_file", sa.Text(), nullable=False),
        sa.Column("loaded_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_unique_constraint(
        "uq_fhir_resources_patient_type_id",
        "fhir_resources",
        ["patient_id", "resource_type", "resource_fhir_id"],
    )

    op.create_table(
        "ingest_runs",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("kind", sa.String(50), nullable=False),
        sa.Column("source_file", sa.Text(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("counts_by_type", sa.JSON(), nullable=False),
        sa.Column("failures", sa.JSON(), nullable=False),
        sa.Column("elapsed_ms", sa.Integer(), nullable=False),
        sa.Column("ingest_to_summary_ms", sa.Integer(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("ingest_runs")
    op.drop_constraint("uq_fhir_resources_patient_type_id", "fhir_resources", type_="unique")
    op.drop_table("fhir_resources")
    op.drop_constraint("uq_patients_dataset_patient_id", "patients", type_="unique")
    op.drop_table("patients")
