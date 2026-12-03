"""The synthetic demonstration patient P-0001 that the clinician views open on.

Revision ID: 0007
Revises: 0006
"""

from datetime import UTC, date, datetime

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | None = None
depends_on: str | None = None

PATIENT_ROW_ID = "00000000-0000-4000-8000-000000000001"
SOURCE = "demo-seed"


def upgrade() -> None:
    patients = sa.table(
        "patients",
        sa.column("id", sa.String),
        sa.column("dataset_patient_id", sa.String),
        sa.column("display_name", sa.String),
        sa.column("birth_date", sa.Date),
        sa.column("dataset_version", sa.String),
        sa.column("is_synthetic", sa.Boolean),
    )
    resources = sa.table(
        "fhir_resources",
        sa.column("id", sa.String),
        sa.column("patient_id", sa.String),
        sa.column("resource_type", sa.String),
        sa.column("resource_fhir_id", sa.String),
        sa.column("effective_date", sa.Date),
        sa.column("resource", sa.JSON),
        sa.column("source_file", sa.Text),
        sa.column("loaded_at", sa.DateTime(timezone=True)),
    )
    subject = {"reference": "Patient/P-0001"}
    rows = [
        ("Patient", "P-0001", date(1985, 4, 12), {"resourceType": "Patient", "id": "P-0001"}),
        (
            "Condition",
            "p0001-cond-1",
            date(2022, 3, 1),
            {
                "resourceType": "Condition",
                "id": "p0001-cond-1",
                "code": {"text": "Chronic low back pain"},
                "subject": subject,
                "onsetDateTime": "2022-03-01",
            },
        ),
        (
            "Observation",
            "p0001-obs-1",
            date(2023, 5, 10),
            {
                "resourceType": "Observation",
                "id": "p0001-obs-1",
                "status": "final",
                "code": {"text": "C-reactive protein"},
                "subject": subject,
                "effectiveDateTime": "2023-05-10",
                "valueQuantity": {"value": 12.0, "unit": "mg/L"},
            },
        ),
    ]
    now = datetime.now(UTC)
    op.bulk_insert(
        patients,
        [
            {
                "id": PATIENT_ROW_ID,
                "dataset_patient_id": "P-0001",
                "display_name": "Alex Sample",
                "birth_date": date(1985, 4, 12),
                "dataset_version": "demo",
                "is_synthetic": True,
            }
        ],
    )
    op.bulk_insert(
        resources,
        [
            {
                "id": f"00000000-0000-4000-8000-0000000001{index:02d}",
                "patient_id": PATIENT_ROW_ID,
                "resource_type": resource_type,
                "resource_fhir_id": fhir_id,
                "effective_date": effective,
                "resource": raw,
                "source_file": SOURCE,
                "loaded_at": now,
            }
            for index, (resource_type, fhir_id, effective, raw) in enumerate(rows)
        ],
    )


def downgrade() -> None:
    for table, column in (("fhir_resources", "patient_id"), ("patients", "id")):
        op.execute(sa.text(f"DELETE FROM {table} WHERE {column} = :p").bindparams(p=PATIENT_ROW_ID))
