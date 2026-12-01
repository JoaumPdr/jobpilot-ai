"""Consultas de versões restritas ao candidato da rota."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import defer

from app.models.resume_version import ResumeVersion
from app.repositories.base import BaseRepository


class ResumeVersionRepository(BaseRepository):
    def list_by_candidate(self, candidate_id: UUID) -> list[ResumeVersion]:
        stmt = (
            select(ResumeVersion)
            .where(ResumeVersion.candidate_id == candidate_id)
            .options(
                defer(ResumeVersion.content),
                defer(ResumeVersion.suggestions),
                defer(ResumeVersion.diff),
            )
            .order_by(ResumeVersion.created_at.desc(), ResumeVersion.id.desc())
        )
        return list(self._db.scalars(stmt))

    def get(
        self, candidate_id: UUID, version_id: UUID, *, lock: bool = False
    ) -> ResumeVersion | None:
        stmt = select(ResumeVersion).where(
            ResumeVersion.id == version_id, ResumeVersion.candidate_id == candidate_id
        )
        if lock:
            stmt = stmt.with_for_update().execution_options(populate_existing=True)
        return self._db.scalar(stmt)

    def add(self, version: ResumeVersion) -> None:
        self._db.add(version)

    def flush(self) -> None:
        self._db.flush()
