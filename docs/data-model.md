# JobPilot AI — Modelo de dados

> Estado do esquema criado pelas migrações Alembic. Atualizar sempre que uma
> migração criar/alterar tabelas (gatilho A.2 do `GUIA_DOCS_E_GIT.md`).
> Revisado na F5-T04. A revisão Alembic atual é `000000000010`.

## Visão geral

- **Chaves primárias:** `UUID` em todas as tabelas (ADR 0010) — evita IDs
  sequenciais expostos e facilita mesclar dados de fontes diferentes.
- **Timestamps:** `TIMESTAMPTZ` com `now()` do servidor no `INSERT`
  (`created_at`/`updated_at`); `updated_at` também usa `now()` do servidor no
  `UPDATE`. Não dependem do relógio da aplicação.
- **JSONB:** `education`, `languages`, `aliases`, listas de preferência,
  `knockout_rules` e `skills_used` guardam JSON válido no banco; a estrutura
  interna é validada pelos schemas Pydantic da API (F1-T02).
- **Exclusão em cascata:** tudo que pertence ao candidato é removido junto
  (`ON DELETE CASCADE`). O catálogo `skills` **não** é apagado em cascata.
- **Vagas:** `jobs` guarda a vaga já normalizada; `import_batches` registra a
  origem e os contadores de cada lote. Apagar um lote ou a vaga original de uma
  duplicata usa `ON DELETE SET NULL` — nada é perdido em cascata.
- **Migrações:** `migrations/versions/000000000002_profile_tables.py` (perfil) e
  `000000000003_job_tables.py` (vagas), seguidas por
  `000000000004_application_tables.py` (candidaturas) e
  `000000000005_job_skills.py` (requisitos extraídos),
  `000000000006_job_matches.py` (resultados de matching),
  `000000000007_llm_cache.py` (cache LLM), `000000000008_pipeline_runs.py`
  (execuções), `000000000009_confirmed_resume_revision.py` (confirmação do
  currículo base), `000000000010_resume_versions.py` (versões) e
  `000000000011_interviews.py` (entrevistas).
  Cada revisão tem `upgrade` e `downgrade`.

## Diagrama

