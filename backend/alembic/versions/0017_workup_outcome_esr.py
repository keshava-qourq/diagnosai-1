"""The optional ESR result on a workup outcome.

Revision ID: 0017
Revises: 0016
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0017"
down_revision: str | None = "0016"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.add_column("workup_outcomes", sa.Column("esr_result", sa.String(20), nullable=True))


def downgrade() -> None:
    op.drop_column("workup_outcomes", "esr_result")
