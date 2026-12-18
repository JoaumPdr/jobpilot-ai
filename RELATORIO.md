# JobPilot AI — Relatório Técnico

> Diário técnico por fase. Nota curta ao fechar cada tarefa; seção completa ao fechar cada fase.

---

## Fase 0 — Fundação

### F0-T01 — Criar repositório e estrutura de docs (2026-11-10)
- **O que foi feito:** Inicializado repositório Git local, criado `.gitignore`, `LICENSE`, `.github/PULL_REQUEST_TEMPLATE.md`, `README.md`, `.env.example`, `design.md`. Docs do pacote já presentes em `docs/`.
- **Decisões e motivos:** Repositório sugerido `JoaumPdr/jobpilot-ai` (privado). Branch padrão `main`. Estrutura de branches: `main` → `develop` → `phase/00-fundacao`.
- **Problemas encontrados e soluções:** GitHub CLI não disponível localmente; usará MCP do GitHub no VS Code ou git local para criar o remoto.
- **Testes adicionados / cobertura:** N/A (fase de fundação).
- **Pendências / dívida técnica:** Criar repositório remoto no GitHub, configurar `origin`, enviar branches, configurar proteções, milestones e labels.

### F0-T02 — Ambiente Python com uv (2026-11-13)
- **O que foi feito:** Inicializado projeto com `uv init --python 3.12`, adicionadas dependências de desenvolvimento (`pytest`, `ruff`, `pre-commit`), criado `.python-version`, `.pre-commit-config.yaml` com hooks do Ruff, teste de sanidade em `tests/test_sanity.py`, ADR 0008 registrado em `docs/adr/0008-gerenciamento-com-uv.md`, `uv.lock` gerado e versionado.
- **Decisões e motivos:** `uv` escolhido por performance superior, lock file nativo, suporte a grupos de dependências (dev/prod) e integração com CI via `uv sync --locked`.
- **Problemas encontrados e soluções:** Nenhum. `uv sync`, `uv run pytest` e `uv run ruff check` funcionam corretamente.
- **Testes adicionados / cobertura:** 1 teste trivial (`test_sanity.py`) passando; lint limpo.
- **Pendências / dívida técnica:** Nenhuma para esta tarefa.

### F0-T03 — Docker Compose PostgreSQL e configuração tipada (2026-11-13)
- **O que foi feito:** Criado `docker-compose.yml` com PostgreSQL 16-alpine, healthcheck, volume persistente e porta 5432. Criado `app/core/config.py` com `Settings` usando `pydantic-settings` (BaseSettings) para configuração tipada e validada. Adicionadas dependências de produção `pydantic-settings` e `psycopg[binary]`. `.env.example` já continha `DATABASE_URL` correta.
- **Decisões e motivos:** PostgreSQL 16 como base; `pydantic-settings` para validação automática e tipagem; `psycopg[binary]` como driver assíncrono moderno.
- **Problemas encontrados e soluções:** Docker daemon inicialmente não disponível; depois que ficou disponível, a porta 5432 estava ocupada pelo `com.docker.backend.exe` (Docker Desktop). Solução: mapear `5433:5432` no docker-compose.yml e atualizar `DATABASE_URL` no `.env.example` e `alembic.ini`. psycopg v3 não aceita prefixo `postgresql+psycopg://` (formato SQLAlchemy); solução: função `_psycopg_url()` converte para `postgresql://` antes de conectar. Config falha com erro claro (`ValidationError: database_url Field required`) quando `.env` ausente.
- **Testes adicionados / cobertura:** Testes manuais de carregamento de config, validação de erro, conexão com banco real via psycopg, `alembic upgrade head` e `downgrade -1` contra banco real, endpoint `/health` retornando `database.status = healthy`. Lint limpo.
- **Pendências / dívida técnica:** Nenhuma para esta tarefa. Todas as verificações com banco real foram concluídas com sucesso.

### F0-T04 — Esqueleto FastAPI: /health, logging estruturado, tratamento de erros (2026-11-13)
- **O que foi feito:** Criado `app/main.py` com instância FastAPI, middleware de `request_id` (injetado via `contextvars` do structlog e retornado no cabeçalho `X-Request-ID`), handler global de exceções com formato JSON padronizado, e eventos de startup/shutdown com logging. Criado `app/api/routes/health.py` com rota `GET /health` que retorna status da aplicação e verifica conexão com o banco via psycopg. Criado `app/core/logging.py` com configuração structlog (JSON, timestamp, nível, stack trace). Criado `app/__init__.py`, `app/api/__init__.py`, `app/api/routes/__init__.py`. Testes de API em `tests/api/test_health.py` (3 testes: status 200, schema da resposta, cabeçalho X-Request-ID).
- **Decisões e motivos:** FastAPI escolhido por ser leve e assíncrono; structlog para logs estruturados JSON; psycopg diretamente para verificação de banco (SQLAlchemy vem na F0-T05); `/health` sempre retorna 200 com status `healthy` ou `degradado` do banco, nunca 500 por falha de conexão.
- **Problemas encontrados e soluções:** Módulo `app` não encontrado pelo pytest inicialmente — resolvido criando `app/__init__.py` e configurando `pythonpath = ["."]` no `pyproject.toml`.
- **Testes adicionados / cobertura:** 3 testes de API em `tests/api/test_health.py`; total de 4 testes passando (incluindo `test_sanity.py`); lint limpo.
- **Pendências / dívida técnica:** Docker daemon não disponível no ambiente para teste de integração com banco real; testado com `docker compose config` para validar sintaxe.

### F0-T05 — SQLAlchemy + Alembic com UUID e migração inicial (2026-11-13)
- **O que foi feito:** Criado `app/models/base.py` com Base declarativa SQLAlchemy (id UUID, `__tablename__` automático em snake_case), `app/core/database.py` com engine, SessionLocal e dependency `get_db()`, inicializado Alembic (`alembic.ini` com DATABASE_URL, `migrations/env.py` importando `Base.metadata`), migração inicial `000000000001` criada, ADR 0010 registrado em `docs/adr/0010-tipo-de-id-uuid.md`. Adicionadas dependências de produção `sqlalchemy` e `alembic`.
- **Decisões e motivos:** UUID escolhido como tipo de chave primária (segurança contra enumeração, fusão de dados facilitada). SQLAlchemy 2.x com estilo DeclarativeBase e `mapped_column`. Alembic para migrações versionadas.
- **Problemas encontrados e soluções:** `alembic revision --autogenerate` falhou por tentar conectar ao banco (Docker não disponível). Solução: criada migração inicial manualmente vazia; `alembic history` confirma que a migração é reconhecida.
- **Testes adicionados / cobertura:** Nenhum teste novo (banco não disponível para teste de integração). Lint limpo, testes existentes (4) continuam passando.
- **Pendências / dívida técnica:** Teste de integração com `upgrade`/`downgrade` contra banco real depende do Docker daemon estar disponível.

### F0-T06 — CI no GitHub Actions com uv (2026-11-14)
- **O que foi feito:** Criado `.github/workflows/ci.yml` com workflow disparado em push/PR para branches `main`, `develop` e `phase/*`. O CI: instala `uv` via `astral-sh/setup-uv@v3`, sincroniza dependências com `uv sync --locked` (falha se lock desatualizado), roda `ruff check`, executa `pytest` com serviço PostgreSQL 16 em container (porta 5433), e testa migração Alembic (`upgrade head` + `downgrade -1` + `upgrade head`).
- **Decisões e motivos:** Seguir o padrão definido no `GUIA_DOCS_E_GIT.md` seção B.8; usar porta 5433 no service container devido a conflito com Docker Desktop backend na porta 5432 do host.
- **Problemas encontrados e soluções:** Nenhum. YAML validado localmente; testes e lint passando.
- **Testes adicionados / cobertura:** Nenhum teste novo (CI testa testes existentes). Lint limpo, 4 testes passando.
- **Pendências / dívida técnica:** CI não foi executado no GitHub ainda (primeira execução será no próximo push/PR).

