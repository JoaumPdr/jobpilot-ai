"""Compara propostas com a evidência sem assumir equivalência semântica."""

import re

from app.schemas.resume import (
    ResumeExcerpt,
    ResumeSuggestionSelection,
    ResumeSuggestionType,
    ResumeSuggestionValidation,
)

RESUME_ACTION_PROPOSALS = {
    ResumeSuggestionType.REORDER: "Mover o trecho para o início da seção.",
    ResumeSuggestionType.HIGHLIGHT: "Destacar o trecho citado.",
}
_HORIZONTAL_SPACING = re.compile(r"[ \t]+")


def assess_resume_suggestion(
    draft: ResumeSuggestionSelection, evidence: ResumeExcerpt
) -> ResumeSuggestionValidation:
    """Reconhece alterações mecânicas e sinaliza todo conteúdo livre."""
    if draft.type is ResumeSuggestionType.REWRITE:
        # Preservar a ordem e a pontuação evita validar mudanças de sentido
        # feitas com as mesmas palavras ou os mesmos números.
        preserves_evidence = _HORIZONTAL_SPACING.sub(
            " ", draft.proposal.strip(" \t")
        ) == _HORIZONTAL_SPACING.sub(" ", evidence.text.strip(" \t"))
    else:
        # As duas ações fixas mudam somente a disposição do trecho. Alertas
        # e instruções livres ficam disponíveis para revisão humana.
        preserves_evidence = draft.proposal == RESUME_ACTION_PROPOSALS.get(draft.type)

    if preserves_evidence:
        return ResumeSuggestionValidation.PRESERVES_EVIDENCE
    return ResumeSuggestionValidation.REQUIRES_REVIEW