```mermaid
erDiagram
    pipeline_runs {
        uuid run_id PK
        varchar status
        timestamptz started_at
        timestamptz finished_at
        jsonb params
        jsonb counters
        jsonb errors
        jsonb state_snapshot
    }
    candidates ||--o| candidate_preferences : "1:1 preferências"
    candidates ||--o{ candidate_skills : "declara"
    candidates ||--o{ candidate_experiences : "possui"
    skills ||--o{ candidate_skills : "classifica"
    import_batches ||--o{ jobs : "origina"
    jobs |o--o{ jobs : "referência de duplicatas confirmadas"
    candidates ||--o{ applications : "possui"
    jobs ||--o{ applications : "recebe"
    jobs ||--o{ job_skills : "requer"
    skills ||--o{ job_skills : "identifica"
    candidates ||--o{ job_matches : "recebe avaliação"
    jobs ||--o{ job_matches : "é avaliada"
    applications ||--o{ application_status_history : "registra"
    applications ||--o{ interviews : "agenda"
    candidates ||--o{ resume_versions : "preserva"
    jobs |o--o{ resume_versions : "contextualiza"
    resume_versions |o--o{ resume_versions : "precede"

    resume_versions {
        uuid id PK
        uuid candidate_id FK
        uuid job_id FK
        uuid parent_version_id FK
        varchar source_revision
        text content
        jsonb suggestions
        jsonb diff
        varchar status
        timestamptz created_at
        timestamptz decided_at
    }

    candidates {
        uuid id PK
        varchar name
        varchar email "único (lower), opcional"
        text resume_text
        varchar confirmed_resume_revision
        varchar headline
        jsonb education
        jsonb languages
        timestamptz created_at
        timestamptz updated_at
    }

    candidate_preferences {
        uuid id PK
        uuid candidate_id FK "único, 1:1"
        jsonb desired_titles
        jsonb locations
        jsonb work_modes
        jsonb seniority_levels
        numeric min_salary "opcional, sem moeda"
        jsonb knockout_rules
        timestamptz created_at
        timestamptz updated_at
    }

    skills {
        uuid id PK
        varchar canonical_name "único"
        varchar category "texto livre"
        jsonb aliases
    }

    candidate_skills {
        uuid id PK
        uuid candidate_id FK
        uuid skill_id FK
        varchar level "NULL = desconhecido"
        integer years ">= 0 ou NULL"
        text evidence_note
        timestamptz created_at
    }

    candidate_experiences {
        uuid id PK
        uuid candidate_id FK
        varchar company
        varchar role
        date start_date
        date end_date "NULL = atual"
        text description
        jsonb skills_used
        integer years ">= 0 ou NULL"
        timestamptz created_at
        timestamptz updated_at
    }

    import_batches {
        uuid id PK
        varchar source
        varchar kind "csv/manual/api"
        varchar filename
        timestamptz started_at
        timestamptz finished_at "NULL = em andamento"
        integer total_rows
        integer inserted
        integer duplicates
        integer rejected
        jsonb errors
    }

    jobs {
        uuid id PK
        varchar title
        varchar company
        text description
        varchar location
        varchar work_mode
        varchar seniority
        varchar employment_type
        numeric salary_min
        numeric salary_max
        varchar currency "ISO 4217"
        varchar source
        varchar external_id "opcional"
        text url
        text canonical_url
        varchar fingerprint "SHA-256"
        timestamptz posted_at
        timestamptz collected_at
        uuid import_batch_id FK "opcional"
        boolean is_archived
        uuid duplicate_of_job_id FK "opcional"
        timestamptz created_at
        timestamptz updated_at
    }

    job_skills {
        uuid id PK
        uuid job_id FK
        uuid skill_id FK
        varchar requirement_type "obrigatorio ou desejavel"
        float weight "opcional"
        float confidence "0 a 1"
        text evidence_snippet "trecho literal"
        varchar extraction_method
    }

    job_matches {
        uuid id PK
        uuid candidate_id FK
        uuid job_id FK
        varchar scoring_version
        numeric deterministic_score
        numeric semantic_score
        numeric match_score
        jsonb knockout_flags
        jsonb analysis
        jsonb llm_analysis
        timestamptz created_at
        timestamptz updated_at
    }

    llm_cache {
        uuid id PK
        varchar cache_key UK
        varchar provider
        varchar model
        varchar prompt_version
        jsonb response
        integer tokens_in
        integer tokens_out
        numeric cost_estimate
        integer latency_ms
        timestamptz created_at
    }

    applications {
        uuid id PK
        uuid candidate_id FK
        uuid job_id FK
        varchar status "default salva"
        timestamptz applied_at "opcional"
        text notes "opcional"
        timestamptz created_at
        timestamptz updated_at
    }

    application_status_history {
        uuid id PK
        uuid application_id FK
        varchar from_status "opcional no registro inicial"
        varchar to_status
        timestamptz changed_at
        text note "opcional"
    }

    interviews {
        uuid id PK
        uuid application_id FK
        timestamptz scheduled_at
        varchar type
        text notes "opcional"
        text outcome "opcional"
    }
```

## Tabelas

### `candidates`

Perfil principal; no MVP é single-user, mas o esquema já é multiusuário.

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK, gerada na aplicação (`uuid4`) |
| `name` | `varchar(200)` | obrigatório |
| `email` | `varchar(320)` | opcional; normalizado (trim + minúsculas) antes de gravar |
| `resume_text` | `text` | obrigatório |
| `confirmed_resume_revision` | `varchar(64)` | SHA-256 hexadecimal da revisão confirmada. `NULL` até a confirmação |
| `headline` | `varchar(200)` | opcional |
| `education` | `jsonb` | obrigatório, default `[]` |
| `languages` | `jsonb` | obrigatório, default `[]` |
| `created_at`, `updated_at` | `timestamptz` | obrigatórios, default `now()` |

