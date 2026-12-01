"""Confirmação humana vinculada à revisão do currículo base."""

import sqlalchemy as sa
from alembic import op

revision = "000000000009"
down_revision = "000000000008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Mantém os currículos existentes disponíveis para revisão."""
    op.add_column(
        "candidates",
        sa.Column("confirmed_resume_revision", sa.String(64), nullable=True),
    )


def downgrade() -> None:
    """Remove o registro de confirmação e preserva o currículo base."""
    op.drop_column("candidates", "confirmed_resume_revision")
