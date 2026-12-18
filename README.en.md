# JobPilot AI

[Português](README.md) · **English** · [Repository](https://github.com/JoaumPdr/jobpilot-ai)

[![CI for the Phase 7 candidate](https://github.com/JoaumPdr/jobpilot-ai/actions/workflows/ci.yml/badge.svg?branch=phase%2F07-hardening-release)](https://github.com/JoaumPdr/jobpilot-ai/actions/workflows/ci.yml?query=branch%3Aphase%2F07-hardening-release)

JobPilot AI is a personal assistant for finding and analyzing job listings and tracking applications. It demonstrates software engineering, data engineering, and multi-agent orchestration with Alethe.

## Start here

| If you want to | Open |
| --- | --- |
| Install the local package, configure it, or diagnose startup | [Installation guide](docs/instalacao-local.md) |
| Add a fictitious job, match listings, review a résumé, or track an interview | [Usage guide](docs/uso.md) |
| Back up or restore your data | [Backup and restore](docs/backup-restauracao.md) |
| Set up the development environment and run tests | [Development guide](docs/desenvolvimento.md) |
| Contribute or report a problem | [Contribution guide](CONTRIBUTING.md) |
| Review the architecture, decisions and evidence | [Technical architecture](Technical_Architecture.md) · [Technical report](RELATORIO.md) · [Changelog](CHANGELOG.md) |

The linked operational and maintenance guides are in Brazilian Portuguese. The technical API reference is available from Swagger UI when the API is running.

## Current status

**Phase 7, v1.0.0 candidate.** The branch `phase/07-hardening-release` contains the local package. Developer checks exercised installation with an empty volume, persistence and restore. In the first independent clean-installation trial, public startup failed twice in the test environment and an assisted start succeeded. A reactivated copy showed the same job after restart. The original sequence ended with criteria 16–19 blocked. Those criteria cover recreation, backup, an empty target and restore. The final independent trial is pending. [Initial trial](docs/tasks/FASE-07/F7-T09-a.md) · [Audit](docs/tasks/FASE-07/F7-T09-b.md)

The [v0.1.0 MVP](https://github.com/JoaumPdr/jobpilot-ai/releases/tag/v0.1.0) covers profile, catalog, deterministic matching, optional AI analysis, and batch orchestration. The later [fase-05](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-05) and [fase-06](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-06) milestones add résumé review, the dashboard, interviews and analytics. [Roadmap](docs/BACKLOG.md)

## Local distribution with Docker Compose

Use Git, a browser, Docker in Linux-container mode, and a Compose plugin that supports `!reset` and `up --wait`. The first build needs internet access. The package includes Python, uv and PostgreSQL.

Follow the [installation guide](docs/instalacao-local.md) to check out the candidate, copy `compose.env.example` to a private `.env`, and set `JOBPILOT_POSTGRES_PASSWORD`. After startup, confirm that PostgreSQL, the API and the dashboard are healthy and that migrations exited with code zero. Open the [dashboard](http://127.0.0.1:8501) and select **Conexão com a API**. Use [Swagger UI](http://127.0.0.1:8000/docs) to create a profile or add an individual job. The catalog, deterministic matching, and application tracking work with AI disabled. [Usage examples](docs/uso.md) · [Backup and restore](docs/backup-restauracao.md)

## Dashboard screenshots

These screens were captured in a running dashboard with fictitious data. [Capture record](docs/tasks/FASE-06/F6-T06.md)

![Dashboard analytics with date filters, funnel rates, skills demand, and performance by source](docs/images/dashboard/analytics.png)

[Ranking and score evidence](docs/images/dashboard/ranking.png) · [Applications and interview history](docs/images/dashboard/candidaturas.png)

## Architecture overview

```mermaid
flowchart LR
  Browser --> Streamlit
  Browser --> Swagger
  Streamlit --> FastAPI
  Swagger --> FastAPI
  FastAPI --> Services
  Services --> PostgreSQL
  FastAPI --> LangGraph
  LangGraph --> Services
  Services -.-> Ollama
```

[Technical architecture, data and deployment](Technical_Architecture.md)

## Principles, privacy and license

The application recommends and prepares. You review, decide, and submit applications yourself. Résumé drafting only uses supported facts. The application validates LLM output and relies on deterministic Python rules where they suffice.

The local database may contain personal data. Keep `.env`, résumés, database dumps and backups private. Access to external listings depends on each provider's terms and configuration. The MIT license covers the code. [Privacy and sources](docs/privacy-and-sources.md) · [MIT license](LICENSE)

## Reference walkthroughs

| Topic | Guide |
| --- | --- |
| Development environment and tests | [Development](docs/desenvolvimento.md) |
| Profile, import and applications | [Phase 1 walkthrough](docs/uso.md#fluxo-da-fase-1) |
| Matching | [Phase 2 walkthrough](docs/uso.md#fluxo-da-fase-2) |
| Optional AI analysis | [Phase 3 walkthrough](docs/uso.md#fluxo-da-fase-3) |
| Batch execution | [Pipeline API](docs/uso.md#executar-um-lote-pela-api) |
| Résumé | [Review the base résumé](docs/uso.md#revisar-a-estrutura-do-currículo-base) |
| First external search | [Remotive](docs/desenvolvimento.md#primeira-busca-na-remotive) |