**Por que o e-mail é único sem CITEXT:** a aplicação normaliza para minúsculas
(`@validates`) e o banco garante a unicidade pelo índice funcional
`uq_candidates_email_lower` em `lower(email)`. `Joao@email.com` e
`joao@email.com` colidem. `NULL` é permitido e pode repetir.

A revisão vincula a confirmação ao candidato, ao texto armazenado e à versão
da conversão. O serviço invalida a confirmação ao editar o texto. A edição e
a confirmação adquirem o bloqueio da mesma linha para manter a decisão
consistente em requisições concorrentes. O downgrade de `000000000009` remove
o registro de confirmação e preserva `resume_text`.

### `candidate_preferences` (1:1)

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK |
| `candidate_id` | `UUID` | FK → `candidates.id`, `ON DELETE CASCADE`, **único** |
| `desired_titles` | `jsonb` | lista, default `[]` |
| `locations` | `jsonb` | lista, default `[]` |
| `work_modes` | `jsonb` | lista, default `[]` |
| `seniority_levels` | `jsonb` | lista, default `[]` |
| `min_salary` | `numeric(12,2)` | opcional; **sem coluna de moeda** nesta fase |
| `knockout_rules` | `jsonb` | default `{}` |
| `created_at`, `updated_at` | `timestamptz` | default `now()` |

### `skills`

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK |
| `canonical_name` | `varchar(200)` | obrigatório, **único** |
| `category` | `varchar(100)` | opcional; texto livre até a taxonomia da F2-T01 |
| `aliases` | `jsonb` | lista PT/EN, default `[]` |

### `candidate_skills`

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK |
| `candidate_id` | `UUID` | FK → `candidates.id`, `ON DELETE CASCADE` |
| `skill_id` | `UUID` | FK → `skills.id`, `ON DELETE CASCADE` |
| `level` | `varchar(20)` | opcional (`NULL` = desconhecido); CHECK: `iniciante`, `intermediário`, `avançado` |
| `years` | `integer` | opcional; CHECK `years >= 0` (anos usando a habilidade) |
| `evidence_note` | `text` | opcional |
| `created_at` | `timestamptz` | default `now()` |

**Único:** `(candidate_id, skill_id)` — o mesmo candidato não repete a skill.
**Semântica do NULL:** nível desconhecido/não informado — **nunca** significa
"não possui a habilidade".

### `candidate_experiences`

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK |
| `candidate_id` | `UUID` | FK → `candidates.id`, `ON DELETE CASCADE` |
| `company` | `varchar(200)` | obrigatório |
| `role` | `varchar(200)` | obrigatório |
| `start_date` | `date` | obrigatório |
| `end_date` | `date` | opcional (`NULL` = vínculo atual); CHECK `end_date >= start_date` quando informada |
| `description` | `text` | opcional |
| `skills_used` | `jsonb` | lista, default `[]` |
| `years` | `integer` | opcional; CHECK `years >= 0` (anos naquela função) |
| `created_at`, `updated_at` | `timestamptz` | default `now()` |

### `import_batches`

Lote de importação (CSV, manual ou API). Um lote pode falhar por linha sem
abortar o restante; os erros ficam no JSONB `errors`.

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK |
| `source` | `varchar(100)` | obrigatório |
| `kind` | `varchar(20)` | obrigatório; CHECK: `csv`, `manual`, `api` |
| `filename` | `varchar(255)` | opcional |
| `started_at` | `timestamptz` | default `now()` |
| `finished_at` | `timestamptz` | opcional (`NULL` = em andamento); CHECK `finished_at >= started_at` |
| `total_rows`, `inserted`, `duplicates`, `rejected` | `integer` | default `0`; CHECK `>= 0` |
| `errors` | `jsonb` | lista por linha, default `[]` |

**Semântica:** apagar o lote **não** apaga as vagas; `jobs.import_batch_id`
passa a `NULL` (`ON DELETE SET NULL`).