### F0-T07 — Docs-base: ADRs, privacy-and-sources, README (2026-11-14)
- **O que foi feito:** Criados ADRs 0001 (monólito modular), 0002 (FastAPI+SQLAlchemy+Alembic+Pydantic), 0003 (PostgreSQL), 0004 (LangGraph), 0005 (LLMProvider interface), 0006 (matching determinístico), 0007 (single-user MVP), 0009 (GitHub como remoto). Junto com 0008 (uv) e 0010 (UUID), totalizam 10 ADRs. Criado `docs/privacy-and-sources.md` com política LGPD e regras para fontes de vagas. README revisado: nome, link do repositório, badge de CI, descrição, objetivo, princípios, status, roadmap, pré-requisitos, instalação/ configuração/ execução via `uv`, testes e lint, arquitetura, estrutura de pastas, como contribuir/retomar, privacidade, licença.
- **Decisões e motivos:** Seguir o `GUIA_DOCS_E_GIT.md` seção A.1 e A.3 para garantir que todos os documentos obrigatórios existam antes do F0-GATE.
- **Problemas encontrados e soluções:** Nenhum.
- **Testes adicionados / cobertura:** Nenhum (tarefa de documentação). 4 testes existentes continuam passando; lint limpo.
- **Pendências / dívida técnica:** CHANGELOG.md será criado ao fazer a tag `fase-00` (F0-GATE).

### Correções de CI no F0-GATE (2026-11-14)
- **Sintoma:** `uv sync --locked` falhava no GitHub Actions com `Expected a Python module at: src/jobpilot_ai/__init__.py`, enquanto localmente passava.
- **Tentativas que NÃO resolveram:** `e9b5a54` removeu `[project.scripts]` (não era a causa) e `00060f2` adicionou `[tool.uv] no-build-package` (o uv ignora essa opção para o projeto raiz).
- **Causa raiz (dupla):**
  1. O `pyproject.toml` declarava `[build-system]` com `uv_build`. Quando existe build backend, o `uv` **sempre** tenta construir o projeto raiz — e o `uv_build` espera `src/jobpilot_ai/__init__.py` (ou `jobpilot_ai/`).
  2. Localmente o build passava **apenas** porque havia uma pasta `src/jobpilot_ai/` não versionada (sobra do `uv init`), inexistente no checkout do CI. Isso mascarava o erro por três execuções.
- **Solução:** removido `[build-system]` — o `uv` passa a tratar o projeto como **virtual** (não instala a si mesmo). Correto para o nosso caso, pois não distribuímos pacote/CLI: a app roda do diretório raiz via `uvicorn app.main:app`, os testes via `pythonpath = ["."]` e o Alembic via `prepend_sys_path = .`.
- **Ajuste de bônus:** `fastapi`, `structlog` e `uvicorn` estavam em `[dependency-groups] dev`, apesar de serem dependências de runtime; movidos para `[project] dependencies` (um `uv sync --no-dev` antes quebraria a app).
- **Verificação (por que agora acredito que passa):** criado um `git worktree` destacado em `HEAD` (árvore limpa, **sem** `src/`, igual ao CI) e executadas as quatro etapas do workflow: `uv sync --locked` sem etapa de build, `ruff check` limpo, `pytest` 4 passed, `alembic upgrade/downgrade/upgrade` OK. Worktree removido ao final.
- **Lição registrada:** qualquer validação "passa local / falha no CI" deve ser repetida em worktree limpo, nunca na árvore de trabalho com arquivos não versionados.
- **Inconsistência detectada na revisão do gate:** a tag `fase-00` foi criada em `3df13a3`, antes das correções de CI, ou seja, marcava um estado que falhou no CI. **Resolvido:** após o PR #4 ficar verde e ser mesclado, a tag local e remota foi apagada e recriada em `cbbeb65` (merge commit em `develop`).

### Higiene pós-gate e preparação da F1 (2026-11-14)
- **Incidente de fluxo:** o PR do fechamento da Fase 0 foi aberto contra `main` em vez de `develop`, deixando `develop` sem os commits de documentação. Correção por realinhamento: branch criada a partir de `main` e PR para `develop`, o que torna `main` ancestral de `develop` e mantém o fluxo normal nas próximas fases.
- **Skill de terceiros:** `.agents/skills/git-create-repo/` (origem `zc277584121/mygitplugin`) foi instalado por engano neste contexto — cria repositórios **públicos** por padrão e fixa outra conta do GitHub. Decisão: fica fora do versionamento (`.gitignore`) e `skills-lock.json` voltou ao estado versionado.
- **Formatação:** `ruff format --check` falhava em 11 arquivos (o hook existia no pre-commit, mas nunca rodou, e o CI só validava lint). Baseline aplicado antes de iniciar a F1 e verificação adicionada ao CI, conforme GUIA §B.8.
- **Preparação da F1-T01:** desenho das tabelas do perfil, constraints, migração, banco de teste dedicado (`jobpilot_test`) e arquivos previstos documentados no `STATUS.md`, sem escrever código.

---

## Fase 0 — Fundação (concluída)

**Gate de saída:** Todos os critérios do `PLANO.md` §11 atendidos:
- [x] Repositório GitHub privado (`JoaumPdr/jobpilot-ai`) com branches `main`, `develop`, `phase/00-fundacao`
- [x] Ambiente Python com `uv` (`pyproject.toml`, `.python-version`, `uv.lock` versionado)
- [x] Docker Compose PostgreSQL 16 funcionando (porta 5433 no host)
- [x] FastAPI `/health` respondendo 200 com verificação de banco
- [x] SQLAlchemy + Alembic com UUID, migração inicial
- [x] CI GitHub Actions com `uv sync --locked`, ruff, pytest, Alembic — verde no PR #4
- [x] ADRs 0001–0010 criados
- [x] PR `phase/00-fundacao` → `develop` mesclado com histórico (merge commit `cbbeb65`)
- [x] Tag `fase-00` publicada no remoto, apontando para `cbbeb65`

**Métricas:** 4 testes automatizados; 10 ADRs; 43 arquivos no merge da fase.

**Aprendizado principal:** validação "passa local, falha no CI" deve ser reproduzida em `git worktree` limpo — arquivos não versionados (no caso, `src/jobpilot_ai/` deixado pelo `uv init`) escondem erros de build por várias execuções.

**Próximo:** Fase 1 — criar `phase/01-nucleo-sem-ia` a partir de `develop` e iniciar F1-T01 (modelos do perfil).

---

## Fase 1 — Núcleo sem IA (concluída)

### F1-T08 — Listagem e filtros de vagas (2026-11-19)
- **O que foi feito.** `GET /jobs` com filtros combináveis e paginação. Arquivadas e duplicatas confirmadas ficam ocultas por padrão e podem ser incluídas separadamente.
- **Decisões e motivos.** A ordenação por data de cadastro e UUID desempata vagas do mesmo lote. Buscar um item adicional permite calcular `has_more` na mesma consulta da página.
- **Testes.** 23 testes de API cobrem filtros, paginação, validação e a meta de 500 ms com 10 mil vagas em PostgreSQL.
- **Continuação.** A F1-T10 acrescentou o filtro por status de candidatura sobre o modelo criado pela F1-T09.

### F1-T09 — Modelos e migração de candidaturas (2026-11-19)
- **O que foi feito.** Modelos de candidatura e histórico de status com a migração reversível `000000000004`.
- **Decisões e motivos.** A unicidade por candidato e vaga evita registros concorrentes duplicados. A exclusão de perfil remove seus históricos, e as vagas vinculadas podem ser arquivadas com o histórico preservado.
- **Testes.** 13 testes de constraints e 289 testes na suíte completa. O ciclo de migração validou a preservação de registros de perfil e vaga em PostgreSQL. A comparação do schema detectou somente duas diferenças de índices já presentes na revisão anterior.

