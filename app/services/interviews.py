"""Casos de uso de entrevistas com isolamento por candidato e candidatura."""

from uuid import UUID

from app.core.errors import NotFoundError
from app.models.interview import Interview
from app.repositories.applications import ApplicationRepository
from app.repositories.interviews import InterviewRepository
from app.schemas.interviews import InterviewCreate, InterviewUpdate


class InterviewService:
    """Valida a candidatura antes de ler ou alterar suas entrevistas."""

    def __init__(
        self, interviews: InterviewRepository, applications: ApplicationRepository
    ):
        self._interviews = interviews
        self._applications = applications

    def _require_application(
        self, candidate_id: UUID, application_id: UUID, *, lock: bool = False
    ) -> None:
        if self._applications.get(candidate_id, application_id, lock=lock) is None:
            raise NotFoundError("Candidatura não encontrada.")

    def list_interviews(
        self, candidate_id: UUID, application_id: UUID
    ) -> list[Interview]:
        """Lista as entrevistas da candidatura ou retorna erro de escopo."""
        self._require_application(candidate_id, application_id)
        return self._interviews.list_by_application(application_id)

    def get_interview(
        self,
        candidate_id: UUID,
        application_id: UUID,
        interview_id: UUID,
        *,
        lock: bool = False,
    ) -> Interview:
        """Busca uma entrevista no escopo informado ou levanta NotFoundError."""
        self._require_application(candidate_id, application_id, lock=lock)
        interview = self._interviews.get(application_id, interview_id)
        if interview is None:
            raise NotFoundError("Entrevista não encontrada.")
        return interview

    def create(
        self, candidate_id: UUID, application_id: UUID, data: InterviewCreate
    ) -> Interview:
        """Registra uma entrevista para a candidatura informada."""
        # O bloqueio mantém a candidatura presente até a gravação do vínculo.
        self._require_application(candidate_id, application_id, lock=True)
        interview = Interview(application_id=application_id, **data.model_dump())
        self._interviews.add(interview)
        self._interviews.commit()
        return interview

    def update(
        self,
        candidate_id: UUID,
        application_id: UUID,
        interview_id: UUID,
        data: InterviewUpdate,
    ) -> Interview:
        """Atualiza só os campos enviados para a entrevista."""
        interview = self.get_interview(
            candidate_id, application_id, interview_id, lock=True
        )
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(interview, field, value)
        self._interviews.commit()
        return interview

    def delete(
        self, candidate_id: UUID, application_id: UUID, interview_id: UUID
    ) -> None:
        """Remove a entrevista identificada no escopo da candidatura."""
        interview = self.get_interview(
            candidate_id, application_id, interview_id, lock=True
        )
        self._interviews.delete(interview)
        self._interviews.commit()
