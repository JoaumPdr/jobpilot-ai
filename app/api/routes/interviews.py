"""Rotas de registro, consulta, edição e exclusão de entrevistas."""

from uuid import UUID

from fastapi import APIRouter, Response, status

from app.api.dependencies import InterviewServiceDep
from app.schemas.interviews import InterviewCreate, InterviewRead, InterviewUpdate

router = APIRouter(
    prefix="/candidates/{candidate_id}/applications/{application_id}/interviews",
    tags=["entrevistas"],
)


@router.get("")
def list_interviews(
    candidate_id: UUID, application_id: UUID, service: InterviewServiceDep
) -> list[InterviewRead]:
    """Lista as entrevistas da candidatura em ordem de horário."""
    return [
        InterviewRead.model_validate(item)
        for item in service.list_interviews(candidate_id, application_id)
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_interview(
    candidate_id: UUID,
    application_id: UUID,
    data: InterviewCreate,
    service: InterviewServiceDep,
) -> InterviewRead:
    """Registra uma entrevista para a candidatura."""
    return InterviewRead.model_validate(
        service.create(candidate_id, application_id, data)
    )


@router.get("/{interview_id}")
def get_interview(
    candidate_id: UUID,
    application_id: UUID,
    interview_id: UUID,
    service: InterviewServiceDep,
) -> InterviewRead:
    """Consulta uma entrevista no escopo da candidatura."""
    return InterviewRead.model_validate(
        service.get_interview(candidate_id, application_id, interview_id)
    )


@router.patch("/{interview_id}")
def update_interview(
    candidate_id: UUID,
    application_id: UUID,
    interview_id: UUID,
    data: InterviewUpdate,
    service: InterviewServiceDep,
) -> InterviewRead:
    """Atualiza os campos enviados."""
    return InterviewRead.model_validate(
        service.update(candidate_id, application_id, interview_id, data)
    )


@router.delete("/{interview_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_interview(
    candidate_id: UUID,
    application_id: UUID,
    interview_id: UUID,
    service: InterviewServiceDep,
) -> Response:
    """Remove a entrevista da candidatura."""
    service.delete(candidate_id, application_id, interview_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