### F1-T10 — Serviço e rotas de candidaturas (2026-11-19)

- **O que foi feito.** Rotas de criação, listagem, consulta e edição de candidaturas por candidato. O filtro por status de candidatura combina com os filtros de `GET /jobs`.
- **Decisões e motivos.** Estado e histórico são gravados na mesma transação. Um bloqueio na linha da candidatura serializa atualizações concorrentes e preserva a sequência de transições.
- **Testes.** 49 casos unitários para o grafo de estados e três testes de API. A suíte completa passou com 341 testes em PostgreSQL.

### F1-T11 — Arquivar e salvar vagas (2026-11-19)

- O arquivamento usa o campo `is_archived` e preserva as candidaturas vinculadas. A listagem continua ocultando vagas arquivadas por padrão.
- O atalho de salvar reutiliza o serviço de candidaturas, que grava o estado `salva` e a primeira entrada do histórico na mesma transação.
- Três testes de integração verificam o arquivamento, o fluxo `salva` → `planejada` → `aplicada` e a resposta para referências ausentes. A suíte completa passou com 359 testes em PostgreSQL.

### F1-T12 — Fluxo de ponta a ponta e cobertura (2026-11-19)

- Um teste com PostgreSQL verifica o fluxo pela API desde a criação do perfil até a consulta do histórico da candidatura. Reimportar o mesmo CSV produz zero vagas novas.
- O [CI da fase](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/44604854927) passou com 360 testes, 96,60% de cobertura global e 95,33% nos serviços. Os mínimos no CI são 70% e 85%, respectivamente.

### F1-T13 — Documentação da Fase 1 (2026-11-19)

