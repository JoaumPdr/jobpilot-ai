"""Exercita o currículo confirmado com PostgreSQL e geração simulada."""

import json
from typing import Any
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api import dependencies
from app.llm.providers import FakeLLMProvider, LLMProviderError, LLMResponse


def _preview(
    client: TestClient,
    *,
    confirmed: bool = True,
    source: str = "## Experiência\n- Mantive rotinas de teste em Python.",
) -> tuple[str, dict[str, Any]]:
    candidate = client.post(
        "/candidates", json={"name": "Perfil sintético", "resume_text": source}
    )
    assert candidate.status_code == 201, candidate.text
    path = f"/candidates/{candidate.json()['id']}/resume-structure"
    preview = client.get(path)
    assert preview.status_code == 200, preview.text
    structure = preview.json()
    if confirmed:
        confirmation = client.put(
            f"{path}/confirmation", json={"revision": structure["revision"]}
        )
        assert confirmation.status_code == 200, confirmation.text
        structure = confirmation.json()
    return path, structure


def _suggestion(structure: dict[str, Any]) -> dict[str, str]:
    return {
        "type": "destacar",
        "excerpt_id": structure["sections"][0]["excerpts"][0]["id"],
        "quote": "rotinas de teste em Python",
        "proposal": "Dê destaque às rotinas de teste.",
    }


def test_suggestions_use_original_evidence_and_optional_job(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    route, original = _preview(api_client)
    suggestions = [
        {**_suggestion(original), "type": kind}
        for kind in ("reordenar", "reescrever", "destacar", "nao_comprovado")
    ]
    job = api_client.post(
        "/jobs",
        json={
            "title": "Vaga sintética",
            "company": "Exemplo",
            "description": "Requisitos: Python. Contexto privado da vaga.",
            "url": "https://example.com/jobs/f5-t02",
        },
    )
    assert job.status_code == 201, job.text
    job_id = job.json()["job"]["id"]
    generator = Mock(
        return_value=LLMResponse(text=json.dumps({"suggestions": suggestions}))
    )
    monkeypatch.setattr(
        dependencies, "build_llm_provider", lambda _: Mock(complete=generator)
    )

    result = api_client.post(
        f"{route}/suggestions",
        json={"revision": original["revision"], "job_id": job_id},
    )

    assert result.status_code == 200, result.text
    body = result.json()
    assert body["job_id"] == job_id
    assert body["revision"] == original["revision"]
    assert body["prompt_version"] == "resume-suggestions-v1"
    assert [item["type"] for item in body["suggestions"]] == [
        draft["type"] for draft in suggestions
    ]
    evidence = original["sections"][0]["excerpts"][0]
    assert all(item["evidence"] == evidence for item in body["suggestions"])
    assert api_client.get(route).json() == original
    generator.assert_called_once()
    prompt = json.loads(generator.call_args.kwargs["user_prompt"])
    assert prompt["sections"] == original["sections"]
    assert prompt["job"] == {
        "title": "Vaga sintética",
        "requirements": [["Python", "obrigatorio"]],
    }


@pytest.mark.parametrize("invalid", ["missing", "unknown_id", "quote", "blank", "type"])
def test_suggestions_reject_output_without_valid_evidence(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch, invalid: str
) -> None:
    route, original = _preview(api_client)
    valid = _suggestion(original)
    draft = valid.copy()
    if invalid == "missing":
        draft.pop("quote")
    elif invalid == "unknown_id":
        draft["excerpt_id"] = str(uuid4())
    elif invalid == "quote":
        draft["quote"] = "citação inventada"
    elif invalid == "blank":
        draft["quote"] = "   "
    else:
        draft["type"] = "inventar"
    response = LLMResponse(text=json.dumps({"suggestions": [valid, draft]}))
    monkeypatch.setattr(
        dependencies, "build_llm_provider", lambda _: FakeLLMProvider(response=response)
    )

    result = api_client.post(
        f"{route}/suggestions", json={"revision": original["revision"]}
    )

    assert result.status_code == 502
    assert result.json()["error"] == "invalid_provider_output"
    assert "suggestions" not in result.json()
    assert "citação inventada" not in result.text


@pytest.mark.parametrize("confirmed", [False, True])
def test_suggestions_require_current_confirmed_revision(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch, confirmed: bool
) -> None:
    route, original = _preview(api_client, confirmed=confirmed)
    revision = "a" * 64 if confirmed else original["revision"]
    provider_factory = Mock()
    monkeypatch.setattr(dependencies, "build_llm_provider", provider_factory)

    result = api_client.post(f"{route}/suggestions", json={"revision": revision})

    assert result.status_code == 409
    provider_factory.assert_not_called()


def test_suggestions_allow_empty_results_and_handle_provider_outage(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    route, structure = _preview(api_client)
    payload = {"revision": structure["revision"]}
    monkeypatch.setattr(dependencies, "build_llm_provider", lambda _: None)
    assert api_client.post(f"{route}/suggestions", json=payload).status_code == 503

    provider = Mock(complete=Mock(side_effect=LLMProviderError("diagnóstico interno")))
    monkeypatch.setattr(dependencies, "build_llm_provider", lambda _: provider)
    failed = api_client.post(f"{route}/suggestions", json=payload)
    assert failed.status_code == 503
    assert "diagnóstico interno" not in failed.text

    provider.complete.side_effect = None
    provider.complete.return_value = LLMResponse(text='{"suggestions": []}')
    empty = api_client.post(f"{route}/suggestions", json=payload)
    assert empty.status_code == 200
    assert empty.json()["job_id"] is None
    assert empty.json()["suggestions"] == []


def test_suggestions_reject_oversized_input_before_generation(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    route, structure = _preview(api_client, source="X" * 24_001)
    provider_factory = Mock()
    monkeypatch.setattr(dependencies, "build_llm_provider", provider_factory)

    result = api_client.post(
        f"{route}/suggestions", json={"revision": structure["revision"]}
    )

    assert result.status_code == 422
    provider_factory.assert_not_called()
