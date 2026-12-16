"""Cria rascunhos revisáveis e registra decisões explícitas sobre cada versão."""

import re
from datetime import UTC, datetime
from difflib import unified_diff
from uuid import UUID

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.collectors.base import SourceOperation
from app.core.errors import ConflictError, DomainError, InvalidDataError, NotFoundError
from app.core.source_policy import require_job_operation
from app.models.resume_version import ResumeVersion, ResumeVersionStatus
from app.repositories.jobs import JobRepository
from app.repositories.profile import CandidateRepository
from app.repositories.resume_versions import ResumeVersionRepository
from app.schemas.resume import (
    ResumeStructure,
    ResumeSuggestion,
    ResumeSuggestionType,
    ResumeSuggestionValidation,
)
from app.schemas.resume_version import (
    ResumeVersionCreate,
    ResumeVersionDecision,
    ResumeVersionDetail,
    ResumeVersionRead,
)
from app.services.resume import structure_resume
from app.services.resume_validation import assess_resume_suggestion

_MARKDOWN_PREFIX = re.compile(r"^[ \t]*(?:(?:#{1,6}|[-*+•]|\d+[.)])[ \t]+)?")


def _apply_selections(
    source: str,
    structure: ResumeStructure,
    selected: dict[tuple[UUID, ResumeSuggestionType], ResumeSuggestion],
) -> str:
    original = source.splitlines()
    updated = original.copy()
    changes: dict[UUID, str] = {}
    for section in structure.sections:
        for excerpt in (section.heading, *section.excerpts):
            if excerpt is None:
                continue
            rewrite = selected.get((excerpt.id, ResumeSuggestionType.REWRITE))
            line = rewrite.proposal if rewrite is not None else excerpt.text
            if (excerpt.id, ResumeSuggestionType.HIGHLIGHT) in selected:
                match = _MARKDOWN_PREFIX.match(line)
                prefix_end = match.end() if match is not None else 0
                line = f"{line[:prefix_end]}**{line[prefix_end:]}**"
            changes[excerpt.id] = line

        if section.heading is not None:
            updated[section.heading.line_number - 1] = changes[section.heading.id]
        # A ordenação estável conserva a ordem relativa dos trechos movidos.
        reordered = sorted(
            section.excerpts,
            key=lambda excerpt: (
                (excerpt.id, ResumeSuggestionType.REORDER) not in selected
            ),
        )
        for slot, excerpt in zip(section.excerpts, reordered, strict=True):
            updated[slot.line_number - 1] = changes[excerpt.id]

    return "".join(
        new_line + full_line[len(old_line) :]
        for new_line, old_line, full_line in zip(
            updated, original, source.splitlines(keepends=True), strict=True
        )
    )


def _verified_selections(
    request: ResumeVersionCreate, structure: ResumeStructure
) -> dict[tuple[UUID, ResumeSuggestionType], ResumeSuggestion]:
    excerpts = {
        excerpt.id: excerpt
        for section in structure.sections
        for excerpt in (section.heading, *section.excerpts)
        if excerpt is not None
    }
    heading_ids = {
        section.heading.id
        for section in structure.sections
        if section.heading is not None
    }
    selected: dict[tuple[UUID, ResumeSuggestionType], ResumeSuggestion] = {}
    for selection in request.suggestions:
        evidence = excerpts.get(selection.excerpt_id)
        if evidence is None:
            raise InvalidDataError("O trecho selecionado não pertence à revisão.")
        key = (selection.excerpt_id, selection.type)
        if key in selected:
            raise InvalidDataError("A seleção contém uma operação repetida.")
        if (
            selection.type is ResumeSuggestionType.REORDER
            and evidence.id in heading_ids
        ):
            raise InvalidDataError(
                "A reordenação se aplica aos trechos dentro da seção."
            )
        validation = assess_resume_suggestion(selection, evidence)
        if validation is not ResumeSuggestionValidation.PRESERVES_EVIDENCE:
            raise InvalidDataError(
                "A proposta selecionada não preserva o trecho original."
            )
        selected[key] = ResumeSuggestion(
            type=selection.type,
            proposal=selection.proposal,
            evidence=evidence,
            validation=validation,
        )
    return selected