### `jobs`

Vaga já normalizada. `url`, `canonical_url` e `fingerprint` são obrigatórios:
a vaga só é gravada depois da normalização (F1-T04/T05).

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK |
| `title` | `varchar(300)` | obrigatório |
| `company` | `varchar(200)` | obrigatório |
| `description` | `text` | opcional |
| `location` | `varchar(200)` | opcional |
| `work_mode` | `varchar(20)` | NOT NULL, default `desconhecido`; CHECK: `remoto`, `híbrido`, `presencial`, `desconhecido` |
| `seniority` | `varchar(20)` | NOT NULL, default `desconhecido`; CHECK: `estágio`, `júnior`, `pleno`, `sênior`, `especialista`, `desconhecido` |
| `employment_type` | `varchar(100)` | opcional (texto livre: CLT, PJ, etc.) |
| `salary_min`, `salary_max` | `numeric(12,2)` | opcionais; CHECK `>= 0` e `max >= min` |
| `currency` | `varchar(3)` | opcional (ISO 4217); sem conversão nesta fase |
| `source` | `varchar(100)` | obrigatório (ex.: `manual`, nome do portal) |
| `external_id` | `varchar(200)` | opcional; único **por fonte** quando presente |
| `url` | `text` | obrigatório |
| `canonical_url` | `text` | obrigatório; normalizada, sem parâmetros de rastreamento |
| `fingerprint` | `varchar(64)` | obrigatório; SHA-256 de empresa + título + localização normalizados |
| `posted_at` | `timestamptz` | opcional (data de publicação) |
| `collected_at` | `timestamptz` | default `now()` |
| `import_batch_id` | `UUID` | FK → `import_batches.id`, `ON DELETE SET NULL` |
| `is_archived` | `boolean` | default `false` |
| `duplicate_of_job_id` | `UUID` | FK → `jobs.id`, `ON DELETE SET NULL`; CHECK `<> id` |
| `created_at`, `updated_at` | `timestamptz` | default `now()` |

**Deduplicação (camadas 1–3, detalhe na F1-T07):** o índice único parcial
`(source, external_id)` cobre a duplicata certa; `fingerprint` e `canonical_url`
têm índices próprios para as camadas seguintes. Duplicata provável **sinaliza**,
nunca apaga: `duplicate_of_job_id` só é preenchido quando o usuário confirma.
A similaridade de título na mesma empresa (camada 4) é calculada durante a
revisão. Arquivar a vaga só altera `is_archived` e preserva suas candidaturas.

### `applications`

Uma candidatura por par candidato/vaga. O candidato é dono da candidatura, e
excluir o perfil remove a candidatura e seu histórico. Uma vaga com candidatura
pode ser arquivada. A exclusão física é bloqueada para preservar a referência.

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK |
| `candidate_id` | `UUID` | FK → `candidates.id`, obrigatória, `ON DELETE CASCADE` |
| `job_id` | `UUID` | FK → `jobs.id`, obrigatória, `ON DELETE RESTRICT` |
| `status` | `varchar(20)` | obrigatório, default `salva` |
| `applied_at` | `timestamptz` | opcional |
| `notes` | `text` | opcional |
| `created_at`, `updated_at` | `timestamptz` | default `now()` |

