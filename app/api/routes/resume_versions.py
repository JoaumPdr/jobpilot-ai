"""Rotas de revisão e decisão de versões de currículo."""

from uuid import UUID

from fastapi import APIRouter, status

from app.api.dependencies import ResumeVersionServiceDep
from app.schemas.resume_version import (
    ResumeVersionCreate,
    ResumeVersionDecision,
    ResumeVersionDetail,
    ResumeVersionRead,
)

router = APIRouter(
    prefix="/candidates/{candidate_id}/resume-versions", tags=["currículo"]
)


@router.post(
    "", status_code=status.HTTP_201_CREATED, summary="Cria um rascunho de currículo"
)
def create_resume_version(
    candidate_id: UUID, payload: ResumeVersionCreate, service: ResumeVersionServiceDep
) -> ResumeVersionDetail:
    return service.create(candidate_id, payload)


@router.get("", summary="Lista o histórico de versões de currículo")
def list_resume_versions(
    candidate_id: UUID, service: ResumeVersionServiceDep
) -> list[ResumeVersionRead]:
    return service.list_by_candidate(candidate_id)


@router.get("/{version_id}", summary="Mostra o conteúdo e o diff da versão")
def get_resume_version(
    candidate_id: UUID, version_id: UUID, service: ResumeVersionServiceDep
) -> ResumeVersionDetail:
    return service.get(candidate_id, version_id)


@router.put(
    "/{version_id}/decision", summary="Aprova ou rejeita explicitamente uma versão"
)
def decide_resume_version(
    candidate_id: UUID,
    version_id: UUID,
    payload: ResumeVersionDecision,
    service: ResumeVersionServiceDep,
) -> ResumeVersionDetail:
    return service.decide(candidate_id, version_id, payload)