- O [README](README.md#fluxo-da-fase-1) reúne um roteiro local com dados fictícios, importação e reimportação de CSV, filtros e acompanhamento de candidaturas. A [API](docs/api.md) e o [modelo de dados](docs/data-model.md) detalham o contrato e a persistência.
- O [changelog](CHANGELOG.md) registra as entregas da Fase 1. O [backlog](docs/BACKLOG.md) registra a conclusão do gate.

### F1-GATE — Validação de saída (2026-11-19)

- A [ficha do gate](docs/tasks/FASE-01/F1-GATE.md) relaciona RF-01 a RF-06 aos testes da fase, incluindo a reimportação de CSV sem novas vagas e o histórico de candidaturas.
- A revisão `8c852a7` passou localmente com 360 testes em PostgreSQL, 96,60% de cobertura em `app` e 95,33% em `app/services`. O [CI da fase](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/44608937267) também passou com Ruff, formatação e ciclo de migração Alembic.
- O [PR #26](https://github.com/JoaumPdr/jobpilot-ai/pull/26) integrou a fase em `develop` com histórico no commit `bbea363`. Depois do [CI verde em `develop`](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/44610945327), a tag anotada [`fase-01`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-01) foi publicada nesse commit.

## Fase 2 — Matching (concluída)

### F2-T01 — Taxonomia de skills (2026-11-23)

- O [catálogo TOML](data/taxonomy/skills.toml) reúne 184 habilidades em 9 categorias, com aliases em português e inglês. A consulta ignora caixa, acentos e variações de espaço, e preserva pontuação significativa em termos como `C++` e `C#`.
- O catálogo rejeita aliases ambíguos no carregamento. O relatório agrega termos desconhecidos em memória e ordena por frequência, com desempate alfabético. [Ficha da F2-T01](docs/tasks/FASE-02/F2-T01.md)
- A suíte com PostgreSQL passou com 387 testes, 27 sobre a taxonomia. Cobertura de linhas de 96,70% em `app` e 95,46% em `app/services`. Ruff e formatação passaram.

### F2-T02 — Extrator determinístico de requisitos (2026-11-23)

- O extrator classifica habilidades da taxonomia como obrigatórias ou desejáveis
  a partir de seções e gatilhos em português e inglês. Guarda a confiança da
  regra e um trecho literal da vaga. [Ficha da F2-T02](docs/tasks/FASE-02/F2-T02.md)
- A migração `000000000005` adiciona `job_skills`. Cadastro manual e importação
  persistem os requisitos na transação da vaga, e o serviço permite reprocessar
  vagas anteriores. [Modelo de dados](docs/data-model.md#requisitos-extraídos-job_skills-f2-t02)
- A suíte passou com 400 testes em PostgreSQL, 13 novos. Cobertura de linhas de
  96,74% em `app` e 95,17% em `app/services`. Ruff e formatação passaram.

### F2-T03 — Filtros eliminatórios (2026-11-23)

- A avaliação devolve flags com o motivo e o valor encontrado na vaga. O
  resultado sinaliza quais vagas podem entrar na média do score. As regras
  cobrem modalidade, localização, empresas excluídas e habilidades
  obrigatórias excluídas. [Ficha da F2-T03](docs/tasks/FASE-02/F2-T03.md)
- A API valida as duas listas operacionais e preserva as demais chaves do
  JSON de preferências. A habilidade desejável fica fora da regra de
  exclusão. [Contrato de preferências](docs/api.md#preferências-11)
- Ruff e formatação passaram. A suíte com PostgreSQL passou com 420 testes,
  20 novos. Cobertura de linhas de 96,90% em `app` e 95,27% em `app/services`.

### F2-T04 — Score determinístico explicável (2026-11-24)

- A versão `deterministico-v1` calcula a média ponderada com pesos 3 e 1.
  Os eliminatórios interrompem a avaliação, e a explicação preserva as
  evidências dos requisitos atendidos, ausentes e não confirmados. [Metodologia](docs/matching-methodology.md)
- A ausência explícita contribui com fator zero. Os requisitos não
  confirmados ficam fora do numerador e do denominador. A configuração
  permite declarar relações direcionais entre habilidades. [Configuração](data/matching/scoring.toml)
- Ruff e formatação passaram. A suíte com PostgreSQL passou com 434 testes,
  14 novos. Cobertura de linhas de 97,05% em `app` e 95,35% em `app/services`.

### Manutenção do CI — Node.js 24 (2026-11-24)

- O [PR #32](https://github.com/JoaumPdr/jobpilot-ai/pull/32) atualizou
  `actions/checkout` para v7.0.1 e `astral-sh/setup-uv` para v10.4.0.
  O workflow passou na branch da fase sem o aviso de Node.js 20.
  [Execução do CI](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/45299118537)

### F2-T05 — Persistência e rotas de matching (2026-11-24)

- A migração `000000000006` cria `job_matches`, com uma linha por candidato,
  vaga e versão. O recálculo usa upsert e preserva versões anteriores.
  [Modelo de dados](docs/data-model.md)
- As rotas calculam, listam o ranking filtrável e consultam detalhes com
  evidências. O cálculo usa a descrição quando a vaga ainda não possui
  requisitos persistidos. [Contrato de matching](docs/api.md#matching)
- Ruff e formatação passaram. A suíte com PostgreSQL passou com 437 testes,
  incluindo três novos. Cobertura de linhas de 97,14% em `app` e 95,14%
  nos serviços.

### F2-T06 — Golden set e avaliação do matching (2026-11-24)

- Curadoria de 34 vagas reais do Djinni, com descrições técnicas expurgadas
  em inglês e adaptadas para português e rótulos manuais. A avaliação usa
  um perfil sintético de dados e backend. [Procedência](data/golden/README.md)
- A versão `deterministico-v1` obteve 99,24% de precisão, 67,53% de revocação
  e 86,48% de concordância ordinal. O script reproduz as métricas a partir
  do snapshot local. [Relatório gerado](docs/evaluation.md)
- Ruff e formatação passaram. A suíte com PostgreSQL passou com 440 testes,
  três novos. Cobertura de 97,14% em `app` e 95,14% nos serviços.

### F2-T07 — Decisão sobre embeddings multilíngues (2026-11-24 UTC)

- A avaliação da F2-T06 estabeleceu a linha de base determinística nas 34
  vagas. A adoção de embeddings foi adiada até que uma comparação demonstre
  ganho no ranking. [ADR 0012](docs/adr/0012-adiar-embeddings-multilingues.md)
- A suíte de partida passou com 440 testes em PostgreSQL. A entrega é documental.
  [Ficha da F2-T07](docs/tasks/FASE-02/F2-T07.md)

### F2-T08 — Documentação e relatório da fase (2026-11-24 UTC)

- Cadastro e importação extraem requisitos em PT-BR e EN. O matching avalia
  os filtros eliminatórios, persiste a versão do score com evidências e permite
  consultar o ranking e o detalhe por candidato. [Metodologia](docs/matching-methodology.md)
- O roteiro no Swagger UI liga essas etapas com dados fictícios, do cadastro da
  habilidade à consulta do ranking. [Roteiro da Fase 2](README.md#fluxo-da-fase-2)
- A avaliação local documenta 99,24% de precisão, 67,53% de revocação e 86,48%
  de concordância ordinal nas 34 vagas. Um perfil sintético e uma amostra de
  conveniência delimitam a interpretação das métricas.
  [Avaliação reproduzível](docs/evaluation.md)
- A adoção de embeddings fica condicionada a uma comparação que demonstre ganho.
  [ADR 0012](docs/adr/0012-adiar-embeddings-multilingues.md) · [Ficha da F2-T08](docs/tasks/FASE-02/F2-T08.md)

### F2-GATE — Validação de saída (2026-11-24 UTC)

- A ficha relaciona RF-07 a RF-09 aos testes de extração, score, persistência e
  filtros eliminatórios. O carregador confirmou `deterministico-v1` como
  versão ativa, e o golden set reproduziu as métricas publicadas.
  [Ficha do gate](docs/tasks/FASE-02/F2-GATE.md)
- A revisão `b1f6d28` passou com 440 testes em PostgreSQL, 97,14% de
  cobertura em `app` e 95,14% em `app/services`. Ruff, formatação e ciclo de
  migração passaram no CI da fase.
  [CI da fase](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/45313001607)
- A fase foi integrada com histórico em `develop` no commit `d30f0fc`. Após
  a aprovação do CI em `develop`, a tag anotada `fase-02` foi publicada e
  conferida no mesmo commit.
  [PR #37](https://github.com/JoaumPdr/jobpilot-ai/pull/37) · [CI em `develop`](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/45314777921) · [Tag `fase-02`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-02)

## Fase 3 — Camada LLM

### F3-T01 — Interface e configuração de provedores LLM (2026-11-25 UTC)

- O contrato `LLMProvider` recebe instruções e dados em campos separados e
  devolve texto bruto com as contagens de tokens informadas pelo provedor.
  A configuração seleciona o provedor falso ou o Ollama local.
- O adaptador Ollama limita a saída e repete apenas falhas transitórias, com
  espera crescente e limitada. As mensagens de erro preservam o código HTTP
  quando disponível e omitem o corpo da resposta. A chave configurada é
  mascarada pelo Pydantic. [API de chat do Ollama](https://docs.ollama.com/api/chat)
- A suíte com PostgreSQL passou de 440 para 461 testes, com 97,20% de
  cobertura em `app` e 95,14% em `app/services`. A validação do adaptador
  usou transporte simulado. [Ficha da F3-T01](docs/tasks/FASE-03/F3-T01.md)

### F3-T02 — Schemas de saída e prompts versionados (2026-11-25 UTC)

- A análise de vaga recebe um contrato Pydantic com UUID, requisitos, recomendação, explicação e evidências tipadas. O parser confere o UUID e registra a versão do prompt usado pela aplicação.
- O prompt `job-analysis-v1` direciona omissões e contradições para `unknown_requirements` e pede trechos literais da vaga e do perfil para sustentar as classificações. O JSON Schema anexado ao prompt é gerado pela aplicação. [Estratégia LLM](docs/llm-strategy.md)
- A suíte passou de 461 para 481 testes em PostgreSQL. A cobertura ficou em 97,25% em `app` e 95,14% em `app/services`. Os novos testes usam dados sintéticos e o provedor falso. [Ficha da F3-T02](docs/tasks/FASE-03/F3-T02.md)

### F3-T03 — Sanitização e defesa de entrada (2026-11-25 UTC)

- A descrição fica em um campo JSON da mensagem de usuário, com limite de 8.000 caracteres, normalização de quebras de linha e sinal de truncamento. O prompt `job-analysis-v2` documenta como interpretar a entrada parcial e os delimitadores.
- O perfil enviado pela preparação contém as habilidades pertinentes e ausências explícitas do matching, em nomes canônicos do catálogo local. A revisão usou dados sintéticos e um provedor falso para confirmar a separação entre a descrição, o perfil e a mensagem de sistema. [Estratégia LLM](docs/llm-strategy.md#delimitação-e-minimização-da-entrada)
- A suíte passou de 481 para 490 testes em PostgreSQL. A cobertura ficou em 97,28% em `app` e 95,34% em `app/services`. [Ficha da F3-T03](docs/tasks/FASE-03/F3-T03.md)

### F3-T04 — Cache e registro de custo (2026-11-25 UTC)

- O serviço reutiliza uma análise validada para o mesmo provedor, modelo, versão do prompt e mensagens. Um bloqueio transacional por chave evitou chamadas duplicadas no teste com duas sessões PostgreSQL. [Modelo de dados](docs/data-model.md#cache-de-análises-llm-llm_cache-f3-t04)
- Cada chamada ao provedor registra tokens, custo estimado em USD e latência. Resultados validados guardam suas métricas no cache, e falhas liberam o bloqueio para nova tentativa. [Estratégia LLM](docs/llm-strategy.md#cache-e-métricas)
- A suíte passou de 490 para 496 testes em PostgreSQL, com 97,36% de cobertura em `app` e 95,61% em `app/services`. O ciclo da migração `000000000007` passou em banco isolado. [Ficha da F3-T04](docs/tasks/FASE-03/F3-T04.md)

### F3-T05 — Serviço de análise de vaga (2026-11-25 UTC)

- O serviço confere o contrato e as evidências, move itens sem respaldo para `unknown_requirements` e gera o resumo a partir da classificação verificada. A gravação em `job_matches.llm_analysis` confere o snapshot e preserva o score determinístico.
- O prompt complementar permite uma tentativa de reparo para saída inválida ou vazia. O cache reutiliza também o resultado reparado, e a falha final fica registrada em log estruturado. [Estratégia LLM](docs/llm-strategy.md#serviço-de-análise-de-vaga)
- A suíte passou de 496 para 506 testes em PostgreSQL, com 97,47% de cobertura em `app` e 96,11% em `app/services`. A validação usou um provedor falso e dados sintéticos. [Ficha da F3-T05](docs/tasks/FASE-03/F3-T05.md)

### F3-T06 — Avaliação no golden set (2026-11-25 UTC)

- As 34 vagas foram avaliadas no Ollama local com Qwen2.5 1.5B. A revocação de afirmações de presença e ausência caiu de 71,88% para 39,38%. O score e a ordem do ranking permaneceram iguais.
- Foram 68 chamadas, com 12 saídas aceitas após reparo, 22 inválidas e tarifa total de USD 0. A latência mediana do serviço ficou em 24,23 s por vaga. [Medições por vaga](docs/evaluation.md#avaliação-com-llm)
- A grade selecionou score ≥ 0,80 e top-10 para o modo local sob demanda. O funil retém quatro das cinco vagas de alta compatibilidade e o matching determinístico segue como padrão. A suíte completa passou com 507 testes. [Ficha da F3-T06](docs/tasks/FASE-03/F3-T06.md)

### F3-T07 — Documentação e relatório da fase (2026-11-25 UTC)

- A camada LLM atende à análise estruturada do RF-10 por um serviço Python
  sob demanda. Provedor falso e Ollama local usam o mesmo contrato. O serviço
  delimita a entrada, verifica as evidências, permite um reparo e armazena a
  análise validada em cache e no snapshot de matching. [Fluxo de uso](README.md#fluxo-da-fase-3) · [Estratégia LLM](docs/llm-strategy.md)
- No golden set, o reparo recuperou a estrutura em 12 vagas. Essas análises
  ficaram sem acertos de presença ou ausência. A queda de revocação e a
  mediana de 24,23 s por vaga em CPU sustentam o matching determinístico como
  padrão e o uso local sob demanda com o funil avaliado. A tarifa de USD 0
  refere-se às chamadas dessa execução local. [Comparação e limites](docs/evaluation.md#revisão-das-evidências-e-decisão-de-uso)
- O roteiro de verificação usa o provedor falso no CI e reproduz a linha de
  base sem inferência. As evidências de saída estão na seção do `F3-GATE`.
  [Ficha da F3-T07](docs/tasks/FASE-03/F3-T07.md)

### F3-GATE — Validação de saída (2026-11-25 UTC)

- O RF-10 foi conferido pelos testes de contrato, evidências, reparo e
  persistência. A falha final deixa o matching sem a nova análise e o cache
  sem a resposta inválida. [Ficha do gate](docs/tasks/FASE-03/F3-GATE.md)
- Os registros por vaga da F3-T06 confirmam 68 chamadas, tarifa de USD 0 e
  mediana de 24,23 s no serviço local. A linha de base foi reproduzida
  offline e o matching determinístico segue como padrão. [Avaliação](docs/evaluation.md#avaliação-com-llm)
- A revisão `ac7713c` passou com 507 testes em PostgreSQL local. O CI passou
  com respostas simuladas, cobertura de 97,47% em `app` e 96,11% nos serviços,
  além de Ruff, formatação e ciclo de migração. [CI da fase](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/45537543242)
- O PR #46 integrou a Fase 3 em `develop` com histórico no commit `b7348cc`.
  Após o CI do merge, a tag anotada `fase-03` foi publicada nesse commit e
  conferida no GitHub. [PR #46](https://github.com/JoaumPdr/jobpilot-ai/pull/46) · [CI em `develop`](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/45539395837) · [Tag `fase-03`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-03)

## Fase 4 — Orquestração

### F4-T01 — Estado do pipeline e contratos dos nós (2026-11-25 UTC)

O estado identifica a execução, o candidato, o lote e as vagas que passaram
por cada etapa. A validação distingue uma etapa pendente de uma etapa concluída
com zero vagas, confere a origem dos IDs e aplica os limites do funil local
à seleção. O contrato pode ser reconstruído a partir de JSON e conserva a
ordem e a versão do matching. [Contratos dos nós](docs/pipeline.md) · [Ficha](docs/tasks/FASE-04/F4-T01.md)

### F4-T02 — Nós determinísticos (2026-11-25 UTC)

O pipeline usa os IDs gravados pelo importador, que já normaliza as vagas,
e consulta o catálogo para aplicar as confirmações de duplicidade e os
filtros. O teste com PostgreSQL cobre um lote de 54 vagas com o mesmo
fingerprint, uma duplicata confirmada e uma vaga arquivada. Também verifica
a paginação na presença de outro lote e a reimportação de um CSV já processado.
[Ficha](docs/tasks/FASE-04/F4-T02.md) · [Contratos](docs/pipeline.md)

### F4-T03 — Matching, seleção top-N e análise LLM (2026-11-25 UTC)

O pipeline usa o score determinístico e a versão do matching para encaminhar
até dez vagas ao serviço de análise. No teste com PostgreSQL, onze vagas
empataram acima do limiar. O provedor simulado recebeu as dez primeiras por
UUID e o banco registrou análise somente para elas. Os testes isolados também
conferem o limiar inclusivo de 0,80, o score nulo, o lote vazio e o modo com
LLM desativado. [Ficha](docs/tasks/FASE-04/F4-T03.md) · [Contratos](docs/pipeline.md)

### F4-T04 — Transições condicionais, retry e falha parcial

O LangGraph liga os nós de importação, normalização, deduplicação, filtragem,
matching e seleção. O caminho de análise só executa quando há vagas selecionadas.
Nos testes, um timeout transitório permitiu recuperar uma vaga e o esgotamento
das tentativas de outra ficou registrado no estado. Uma falha do provedor
preservou as análises bem-sucedidas do mesmo lote.
[Ficha](docs/tasks/FASE-04/F4-T04.md) · [Execução do grafo](docs/pipeline.md#execução-local-e-falhas-por-vaga)

### F4-T05 — Persistência e retomada da execução

Cada nó confirma seus efeitos e o snapshot do pipeline na mesma transação PostgreSQL. Uma queda simulada após o commit interno do importador deixou o banco sem lote ou vaga duplicada. A repetição com o mesmo UUID recuperou o processamento. Duas chamadas concorrentes produziram um único lote e um único matching. A suíte passou de 546 para 551 testes. [Ficha](docs/tasks/FASE-04/F4-T05.md)

### F4-T06 — Ponto de aprovação humana

O pipeline termina com uma lista ordenada de vagas para revisão. Em PostgreSQL,
duas vagas receberam recomendação e a lista de candidaturas permaneceu vazia
até o usuário salvar uma delas. Reexecutar o lote preservou a escolha. A suíte
passou de 551 para 553 testes. [Ficha](docs/tasks/FASE-04/F4-T06.md)

### F4-T07 — Rotas do pipeline

A API executa o lote recebido por multipart e permite recuperar o resultado
pelo UUID. Nos testes HTTP com PostgreSQL e provedor falso, um erro de análise
ficou restrito a uma das duas vagas. Repetir o POST recuperou o resultado
persistido e preservou o número de chamadas ao provedor. A suíte passou de
553 para 558 testes. [Ficha](docs/tasks/FASE-04/F4-T07.md) · [API](docs/api.md#pipeline)

### F4-T08 — Fechamento do MVP

Em 27 de novembro de 2026 (UTC), os dez critérios da §12 do plano foram
conferidos com evidências do repositório. A suíte passou com 558 testes em
PostgreSQL e atingiu 97,51% de cobertura na aplicação e 96,00% nos serviços.
[Checklist e evidências](docs/tasks/FASE-04/F4-T08.md#evidências-dos-dez-critérios)

No roteiro do README, o CSV gerou uma recomendação. Consultar o UUID e repetir
o envio devolveram a mesma execução. A candidatura apareceu somente após a
escolha explícita de salvar a vaga. A publicação de `v0.1.0` pertence ao
F4-GATE. [Roteiro reproduzido](README.md#executar-um-lote-pela-api)

### F4-GATE — Verificação do MVP

Na revisão `0575c39`, a suíte confirmou o fluxo do RF-11 do CSV à lista de
recomendações, a recuperação de um lote interrompido e o tratamento de falhas
por vaga. Os 558 testes passaram em PostgreSQL. A ficha reúne as evidências
do pipeline, o checklist dos dez critérios e as etapas de publicação.
[Ficha do gate](docs/tasks/FASE-04/F4-GATE.md)

A Fase 4 foi integrada em `develop` no commit `be137b1`, marcado com a tag
anotada `fase-04`. O primeiro MVP chegou a `main` em `b36000c`. Após a
aprovação do CI desse merge, a tag anotada e a release `v0.1.0` foram
publicadas em 27 de novembro de 2026 (UTC). [Integração da fase](https://github.com/JoaumPdr/jobpilot-ai/pull/56) · [Integração em main](https://github.com/JoaumPdr/jobpilot-ai/pull/57) · [Release do MVP](https://github.com/JoaumPdr/jobpilot-ai/releases/tag/v0.1.0)

## Fase 5 — Assistente de currículo

### F5-T01 — Currículo estruturado e confirmação humana

O texto base é convertido localmente em seções. Cada trecho recebe um UUID
e a posição da linha no original. A confirmação humana identifica a
revisão exibida e é invalidada quando o texto muda. Em PostgreSQL, a suíte
passou de 558 para 561 testes. O ciclo da migração preservou o texto
de um perfil existente. [Ficha](docs/tasks/FASE-05/F5-T01.md)

### F5-T02 — Sugestões com vínculo de evidência

O gerador recebe a revisão confirmada do currículo e pode priorizar
uma vaga do catálogo. Cada proposta é classificada e vinculada a uma
citação literal. O serviço rejeita respostas com evidência inválida
antes de entregar as sugestões para revisão humana. A suíte passou
de 561 para 571 testes em PostgreSQL com geração simulada.
[Ficha](docs/tasks/FASE-05/F5-T02.md)

### F5-T03 — Validador anti-invenção

A API passou a sinalizar propostas cuja redação não pode ser conferida pelo
trecho citado. A validação determinística marcou as oito propostas do
conjunto sintético, que incluiu mudanças de empresa, data, quantidade,
tecnologia, cargo e atribuição de uma ação. A suíte passou de 571 para 573
testes em PostgreSQL. [Ficha](docs/tasks/FASE-05/F5-T03.md)

### F5-T04 — Revisão e aprovação de versões

O usuário pode criar um rascunho com as operações que selecionou e revisar
seu conteúdo e diff antes de decidir. A API armazena cada versão e registra
uma decisão explícita. O teste de concorrência confirmou uma única decisão
para dois pedidos opostos. A suíte passou de 573 para 585 testes em
PostgreSQL. [Ficha](docs/tasks/FASE-05/F5-T04.md)

### F5-T05 — Exportação de versões aprovadas

O download em Markdown entrega o conteúdo armazenado da versão aprovada
mesmo depois de uma edição no currículo base. Os testes HTTP conferiram
os bytes do arquivo, o escopo por candidato e o bloqueio de rascunhos e
versões rejeitadas. A suíte passou de 585 para 588 testes em PostgreSQL.
[Contrato do download](docs/api.md#get-candidatescandidate_idresume-versionsversion_idexport)

### F5-T06 — Verificação integrada e roteiro de uso

O teste HTTP reproduz o fluxo de um perfil sintético em PostgreSQL, da
confirmação do currículo até a exportação da versão aprovada. O provedor
simulado propõe destacar a experiência com Python e inserir Kubernetes,
presente somente na vaga. A API marca a inserção para revisão e recusa
o conjunto que a inclui com `422`, sem criar uma versão.

O destaque válido produz um rascunho com diff. A exportação retorna
`409` antes da decisão e entrega o conteúdo exato em Markdown após
a aprovação explícita. O README reúne os passos no Swagger UI e o comando
para reproduzir o teste. A suíte passou com 589 testes, 97,57% de cobertura
na aplicação e 96,14% nos serviços. [Teste de integração](tests/integration/test_resume_workflow.py) · [Roteiro de uso](README.md#revisar-a-estrutura-do-currículo-base) · [Ficha](docs/tasks/FASE-05/F5-T06.md)

### F5-GATE — Validação técnica

Na revisão `8671d1d`, o fluxo valida a evidência das sugestões, bloqueia
fatos novos antes de materializar a versão e exige aprovação explícita para
exportar. A suíte local passou com 589 testes em PostgreSQL. O CI da mesma
revisão aprovou os testes, os limites de cobertura e o ciclo da migração.
[Ficha do gate](docs/tasks/FASE-05/F5-GATE.md) · [CI da fase](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46709899084)

A Fase 5 foi integrada em `develop` no merge `fefebcc`. O CI aprovou a
revisão do PR e o merge. A tag anotada `fase-05` foi publicada e seu destino
foi conferido no GitHub. [PR #65](https://github.com/JoaumPdr/jobpilot-ai/pull/65) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46714884315) · [Tag `fase-05`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-05)

## Fase 6 — Dashboard e analytics

### F6-T01 — Métricas de candidaturas (2026-12-01 UTC)

O PostgreSQL agrega os marcos do funil por candidato e a API expõe contagens
e taxas em `GET /analytics/funnel`. O histórico preserva os marcos depois de
uma mudança de status. Os testes sintéticos verificam o valor de cada
métrica, o isolamento entre perfis e o denominador vazio.
A suíte completa passou com 596 testes e cobertura de 97,61% em `app`.
[Definições](docs/analytics.md) · [Ficha](docs/tasks/FASE-06/F6-T01.md)

### F6-T02 — App Streamlit base (2026-12-01 UTC)

O painel oferece navegação entre início e conexão. A página de conexão
consulta `GET /health` por HTTP na URL definida por `JOBPILOT_API_URL`.
O AppTest verifica a indisponibilidade e a recuperação pela interface.
Uma execução local também confirmou o servidor Streamlit e o acesso à API
real pelo painel.
[Execução](README.md#painel-streamlit) · [Ficha](docs/tasks/FASE-06/F6-T02.md)

### F6-T03 — Páginas de vagas, ranking e candidaturas (2026-12-01 UTC)

O painel consulta vagas paginadas e mostra a pontuação registrada e as
evidências de requisitos atendidos, ausentes e não confirmados. A consulta
de candidaturas identifica a vaga e expõe as próximas transições da mesma
regra validada no `PATCH`. Os testes do painel exercitam os endpoints reais
no PostgreSQL de teste, inclusive a recusa após uma alteração concorrente.
[Ficha](docs/tasks/FASE-06/F6-T03.md)

### F6-T04 — Analytics no painel (2026-12-01 UTC)

A API agrupa as taxas de resposta, entrevista e oferta por fonte, cargo
e competência. A seleção por data de cadastro preserva os desfechos
posteriores das candidaturas, conforme definição aprovada pelo JP. A
demanda é apurada por data de coleta. Os gráficos e os filtros foram
validados com dados do PostgreSQL de teste.
[Definições](docs/analytics.md) · [Ficha](docs/tasks/FASE-06/F6-T04.md)

### F6-T05 — Registro e visualização de entrevistas (2026-12-01 UTC)

A migração acrescenta as entrevistas de cada candidatura. A API aceita
horários com fuso e devolve UTC. O painel permite registrar, consultar,
editar e excluir entrevistas pela API. Os testes conferiram o vínculo
no PostgreSQL, a exclusão em cascata e o ciclo de reversão da migração.
[Contrato HTTP](docs/api.md#entrevistas) · [Ficha](docs/tasks/FASE-06/F6-T05.md)

### F6-T06 — Documentação e capturas do painel (2026-12-01 UTC)

O README agora mostra Ranking, Candidaturas e Analytics com dados fictícios.
As imagens vieram do Streamlit em navegador, conectado ao FastAPI e a um
PostgreSQL temporário. O exemplo de Analytics documenta os denominadores
das taxas e mostra como interpretar grupos de tamanhos diferentes.
[Capturas](README.md#capturas-do-painel) · [Exemplo de Analytics](docs/analytics.md#como-ler-os-gráficos)

### F6-GATE — Validação técnica

A revisão `b180010` reúne as seis entregas da fase e atende ao RF-13.
Os 620 testes locais passaram em PostgreSQL. Na mesma revisão, o CI
aprovou testes, cobertura e o ciclo da migração de entrevistas. A ficha
registra as evidências e as etapas de integração em `develop`.
[Ficha do gate](docs/tasks/FASE-06/F6-GATE.md) · [CI da fase](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46744282550)

A Fase 6 foi integrada em `develop` no merge `1ca8b93`. O CI aprovou
o PR e o merge, que recebeu a tag anotada `fase-06`.
[PR #73](https://github.com/JoaumPdr/jobpilot-ai/pull/73) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46746111242) · [Tag `fase-06`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-06)

## Fase 7 — Hardening e release

### Síntese do candidato a release

A distribuição local combina FastAPI, Streamlit e PostgreSQL em Docker Compose. A primeira execução aplica o esquema, publica o painel e a API em loopback e usa configuração privada em `.env`. A senha do banco é montada como segredo. O catálogo e o histórico ficam no volume do PostgreSQL e o roteiro de recuperação usa uma cópia guardada fora dos contêineres. [Instalação](README.md#distribuição-local-com-docker-compose) · [Design da implantação](Technical_Architecture.md#implantação-da-distribuição-local) · [Backup e restauração](docs/backup-restauracao.md)

| Área | Evidência registrada |
| --- | --- |
| Segurança e privacidade | Limites no upload, verificação de origem e omissão de dados sensíveis nos diagnósticos. A revisão da F7-T01 registrou a varredura do histórico e a checagem das dependências da base examinada. [Evidências](docs/security.md) |
| Desempenho | Na F7-T03-e, com 10 mil vagas, a primeira página levou 41,88 ms e a página filtrada profunda 72,83 ms. A importação de 5 mil linhas levou 7,44 s. [Medições](docs/tasks/FASE-07/F7-T03-e.md#validação-técnica) |
| Fluxo completo | O cenário integrado segue uma vaga importada até o funil no Streamlit. Usa LLM simulado e confere a rejeição de adaptação sem evidência, a exportação aprovada e as ações explícitas da candidatura. [F7-T04](docs/tasks/FASE-07/F7-T04.md) |
| Instalação e recuperação | O pacote iniciou com volume vazio nas validações locais. A F7-T08 preservou registros após reinício e recriação e recuperou perfil, vaga, candidatura e histórico em outro projeto. [F7-T06](docs/tasks/FASE-07/F7-T06.md) · [F7-T08](docs/tasks/FASE-07/F7-T08.md) |
| Fontes de vagas | Busca real validada na Remotive. Jooble e Adzuna passaram com respostas simuladas e dependem das credenciais e condições da conta para a validação real. [Evidências de acesso](docs/tasks/FASE-07/F7-T03-e.md#evidências-de-acesso-real) |

A F7-T09 usa o README fixado em cada candidato para dois ensaios independentes de instalação em ambiente limpo. [Critérios](docs/BACKLOG.md) · [Decisão](docs/adr/0015-validacao-tecnica-independente.md)

### F7-T01 — Revisão de segurança e privacidade

As rotas CSV passaram a limitar o corpo antes de interpretar o multipart.
A API recusa origens externas e omite mensagens de exceções e URLs dos logs de acesso.
A revisão dos 93 pacotes do lock e a varredura de segredos no histórico foram concluídas.
Os 625 testes passaram em PostgreSQL. [Checklist e evidências](docs/security.md)

### F7-T02 — Desempenho

Com 10 mil vagas em PostgreSQL, a primeira página levou 108 ms e a página
filtrada com deslocamento de 9.900 levou 75 ms. A importação de 5 mil linhas
levou 3,54 s. Os dois testes do RNF-09 passaram a registrar os tempos e
a verificar o número de consultas de leitura. Os planos e os tempos de
referência sustentaram a decisão de manter os índices existentes.
[Medições e reprodução](docs/tasks/FASE-07/F7-T02.md)

### F7-T03-a — Busca transitória e quota da Remotive

A API local ganhou busca explícita na Remotive com atribuição e link original. A instalação reserva a quota no PostgreSQL antes de cada tentativa HTTP. Seis chamadas concorrentes respeitaram o limite de duas reservas no minuto. O adaptador foi validado com HTTP simulado, inclusive para anúncios parciais, erros do fornecedor e retomada após timeout. A importação estruturada foi exercitada com fontes sintéticas. [Ficha e validação](docs/tasks/FASE-07/F7-T03-a.md#execução) · [Decisão da quota](docs/adr/0014-quota-das-fontes.md)

### F7-T03-d — Consulta Remotive no painel

Em Vagas, o FastAPI informa a disponibilidade antes de o usuário enviar a busca. O painel exibe a atribuição, o link original e o resultado por fonte. Os anúncios saem da tela na interação seguinte. O teste ponta a ponta usa o Streamlit, a API e o PostgreSQL com uma resposta fictícia da Remotive. Ele verifica que a ação grava somente metadados de quota. Jooble e Adzuna aguardam as condições de uso da instalação. [Ficha da integração](docs/tasks/FASE-07/F7-T03-d.md)

### F7-T03-e — Complemento das fontes externas

A Jooble confirmou a busca pessoal, a atribuição clicável e o salvamento seletivo no ticket #2035693, de 9 de dezembro de 2026. O complemento reaproveitou os adaptadores já publicados e o catálogo PostgreSQL. A gravação exige uma escolha explícita e preserva a procedência. Matching, LLM, ranking, agrupamentos de analytics e exportação têm controles independentes. A equivalência definida pelo JP para Remotive e Adzuna orientou a preparação. A operação real depende das condições de cada fonte. [Ficha e evidências](docs/tasks/FASE-07/F7-T03-e.md) · [Matriz de permissões](docs/privacy-and-sources.md)

### F7-T04 — Cobertura e fluxo de ponta a ponta

O cenário completo acompanha a mesma vaga da importação CSV até os indicadores no painel. Ele verifica a análise simulada, a recusa de uma adaptação sem evidência, a exportação da versão aprovada, as transições de candidatura e o registro da entrevista. O PostgreSQL persiste o fluxo e o Streamlit lê as métricas pelo FastAPI. [Ficha e reprodução](docs/tasks/FASE-07/F7-T04.md)

### F7-T06 — Empacotamento de produção local

O Compose passou a coordenar PostgreSQL, migrações, FastAPI e Streamlit com uma imagem única da aplicação e um volume próprio da distribuição. A instalação de teste partiu de um banco vazio e o painel exibiu no navegador a vaga fictícia criada pela API. O teste de falha confirmou que a migração impede a inicialização da API e do painel quando a senha do banco é inválida. [Execução local](README.md#distribuição-local-com-docker-compose) · [Evidências](docs/tasks/FASE-07/F7-T06.md#validação-local)

### F7-T07 — Configuração inicial segura

O Compose monta a senha do PostgreSQL como segredo e entrega à API as variáveis dos recursos disponíveis. A primeira execução passou com volume vazio e IA desativada. A verificação de saúde também aceitou uma senha fictícia com espaços após a correção da codificação da URL. Os diagnósticos identificaram as variáveis com problema sem expor seus valores. [Configuração local](README.md#distribuição-local-com-docker-compose) · [Evidências](docs/tasks/FASE-07/F7-T07.md#validação-local)

### F7-T08 — Persistência, backup e restauração

Os registros fictícios permaneceram consultáveis após reiniciar e recriar os contêineres sobre o mesmo volume. Uma cópia do banco foi guardada fora do Docker e restaurada em outro projeto, inicialmente sem tabelas. A API confirmou o mesmo perfil, vaga, candidatura e histórico. Uma vaga criada depois do backup permaneceu apenas na origem. O roteiro identifica o que guardar e orienta a proteção do dump, da configuração e dos arquivos do usuário. [Procedimento](docs/backup-restauracao.md) · [Evidências](docs/tasks/FASE-07/F7-T08.md#validação-local)

### F7-T05 — Documentação final do candidato a release

O README passou a indicar os pré-requisitos, a revisão do código, os arquivos Compose obrigatórios e a verificação de saúde. O design descreve a implantação local, o changelog reúne as mudanças pendentes e esta seção consolida as evidências para a instalação por terceiro. [Roteiro](README.md#distribuição-local-com-docker-compose) · [Ficha](docs/tasks/FASE-07/F7-T05.md)

### F7-T09 — Replanejamento da validação pré-release (2026-12-17)

O JP autorizou substituir o participante externo por um avaliador técnico de IA com contexto independente. O planejamento separa o ensaio inicial, a auditoria, três unidades de melhoria e a revalidação final. A revisão inicial é `4d5118c626e7bd3d189fe8cf7dd607c4e0b3b6bc`, merge do PR #84. Entre ela e a ponta de partida `5528d6e` houve somente mudanças documentais. A suíte de desenvolvimento passou com 683 testes e quatro avisos do FastAPI. Ambos os ensaios aguardam execução, e a usabilidade humana permanece sem avaliação. [Decisão](docs/adr/0015-validacao-tecnica-independente.md) · [Ficha principal](docs/tasks/FASE-07/F7-T09.md)

### F7-T09-a — Verificação inicial do ambiente (2026-12-17)

O líder conferiu o candidato público e comprovou a inicialização do QEMU com TCG em um contêiner descartável. O launcher recusou a pasta externa do controlador segundo a política vigente. A preparação do convidado e a separação do avaliador seguem pendentes. Os 19 critérios do ensaio estão não executados. [Evidências e retomada](docs/tasks/FASE-07/F7-T09-a.md)

Após a autorização da pasta, o launcher passou no diagnóstico Sol/High. O convidado Alpine permitiu acesso SSH local, e o navegador do controlador renderizou uma página neutra com perfil descartável. O perfil legado do worker permitiu leitura fora da pasta. Um perfil MXC separado bloqueou o checkout em teste avulso. O ajuste do launcher ou a disponibilização de controlador externo depende de decisão do JP. O ensaio ainda não iniciou. [Prova de acesso e isolamento](docs/tasks/FASE-07/F7-T09-a.md#vm-e-acesso-do-controlador--2026-12-17)

### F7-T09-a — Início do ensaio independente (2026-12-17)

O JP autorizou o perfil restrito no runner. O worker de prova leu um marcador local e recebeu acesso negado fora da pasta. Em sessão independente, um avaliador Sol em esforço alto aprovou o critério documental. A primeira tentativa de iniciar o daemon Docker na VM falhou no OpenRC após a instalação dos pacotes. A clonagem e os critérios de produto ficaram pendentes. A regressão do ajuste no runner aprovou 683 testes. [Primeira tentativa e evidências](docs/tasks/FASE-07/F7-T09-a.md#isolamento-e-primeira-tentativa-de-instalação--2026-12-17)

Após autorização, o controlador corrigiu a configuração de rede somente na VM. A mesma ação confirmou o Docker, e o lote seguinte confirmou o SHA, configurou o candidato e construiu a imagem. O primeiro `up --build --wait` falhou porque o PostgreSQL ficou saudável depois da janela de sondagens. A migração, a API e o painel permaneceram criados. [Primeira inicialização e estados](docs/tasks/FASE-07/F7-T09-a.md#primeira-inicialização-na-vm)

A repetição autorizada na mesma VM e no mesmo volume preservou o PostgreSQL saudável e concluiu a migração com código zero. O comando voltou a sair com código 1, desta vez por timeout nas sondagens da API. O dashboard permaneceu criado e os fluxos pelo navegador não foram executados. [Evidências da repetição](docs/tasks/FASE-07/F7-T09-a.md#repetição-autorizada-da-inicialização)

O diagnóstico na VM encontrou a API respondendo `healthy`. A sonda original completou manualmente com código zero, mas a janela externa de 5 s continuou mantendo o contêiner `unhealthy`. A subida assistida aguardou decisão porque dependia da saúde do contêiner. [Evidências do diagnóstico](docs/tasks/FASE-07/F7-T09-a.md#diagnóstico-autorizado-da-api)

O override temporário autorizado, usado apenas na VM, permitiu a subida assistida com PostgreSQL, API e dashboard saudáveis e migração em código zero. O avaliador preservou a reprovação do procedimento original. No Edge, a página do painel ficou em carregamento e o cadastro enviado no Swagger retornou HTTP 422 por ausência do campo obrigatório `url`. Esses pontos ficam como insumos da auditoria. [Subida e observações assistidas](docs/tasks/FASE-07/F7-T09-a.md#subida-assistida-com-override-autorizado)

### F7-T09-a — Classificação do navegador e do reinício (2026-12-18)

O reenvio autorizado com URL fictícia retornou HTTP `201`. Com túnel multiplexado e janela ampliada, o painel mostrou a conexão com a API e a vaga no catálogo antes do reinício. O avaliador aprovou 11, 12 e 14 nessas condições e preservou o HTTP `422` da primeira tentativa do critério 13. Após o reinício, a API recuperou a saúde, mas a vaga ficou ausente nas 23 verificações do painel. O avaliador reprovou a tentativa do critério 15. A persistência segue por confirmar, e 16 a 19 ficaram bloqueados. [Recibos, capturas e classificação](docs/tasks/FASE-07/F7-T09-a.md#classificação-do-avaliador--2026-12-18)

Na nova observação autorizada, a VM original ficou parada e a cópia reativada conservou o SHA e o volume do ensaio. O Swagger retornou o mesmo UUID da vaga fictícia, e o catálogo local a exibiu no Edge 18,60 s após o clique. O avaliador confirmou a persistência na cópia. A reprovação da primeira tentativa do critério 15 ficou registrada, e o critério 16 da sequência original continuou bloqueado por falta de confirmação após reinício na mesma instância. [Classificação da nova evidência](docs/tasks/FASE-07/F7-T09-a.md#classificação-da-nova-evidência--2026-12-18)

O JP encerrou o relato inicial em 18 de dezembro com os 19 critérios documentados. A recriação dos contêineres, o backup, a prova de banco vazio e a restauração ficaram bloqueados na sequência original. O ensaio registra as intervenções necessárias nessa VM e servirá de referência para a auditoria. [Quadro final](docs/tasks/FASE-07/F7-T09-a.md#encerramento-do-relato-inicial--2026-12-18)

### F7-T09-b — Auditoria integral pré-release

A revisão de `08a6d25` confrontou o primeiro ensaio com o produto, os testes, as evidências das sete fases anteriores e o GitHub. Dos dez itens, dois bloqueiam a prontidão: a subida pelo procedimento público no ambiente ensaiado e a prova independente do ciclo completo de persistência e recuperação. O JP destinou a correção do README à unidade c e autorizou controles manuais antes de cada commit e push desta auditoria até a automação prevista em e. A regressão da base aprovou 683 testes. [Inventário, evidências e ordem de execução](docs/tasks/FASE-07/F7-T09-b.md)

### F7-T09-c — Documentação pública e contribuição

Os READMEs em português e inglês passaram a apresentar o estado dos ensaios, a arquitetura e os guias de instalação, uso e desenvolvimento. Um exemplo fictício esclarece o cadastro no Swagger UI e a consulta no painel. A arquitetura passou de `design.md` para `Technical_Architecture.md` com referências históricas fixadas. Quatro diagramas Mermaid renderizaram e as capturas da Fase 6 foram reaproveitadas com a procedência registrada. O guia de contribuição explica a revisão conjunta dos READMEs e o reporte reservado de problemas de segurança. [Ficha, verificações e decisões](docs/tasks/FASE-07/F7-T09-c.md)
