"""Cria o registro de entrevistas vinculadas às candidaturas."""

import sqlalchemy as sa
from alembic import op

revision = "000000000011"
down_revision = "000000000010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Cria a tabela, a chave estrangeira e o índice de consulta."""
    op.create_table(
        "interviews",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "application_id",
            sa.Uuid(),
            sa.ForeignKey("applications.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("type", sa.String(100), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("outcome", sa.Text()),
        sa.CheckConstraint("btrim(type) <> ''", name="ck_interviews_type"),
    )
    op.create_index(
        "ix_interviews_application_schedule",
        "interviews",
        ["application_id", "scheduled_at", "id"],
    )


def downgrade() -> None:
    """Remove a tabela de entrevistas e preserva as candidaturas."""
    op.drop_table("interviews")