class ResumeVersionService:
    def __init__(
        self,
        versions: ResumeVersionRepository,
        candidates: CandidateRepository,
        jobs: JobRepository,
    ) -> None:
        self._versions = versions
        self._candidates = candidates
        self._jobs = jobs

    def create(
        self, candidate_id: UUID, request: ResumeVersionCreate
    ) -> ResumeVersionDetail:
        # A alteração do texto base e a criação disputam o mesmo bloqueio.
        candidate = self._candidates.get_resume_candidate(candidate_id, for_update=True)
        if candidate is None:
            raise NotFoundError("Candidato não encontrado.")
        source = candidate.resume_text
        structure = structure_resume(
            candidate_id, source, candidate.confirmed_resume_revision
        )
        if not structure.confirmed or structure.revision != request.revision:
            raise ConflictError("Revise e confirme a versão atual do currículo.")
        parent = (
            self._require_version(candidate_id, request.parent_version_id)
            if request.parent_version_id is not None
            else None
        )
        if request.job_id is not None:
            job = self._jobs.get(request.job_id)
            if job is None:
                raise NotFoundError("Vaga não encontrada.")
            require_job_operation(job, SourceOperation.EXPORT)

        selected = _verified_selections(request, structure)
        content = _apply_selections(source, structure, selected)
        previous_content = parent.content if parent is not None else source
        version = ResumeVersion(
            candidate_id=candidate_id,
            job_id=request.job_id,
            parent_version_id=request.parent_version_id,
            source_revision=structure.revision,
            content=content,
            suggestions=[item.model_dump(mode="json") for item in selected.values()],
            diff=list(
                unified_diff(
                    previous_content.splitlines(),
                    content.splitlines(),
                    fromfile=str(parent.id) if parent is not None else "curriculo-base",
                    tofile="nova-versao",
                    lineterm="",
                )
            ),
        )
        self._versions.add(version)
        return self._save(version)

    def list_by_candidate(self, candidate_id: UUID) -> list[ResumeVersionRead]:
        if not self._candidates.exists(candidate_id):
            raise NotFoundError("Candidato não encontrado.")
        return [
            ResumeVersionRead.model_validate(version)
            for version in self._versions.list_by_candidate(candidate_id)
        ]

    def get(self, candidate_id: UUID, version_id: UUID) -> ResumeVersionDetail:
        return _detail(self._require_version(candidate_id, version_id))

    def export_markdown(self, candidate_id: UUID, version_id: UUID) -> str:
        """Entrega o conteúdo que recebeu aprovação explícita."""
        version = self._require_version(candidate_id, version_id)
        if version.job_id is not None:
            job = self._jobs.get(version.job_id)
            if job is not None:
                require_job_operation(job, SourceOperation.EXPORT)
        if version.status != ResumeVersionStatus.APPROVED:
            raise ConflictError("A exportação exige uma versão aprovada.")
        return version.content

    def decide(
        self, candidate_id: UUID, version_id: UUID, decision: ResumeVersionDecision
    ) -> ResumeVersionDetail:
        version = self._require_version(candidate_id, version_id, lock=True)
        if version.status == decision.status:
            return _detail(version)
        if version.status != ResumeVersionStatus.DRAFT:
            raise ConflictError("A versão já recebeu uma decisão.")
        version.status = decision.status.value
        version.decided_at = datetime.now(UTC)
        return self._save(version)

    def _require_version(
        self, candidate_id: UUID, version_id: UUID, *, lock: bool = False
    ) -> ResumeVersion:
        version = self._versions.get(candidate_id, version_id, lock=lock)
        if version is None:
            raise NotFoundError("Versão de currículo não encontrada.")
        return version

    def _save(self, version: ResumeVersion) -> ResumeVersionDetail:
        try:
            self._versions.flush()
            detail = ResumeVersionDetail.model_validate(version)
            self._versions.commit()
        except (SQLAlchemyError, ValidationError):
            # Parâmetros de um erro de persistência podem conter o currículo.
            self._versions.rollback()
            raise DomainError(
                "Não foi possível salvar a versão do currículo."
            ) from None
        return detail


def _detail(version: ResumeVersion) -> ResumeVersionDetail:
    try:
        return ResumeVersionDetail.model_validate(version)
    except ValidationError:
        raise DomainError("Não foi possível ler a versão do currículo.") from None
