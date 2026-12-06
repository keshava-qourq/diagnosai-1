"""Evaluation runs carry their dataset version, pack version, synthetic label and note."""

import sqlalchemy as sa
from alembic import op

revision: str = "0019"
down_revision: str | None = "0018"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for name in ("dataset_version", "pack_version"):
        op.add_column(
            "evaluation_runs",
            sa.Column(name, sa.String(100), nullable=False, server_default=""),
        )
    for name in ("synthetic_label", "clinical_note"):
        op.add_column(
            "evaluation_runs", sa.Column(name, sa.Text, nullable=False, server_default="")
        )


def downgrade() -> None:
    for name in ("clinical_note", "synthetic_label", "pack_version", "dataset_version"):
        op.drop_column("evaluation_runs", name)