Os status aceitos são `salva`, `planejada`, `aplicada`, `entrevista`, `oferta`,
`rejeitada` e `encerrada`. O serviço aplica as
[regras de transição](api.md#candidaturas). Ao entrar em `aplicada`,
`applied_at` recebe a mesma data e hora do evento correspondente no histórico.

### `application_status_history`

Registra o status anterior e o novo status. O histórico acompanha a candidatura
inclusive na exclusão em cascata.
O serviço grava a candidatura e seu primeiro evento na mesma transação,
inclusive pelo atalho de salvar uma vaga. Cada transição atualiza o status e
insere um evento na mesma transação. Editar apenas as observações da
candidatura preserva o histórico.

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK |
| `application_id` | `UUID` | FK → `applications.id`, obrigatória, `ON DELETE CASCADE` |
| `from_status` | `varchar(20)` | status válido ou `NULL` para o registro inicial |
| `to_status` | `varchar(20)` | status válido, obrigatório |
| `changed_at` | `timestamptz` | default `now()` |
| `note` | `text` | opcional |

## Constraints nomeadas

| Nome | Tabela | Regra |
|------|--------|-------|
| `uq_candidates_email_lower` | `candidates` | índice único em `lower(email)` |
| `uq_candidate_preferences_candidate_id` | `candidate_preferences` | 1:1 com candidato |
| `uq_skills_canonical_name` | `skills` | nome canônico único |
| `uq_candidate_skills_candidate_skill` | `candidate_skills` | par candidato/skill único |
| `ck_candidate_skills_level` | `candidate_skills` | valores de nível permitidos |
| `ck_candidate_skills_years_non_negative` | `candidate_skills` | `years >= 0` |
| `ck_candidate_experiences_date_range` | `candidate_experiences` | `end_date` não anterior ao início |
| `ck_candidate_experiences_years_non_negative` | `candidate_experiences` | `years >= 0` |
| `uq_jobs_source_external_id` | `jobs` | índice único **parcial** em `(source, external_id) WHERE external_id IS NOT NULL` |
| `ix_jobs_fingerprint` | `jobs` | índice para a camada 3 da dedup |
| `ix_jobs_canonical_url` | `jobs` | índice para a camada 2 da dedup |
| `ck_jobs_work_mode` | `jobs` | valores de modalidade permitidos |
| `ck_jobs_seniority` | `jobs` | valores de senioridade permitidos |
| `ck_jobs_salary_non_negative` | `jobs` | `salary_min`/`salary_max >= 0` |
| `ck_jobs_salary_range` | `jobs` | `salary_max >= salary_min` quando ambos existem |
| `ck_jobs_duplicate_not_self` | `jobs` | a vaga não aponta para si como duplicata |
| `ck_import_batches_kind` | `import_batches` | `csv`, `manual` ou `api` |
| `ck_import_batches_counters_non_negative` | `import_batches` | contadores `>= 0` |
| `ck_import_batches_finished_after_started` | `import_batches` | `finished_at >= started_at` quando informado |
| `uq_applications_candidate_job` | `applications` | par candidato/vaga único |
| `ck_applications_status` | `applications` | status atual permitido |
| `ix_applications_job_id` | `applications` | busca de candidaturas por vaga |
| `ck_application_status_history_from_status` | `application_status_history` | status anterior permitido, aceita `NULL` |
| `ck_application_status_history_to_status` | `application_status_history` | novo status permitido |
| `ix_application_status_history_application_changed` | `application_status_history` | busca do histórico por candidatura e data |
| `uq_llm_cache_key` | `llm_cache` | hash da entrada e do provedor único |
| `ck_llm_cache_nonnegative_metrics` | `llm_cache` | métricas conhecidas maiores ou iguais a zero |
| `ck_llm_cache_response_object` | `llm_cache` | resposta armazenada como objeto JSON |

## Testes do esquema

`tests/db/test_profile_constraints.py` valida, contra PostgreSQL real:

- normalização e unicidade case-insensitive do e-mail; `NULL` repetível;
- unicidade 1:1, nome canônico e par candidato/skill;
- FKs e `ON DELETE CASCADE` (dependentes removidos, catálogo preservado);
- CHECKs de nível (incluindo `NULL`), intervalo de datas e anos negativos;
- `Numeric(12,2)` preservando duas casas.

`tests/db/test_job_constraints.py` cobre as tabelas de vagas (F1-T03):

- único parcial `(source, external_id)`: repetido com ID falha; vários `NULL` e
  mesmo ID em fontes diferentes são aceitos;
- defaults `desconhecido` para modalidade/senioridade e CHECKs de enum;
- salários negativos e faixa invertida;
- auto-duplicata, FK de lote inexistente e `SET NULL` ao apagar lote/vaga
  original;
- contadores negativos e `finished_at` anterior a `started_at`;
- presença dos índices de `fingerprint` e `canonical_url`.

`tests/db/test_application_constraints.py` cobre o estado inicial, a unicidade
por par candidato/vaga, as referências obrigatórias, os valores de status,
a exclusão em cascata e a proteção das vagas vinculadas.
O downgrade da revisão `000000000004` remove as duas tabelas de candidatura
e seus dados. O ciclo de migração em banco isolado preservou os registros
preexistentes de perfil e vagas.

O banco de teste é isolado (`jobpilot_test`), criado pela fixture a partir de
`TEST_DATABASE_URL` (default derivado de `DATABASE_URL`), com
`alembic upgrade head` na sessão. A fixture **aborta** se o alvo não terminar
em `_test` ou for igual ao banco de desenvolvimento.

## Requisitos extraídos (`job_skills`, F2-T02)

Cada par `(job_id, skill_id)` é único. Apagar uma vaga remove seus requisitos
em cascata. A referência ao catálogo `skills` impede a exclusão de uma
habilidade ainda usada por uma vaga. `skill_id` tem índice próprio.

A extração grava `extraction_method = deterministico`, tipo obrigatório ou
desejável, confiança entre 0 e 1 e um trecho literal da descrição. O peso
fica nulo até a etapa de score. Cadastro e importação gravam a extração na
transação da vaga. O serviço `JobService.refresh_requirements(job_id)`
reprocessa uma vaga existente e substitui o conjunto anterior sob bloqueio
da vaga. O downgrade remove `job_skills` e preserva vagas e catálogo.

## Resultados de matching (`job_matches`, F2-T05)

O trio `(candidate_id, job_id, scoring_version)` é único. O recálculo usa
upsert e atualiza o snapshot da mesma versão. O índice de ranking começa
por candidato e versão e inclui `match_score`. A exclusão de candidato
ou vaga remove os resultados associados em cascata.

Os scores usam `NUMERIC` e aceitam valores de 0 a 1 ou nulo. Nesta etapa
`match_score` recebe o valor de `deterministic_score`. As colunas
`semantic_score` e `llm_analysis` aceitam nulo. O JSONB `analysis` contém
os requisitos e as evidências da avaliação, e `knockout_flags` guarda as
causas de exclusão. O downgrade remove só a tabela de resultados.
[Rotas de matching](api.md#matching)

Na F3-T05, o serviço de análise grava um objeto com `prompt_version` e
`analysis` no campo `llm_analysis`. A atualização confere o snapshot de
matching e a descrição da vaga. Um recálculo que modifica as evidências
limpa a análise LLM anterior. A gravação mantém os scores existentes.
[Serviço de análise de vaga](llm-strategy.md#serviço-de-análise-de-vaga)

## Cache de análises LLM (`llm_cache`, F3-T04)

O cache é indexado por conteúdo. `cache_key` é um SHA-256 hexadecimal da
entrada efetiva, do provedor, do modelo e da versão do prompt. `response`
contém a análise validada. `tokens_in`, `tokens_out` e `cost_estimate`
aceitam `NULL` quando a métrica é desconhecida. `latency_ms` registra a
duração em milissegundos da geração que produziu a análise.

O downgrade da revisão `000000000007` remove a tabela e seus resultados
reutilizáveis. O ciclo da migração preserva o perfil e as tabelas de
matching. [Estratégia de cache](llm-strategy.md#cache-e-métricas)

## Execuções do pipeline (`pipeline_runs`, F4-T05)

O chamador fornece a chave primária `run_id`. A linha registra os instantes
de início e término em UTC, os parâmetros que identificam a entrada e o último
estado confirmado. Os contadores medem vagas por etapa. Os erros por vaga
incluem UUID, etapa, tipo e tentativas. Um erro do lote inclui etapa e tipo.
O downgrade de `000000000008` remove os snapshots de execução e preserva os
lotes, vagas e resultados de matching. [Estados e retomada](pipeline.md#persistência-e-retomada)

## Versões de currículo (`resume_versions`, F5-T04)

| Coluna | Tipo | Regras |
|--------|------|--------|
| `id` | `UUID` | PK gerada na aplicação |
| `candidate_id` | `UUID` | Obrigatório, FK para `candidates.id` com `ON DELETE CASCADE` |
| `job_id` | `UUID` | Opcional, FK para `jobs.id` com `ON DELETE SET NULL` |
| `parent_version_id` | `UUID` | Opcional, FK composta com `candidate_id` para uma versão do mesmo candidato |
| `source_revision` | `varchar(64)` | Identificador da revisão confirmada que originou a versão |
| `content` | `text` | Conteúdo materializado ao criar o rascunho |
| `suggestions` | `jsonb` | Lista de operações selecionadas com a evidência original |
| `diff` | `jsonb` | Linhas do diff unificado calculado contra a versão pai ou o currículo base |
| `status` | `varchar(20)` | `rascunho` por padrão. A decisão explícita grava `aprovada` ou `rejeitada` |
| `created_at`, `decided_at` | `timestamptz` | Criação com `now()` do banco. A decisão grava `decided_at` em UTC |

A chave única `(candidate_id, id)` permite que a FK composta preserve a
linhagem dentro do perfil. As constraints de status e decisão exigem
`decided_at` somente nos estados finais. A API bloqueia a linha ao decidir
para que duas decisões concorrentes não sobrescrevam o resultado.

Conteúdo, evidências e diff são registrados na criação do rascunho. Uma
versão posterior recebe sua própria linha. O downgrade de `000000000010`
remove a tabela de versões e preserva os perfis e o currículo base.
[Contrato HTTP](api.md#versões-de-currículo)

## Entrevistas (`interviews`, F6-T05)

| Coluna | Tipo | Regra |
|---|---|---|
| `id` | `UUID` | Chave primária gerada na aplicação. |
| `application_id` | `UUID` | FK obrigatória para `applications.id` com `ON DELETE CASCADE`. |
| `scheduled_at` | `timestamptz` | Instante obrigatório informado com fuso na API. |
| `type` | `varchar(100)` | Tipo informado pelo usuário. A constraint `ck_interviews_type` recusa texto vazio. |
| `notes`, `outcome` | `text` | Observações e resultado opcionais. |

O índice `ix_interviews_application_schedule` cobre a consulta por
candidatura em ordem de horário e ID. O downgrade da revisão
`000000000011` remove a tabela de entrevistas e preserva as candidaturas.
[Contrato HTTP](api.md#entrevistas)

## Quota de fontes externas

A revisão `000000000012` cria `source_quotas`. Cada fornecedor tem um registro com `id` UUID, `source` único, `attempts` (array de instantes com fuso) e `retry_after` (instante opcional com fuso). A reserva bloqueia a linha, descarta horários fora da janela ao gravar uma tentativa e confirma a transação antes do HTTP. Os processos da instalação compartilham o mesmo orçamento após reinícios. O downgrade remove a tabela e seu histórico de quota. [Decisão](adr/0014-quota-das-fontes.md)

O adaptador Jooble reutiliza `source_quotas` por país e resumo SHA-256 da chave regional. O PostgreSQL armazena o identificador de orçamento, os horários das tentativas e o fim da espera. A Jooble conta as tentativas desde a meia-noite UTC, enquanto a Remotive usa uma janela móvel de 24 horas. [Políticas de acesso](privacy-and-sources.md)

## Pendência registrada

O `PLANO.md` §5.1 previa `years` em `candidate_skills`; a decisão de
2026-11-16 também alocou `years` em `candidate_experiences` (anos na função).
As duas colunas existem com o mesmo CHECK, mas a duplicidade semântica deve
ser confirmada com o JP. O vínculo de habilidade usa `candidate_skills.years`
e a experiência usa `candidate_experiences.years`.
