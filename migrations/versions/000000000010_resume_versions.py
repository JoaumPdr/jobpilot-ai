"""Rascunhos, decisões e histórico de versões de currículo."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "000000000010"
down_revision = "000000000009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "resume_versions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "candidate_id",
            sa.Uuid(),
            sa.ForeignKey("candidates.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("job_id", sa.Uuid(), sa.ForeignKey("jobs.id", ondelete="SET NULL")),
        sa.Column("parent_version_id", sa.Uuid()),
        sa.Column("source_revision", sa.String(64), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("suggestions", JSONB(), nullable=False),
        sa.Column("diff", JSONB(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="rascunho"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("decided_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint(
            "candidate_id", "id", name="uq_resume_versions_candidate_id_id"
        ),
        sa.ForeignKeyConstraint(
            ("candidate_id", "parent_version_id"),
            ("resume_versions.candidate_id", "resume_versions.id"),
            name="fk_resume_versions_candidate_parent",
        ),
        sa.CheckConstraint(
            "status IN ('rascunho', 'aprovada', 'rejeitada')",
            name="ck_resume_versions_status",
        ),
        sa.CheckConstraint(
            "(status = 'rascunho') = (decided_at IS NULL)",
            name="ck_resume_versions_decision",
        ),
    )
    op.create_index(
        "ix_resume_versions_candidate_created",
        "resume_versions",
        ["candidate_id", "created_at", "id"],
    )


def downgrade() -> None:
    op.drop_table("resume_versions")
