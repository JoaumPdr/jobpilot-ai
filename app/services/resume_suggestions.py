"""Gera sugestões de currículo sob demanda com vínculo literal ao texto base."""

import json
from collections.abc import Callable
from functools import cache
from pathlib import Path
from uuid import UUID

from pydantic import ValidationError

from app.core.errors import ConflictError, DomainError, InvalidDataError
from app.core.source_policy import llm_operation, require_job_operation
from app.llm.providers import LLMProvider, LLMProviderError
from app.schemas.resume import (
    ResumeStructure,
    ResumeSuggestion,
    ResumeSuggestionOutput,
    ResumeSuggestionRequest,
    ResumeSuggestions,
)
from app.services.jobs import JobService
from app.services.profile import ProfileService
from app.services.resume_validation import (
    RESUME_ACTION_PROPOSALS,
    assess_resume_suggestion,
)

_PROMPT_VERSION = "resume-suggestions-v2"
_MAX_INPUT_CHARACTERS = 24_000


class ResumeSuggestionUnavailable(DomainError):
    status_code = 503
    error = "service_unavailable"
    default_message = "O provedor local de sugestões de currículo está indisponível."


class ResumeSuggestionInvalidOutput(DomainError):
    status_code = 502
    error = "invalid_provider_output"
    default_message = "O provedor retornou sugestões sem evidência válida."


@cache
def _system_prompt() -> str:
    path = Path(__file__).resolve().parents[2] / "prompts" / f"{_PROMPT_VERSION}.txt"
    schema = json.dumps(ResumeSuggestionOutput.model_json_schema(), ensure_ascii=False)
    actions = json.dumps(RESUME_ACTION_PROPOSALS, ensure_ascii=False)
    return (
        f"{path.read_text(encoding='utf-8').strip()}\n\n"
        f"Propostas fixas por tipo:\n{actions}\n\nEsquema JSON:\n{schema}"
    )


def _validate_suggestions(
    raw: str, structure: ResumeStructure
) -> list[ResumeSuggestion]:
    try:
        output = ResumeSuggestionOutput.model_validate_json(raw)
    except ValidationError:
        # Erros de validação do provedor podem conter texto do currículo.
        raise ResumeSuggestionInvalidOutput() from None

    excerpts = {
        excerpt.id: excerpt
        for section in structure.sections
        for excerpt in (section.heading, *section.excerpts)
        if excerpt is not None
    }
    suggestions: list[ResumeSuggestion] = []
    for draft in output.suggestions:
        evidence = excerpts.get(draft.excerpt_id)
        if evidence is None or draft.quote not in evidence.text:
            raise ResumeSuggestionInvalidOutput()
        suggestions.append(
            ResumeSuggestion(
                type=draft.type,
                proposal=draft.proposal,
                evidence=evidence,
                validation=assess_resume_suggestion(draft, evidence),
            )
        )
    return suggestions


class ResumeSuggestionService:
    """Confere a confirmação da revisão antes de gerar sugestões transientes."""

    def __init__(
        self,
        profiles: ProfileService,
        jobs: JobService,
        get_provider: Callable[[], LLMProvider | None],
    ) -> None:
        self._profiles = profiles
        self._jobs = jobs
        self._get_provider = get_provider

    def generate(
        self, candidate_id: UUID, request: ResumeSuggestionRequest
    ) -> ResumeSuggestions:
        structure = self._profiles.get_resume_structure(candidate_id)
        if structure.revision != request.revision or not structure.confirmed:
            raise ConflictError("Revise e confirme a versão atual do currículo.")

        job = None
        job_context = None
        if request.job_id is not None:
            job, requirements = self._jobs.get_matching_inputs(request.job_id)
            job_context = {
                "title": job.title,
                "requirements": sorted(
                    (item.skill.canonical_name, item.requirement_type.value)
                    for item in requirements
                ),
            }
        user_prompt = json.dumps(
            {
                "sections": [
                    section.model_dump(mode="json") for section in structure.sections
                ],
                "job": job_context,
            },
            ensure_ascii=False,
        )
        if len(user_prompt) > _MAX_INPUT_CHARACTERS:
            raise InvalidDataError(
                "O currículo e a vaga excedem o limite de entrada para sugestões."
            )

        provider = self._get_provider()
        if provider is None:
            raise ResumeSuggestionUnavailable()
        if job is not None:
            require_job_operation(job, llm_operation(provider.name))
        try:
            result = provider.complete(
                system_prompt=_system_prompt(), user_prompt=user_prompt
            )
        except LLMProviderError:
            raise ResumeSuggestionUnavailable() from None

        return ResumeSuggestions(
            revision=structure.revision,
            job_id=request.job_id,
            prompt_version=_PROMPT_VERSION,
            suggestions=_validate_suggestions(result.text, structure),
        )
