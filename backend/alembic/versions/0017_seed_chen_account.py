"""The seeded account Dr. Chen, whose password is the documented placeholder.

The account must set a real password at first sign-in (`must_change_password`).

Revision ID: 0017
Revises: 0016
"""

from uuid import uuid4

import sqlalchemy as sa
from alembic import op

revision: str = "0017"
down_revision: str | None = "0016"
branch_labels: str | None = None
depends_on: str | None = None

EMAIL = "chen@example.com"
ROLE = "clinician"


def upgrade() -> None:
    from app.auth import PLACEHOLDER_PASSWORD, hash_password

    users = sa.table(
        "users",
        sa.column("id", sa.String),
        sa.column("email", sa.String),
        sa.column("password_hash", sa.String),
        sa.column("role", sa.String),
        sa.column("must_change_password", sa.Boolean),
        sa.column("is_active", sa.Boolean),
    )
    bind = op.get_bind()
    found = bind.execute(sa.select(users.c.id).where(users.c.email == EMAIL)).first()
    if found is not None:
        return
    op.bulk_insert(
        users,
        [
            {
                "id": str(uuid4()),
                "email": EMAIL,
                "password_hash": hash_password(PLACEHOLDER_PASSWORD),
                "role": ROLE,
                "must_change_password": True,
                "is_active": True,
            }
        ],
    )


def downgrade() -> None:
    op.execute(sa.text("DELETE FROM users WHERE email = :e").bindparams(e=EMAIL))
