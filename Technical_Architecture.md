# JobPilot AI — Arquitetura técnica

> Documento vivo. Atualizado quando a arquitetura ou um fluxo mudam.
> Fonte da verdade para decisões arquiteturais (ADRs em `docs/adr/`).

Este documento sucede `design.md`. [Versão anterior à renomeação](https://github.com/JoaumPdr/jobpilot-ai/blob/b8dccf43239bf1d1d928b03a4f53d4ab375178a4/design.md)

---

## 1. Visão Geral

JobPilot AI é um assistente pessoal para buscar, analisar e gerir candidaturas a vagas.
Arquitetura: **monólito modular** em Python 3.12+, FastAPI, PostgreSQL, SQLAlchemy 2.x, Alembic, Pydantic v2, LangGraph.

**Princípios centrais:**
- O sistema recomenda e prepara; o usuário revisa e decide.
- Zero automação de envio de candidatura.
- Zero invenção de fatos no currículo.
- LLM como explicador, não como juiz — matching determinístico primeiro.

---

## 2. Camadas e Dependências

```
┌────────────────────────────────────────────┐
│  API (FastAPI routes) / UI (Streamlit)     │  ← entrada/saída, sem regra de negócio
└──────────────────────┬─────────────────────┘
                       │ chama
┌──────────────────────▼─────────────────────┐
│  Serviços (regras de negócio)              │  ← onde a lógica vive
│  profile / job / matching / application…   │
└───────┬────────────────────────┬───────────┘
        │                        │
┌───────▼─────────┐    ┌─────────▼─────────────┐
│ Repositórios    │    │ Provedores externos   │
│ (SQLAlchemy)    │    │ LLM / embeddings /    │
└───────┬─────────┘    │ coletores (interfaces)│
        │              └───────────────────────┘
┌───────▼────────┐
│ PostgreSQL     │
└────────────────┘
```

O painel Streamlit roda em um processo separado e chama o FastAPI por HTTP.
Na página de conexão, `GET /health` informa a disponibilidade da API e do
PostgreSQL. [Execução do painel](README.md#painel-streamlit)

**Regras invioláveis:**
- Rotas não acessam repositórios diretamente.
- Serviços não importam FastAPI.
- Nós do LangGraph reutilizam serviços — **nunca reimplementam** lógica.
- Provedores externos ficam atrás de **interfaces**; testes usam implementações falsas.

### Implantação da distribuição local

O arquivo `docker-compose.local.yml` complementa o Compose de desenvolvimento. O pacote publica a API e o Streamlit em `127.0.0.1`. O painel acessa `http://api:8000` na rede interna, assim como a API e a migração acessam o PostgreSQL pelo nome `postgres`. O banco da distribuição usa um volume nomeado próprio e fica acessível pela rede interna do projeto. [ADR 0011](docs/adr/0011-distribuicao-local-docker-compose.md) · [Roteiro de instalação](README.md#distribuição-local-com-docker-compose)

O PostgreSQL precisa ficar saudável antes do serviço de migração. A API aguarda a aplicação do esquema, e o painel aguarda a saúde da API. Migração, API e painel compartilham a imagem construída com `uv.lock`. O Compose monta a senha do banco como segredo nos três serviços que a usam. [Validação da configuração inicial](docs/tasks/FASE-07/F7-T07.md#validação-local)

Reiniciar ou recriar os contêineres com o volume preservado mantém os registros. A recuperação usa um dump lógico do PostgreSQL, copiado para fora dos contêineres e restaurado em outro projeto com volume vazio. O usuário guarda a configuração e os arquivos locais separadamente. [Backup e restauração](docs/backup-restauracao.md)

---

## 3. Decisões Arquiteturais (ADRs)

| ADR | Título | Status |
|-----|--------|--------|
| 0001 | Monólito modular em Python | aceito |
| 0002 | FastAPI + SQLAlchemy 2.x + Alembic + Pydantic v2 | aceito |
| 0003 | PostgreSQL como único datastore (JSONB para análises) | aceito |
| 0004 | LangGraph como único framework de orquestração | aceito |
| 0005 | LLM atrás de interface `LLMProvider` | aceito |
| 0006 | Matching determinístico primeiro; embeddings só se golden set provar ganho | aceito |
| 0007 | Single-user no MVP; `candidate_id` mantido nas tabelas | aceito |
| 0008 | `uv` como único gerenciador de ambiente e dependências | aceito |
| 0009 | GitHub como remoto e fonte da verdade (MCP + git local) | aceito |
| [0011](docs/adr/0011-distribuicao-local-docker-compose.md) | Distribuição local da v1.0.0 com Docker Compose | aceito |
| [0012](docs/adr/0012-adiar-embeddings-multilingues.md) | Adoção de embeddings multilíngues adiada após a avaliação da Fase 2 | aceito |
| [0013](docs/adr/0013-fontes-locais-por-capacidade.md) | Fontes locais BYOK e permissões por operação | aceito |
| [0014](docs/adr/0014-quota-das-fontes.md) | Reserva de quota das fontes no PostgreSQL da instalação | aceito |

---

## 4. Modelo de Dados (Resumo)

Ver `docs/data-model.md` para detalhes completos.

**Fase 1:**
- `candidates`, `candidate_preferences`, `skills`, `candidate_skills`, `candidate_experiences`
- `import_batches`, `jobs`
- `applications`, `application_status_history`

**Fase 2:**
- `job_skills`, `job_matches`

**Fase 3:**
- `llm_cache`

**Fase 4:**
- `pipeline_runs`

**Fase 5:**
- `candidates.confirmed_resume_revision` registra a confirmação humana da
  estrutura gerada localmente de `resume_text`.
- `resume_versions`

**Fase 6:**
- `interviews`

---

## 5. Fluxos Principais

### 5.1 Importação de Vagas (CSV/Manual)
1. Recebe arquivo/entrada → valida linha a linha
2. Normaliza (texto, modalidade, senioridade, URL, fingerprint)
3. Deduplicação em 4 camadas (ID externo → URL canônica → fingerprint → similaridade)
4. Salva no banco com `import_batch_id` para rastreabilidade
5. Retorna relatório por linha (inseridas, duplicadas, rejeitadas, erros)

### Busca e salvamento por API externa

O Streamlit mostra a configuração de cada fonte e solicita a busca ao FastAPI por ação do usuário. O adaptador reserva a quota, consulta o fornecedor e devolve resultados transitórios com atribuição e link original. Na Jooble, a API permite salvar uma vaga individual com um comprovante de seleção temporário. O importador mantém a deduplicação e vincula a vaga ao lote de origem. Os consumidores verificam a capacidade solicitada antes de extrair requisitos, calcular, enviar dados a um LLM ou exportar. A exclusão de conteúdo conserva a referência usada pelo histórico da candidatura. [ADR 0013](docs/adr/0013-fontes-locais-por-capacidade.md) · [Matriz](docs/privacy-and-sources.md)

### 5.2 Matching Determinístico
1. Extrai requisitos da vaga (taxonomia de skills + aliases PT/EN)
2. Aplica filtros eliminatórios de modalidade, localização, empresas excluídas
   e habilidades obrigatórias excluídas. `JobService.evaluate_knockouts`
   carrega os requisitos quando a regra de habilidades está ativa e devolve
   flags com código e valor encontrado na vaga.
3. Calcula o score ponderado só para vagas elegíveis pela etapa anterior:
   `Σ(peso_i × correspondência_i) / Σ(peso_i)`
4. Níveis: exata=1.0, alias/relacionada=0.7, ausente=0, não confirmada=fora do cálculo
5. Retorna: atendidos, ausentes, não confirmados, evidências
6. Versionado via `scoring_version`. A fórmula, os pesos e as evidências
   são detalhados na [metodologia do score](docs/matching-methodology.md).

### 5.3 Pipeline Orquestrado (LangGraph)

O grafo local processa as vagas em sequência e segue para a análise LLM
quando a seleção contém vagas. O estado final distingue resultados e erros
por vaga. [Execução e tratamento de falhas](docs/pipeline.md#execução-local-e-falhas-por-vaga)

Na execução persistida, cada nó do LangGraph confirma suas escritas e o
snapshot em uma transação PostgreSQL. O bloqueio da linha por `run_id`
coordena chamadas concorrentes. Uma nova chamada retoma o primeiro nó
pendente ou recupera o resultado final. [Persistência e retomada](docs/pipeline.md#persistência-e-retomada)

O fluxo termina na lista de vagas para revisão humana. Salvar uma vaga
exige uma solicitação explícita do usuário à operação de candidaturas.
[Revisão humana das recomendações](docs/pipeline.md#revisão-humana-das-recomendações)

---

### 5.4 Sugestões de currículo

A API parte da revisão confirmada e pode incluir os requisitos de uma vaga
cadastrada como contexto. O serviço envia as seções ao provedor local e
confere a citação e o ID de origem de cada proposta. Uma regra determinística
verifica a preservação do conteúdo antes de devolver as propostas para
revisão humana. [Contrato da API](docs/api.md#post-candidatescandidate_idresume-structuresuggestions)

### 5.5 Revisão de versões de currículo

O usuário seleciona as operações para um rascunho. O serviço confere a
revisão base e reaplica a validação das evidências antes de guardar o
conteúdo e o diff. Aprovar ou rejeitar bloqueia a linha da versão até
gravar a decisão. A criação de outro rascunho preserva as versões anteriores.
A exportação lê o conteúdo armazenado de uma versão aprovada e o entrega
como arquivo Markdown.
[Contrato da API](docs/api.md#versões-de-currículo)

## 6. Segurança e Privacidade

- O `.env` privado guarda as credenciais locais. O `.env.example` contém exemplos sem segredos reais. A senha do PostgreSQL entra no pacote pelo segredo montado pelo Compose.
- **Nunca logar** texto de currículo ou dados pessoais (PII).
- Minimizar dados enviados a LLM; descrever vaga como *dado delimitado*.
- Documentação LGPD em `docs/privacy-and-sources.md`.
- Varredura de segredos antes de publicar alterações. [Checklist de segurança](docs/security.md)

---

## 7. Observabilidade

- Logs estruturados JSON com `request_id` (API) e `run_id` (pipeline).
- Métricas de LLM: tokens, custo estimado, latência, cache hits.
- Migrações Alembic reversíveis e testadas (upgrade + downgrade).
