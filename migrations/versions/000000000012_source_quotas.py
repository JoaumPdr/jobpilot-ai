"""Registra tentativas e prazo de espera por fornecedor."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY

revision = "000000000012"
down_revision = "000000000011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "source_quotas",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("source", sa.String(100), unique=True, nullable=False),
        sa.Column("attempts", ARRAY(sa.DateTime(timezone=True)), nullable=False),
        sa.Column("retry_after", sa.DateTime(timezone=True)),
    )


def downgrade() -> None:
    op.drop_table("source_quotas")
