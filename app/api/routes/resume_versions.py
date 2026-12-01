"""Rotas de revisão e decisão de versões de currículo."""

from uuid import UUID

from fastapi import APIRouter, Response, status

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


@router.get(
    "/{version_id}/export",
    response_class=Response,
    summary="Baixa o Markdown de uma versão aprovada",
    responses={
        200: {
            "description": "Conteúdo aprovado em Markdown",
            "content": {"text/markdown": {"schema": {"type": "string"}}},
        },
        404: {"description": "Versão ausente para o candidato"},
        409: {"description": "Versão sem aprovação"},
    },
)
def export_resume_version(
    candidate_id: UUID, version_id: UUID, service: ResumeVersionServiceDep
) -> Response:
    return Response(
        content=service.export_markdown(candidate_id, version_id),
        media_type="text/markdown",
        headers={
            "Content-Disposition": f'attachment; filename="curriculo-{version_id}.md"',
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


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
