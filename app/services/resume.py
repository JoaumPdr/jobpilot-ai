"""Conversão local do currículo base com referência a cada trecho original."""

from __future__ import annotations

import re
from collections import Counter
from hashlib import sha256
from uuid import UUID, uuid5

from app.schemas.resume import ResumeExcerpt, ResumeSection, ResumeStructure

# Ao mudar as regras de conversão, mude a versão para pedir nova confirmação.
_STRUCTURE_VERSION = "1"
_MARKDOWN_HEADING = re.compile(r"#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?")
_KNOWN_HEADINGS = frozenset(
    {
        "certificações",
        "certifications",
        "competências",
        "education",
        "experience",
        "experiência",
        "experiência profissional",
        "experiências",
        "formação",
        "formação acadêmica",
        "habilidades",
        "idiomas",
        "languages",
        "projects",
        "projetos",
        "resumo",
        "skills",
        "summary",
        "work experience",
    }
)


def _heading_title(stripped_line: str) -> str | None:
    """Reconhece cabeçalhos explícitos para preservar as demais linhas como texto."""
    if match := _MARKDOWN_HEADING.fullmatch(stripped_line):
        return match[1]
    label = stripped_line.removesuffix(":").rstrip()
    return label if label.casefold() in _KNOWN_HEADINGS else None


def structure_resume(
    candidate_id: UUID, source: str, confirmed_revision: str | None
) -> ResumeStructure:
    """Agrupa o texto em ordem e preserva a linha original de cada trecho."""
    revision = sha256(
        f"{_STRUCTURE_VERSION}:{candidate_id}:{source}".encode()
    ).hexdigest()
    sections: list[ResumeSection] = []
    occurrences: Counter[str] = Counter()

    for line_number, line in enumerate(source.splitlines(), start=1):
        if not (stripped_line := line.strip()):
            continue

        # A posição pode mudar. A ocorrência distingue duas linhas idênticas.
        occurrences[line] += 1
        excerpt = ResumeExcerpt(
            id=uuid5(candidate_id, f"trecho:{occurrences[line]}:{line}"),
            line_number=line_number,
            text=line,
        )
        if (title := _heading_title(stripped_line)) is not None:
            sections.append(
                ResumeSection(
                    id=uuid5(candidate_id, f"seção:{excerpt.id}"),
                    title=title,
                    heading=excerpt,
                )
            )
            continue
        if not sections:
            sections.append(
                ResumeSection(
                    id=uuid5(candidate_id, "seção:base"),
                    title="Texto base",
                    heading=None,
                )
            )
        sections[-1].excerpts.append(excerpt)

    return ResumeStructure(
        revision=revision,
        confirmed=revision == confirmed_revision,
        sections=sections,
    )
