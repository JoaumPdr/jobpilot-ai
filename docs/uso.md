# Guias de uso do JobPilot AI

## Primeira vaga no catálogo

Com o [pacote local em execução](instalacao-local.md), abra o [painel](http://127.0.0.1:8501) e confira **Conexão com a API**. Abra o [Swagger UI](http://127.0.0.1:8000/docs), selecione **POST /jobs → Try it out** e envie este exemplo fictício.

```json
{
  "title": "Analista de dados",
  "company": "Empresa Exemplo",
  "url": "https://example.com/jobs/analista-dados"
}
```

A resposta `201` inclui o identificador em `job.id`. No painel, abra **Vagas → Catálogo local** e busque pelo título. No Swagger, confira o mesmo UUID em `items` de `GET /jobs`. Se o cadastro retornar `422`, confira `title`, `company` e `url`. Se a vaga já existir, use o registro do catálogo ou escolha outra URL fictícia. [Contrato do cadastro](api.md#post-jobs)

| Ação | Onde executar |
| --- | --- |
| Criar o perfil, cadastrar uma vaga avulsa, importar CSV e calcular o matching | Swagger UI. Use os roteiros das fases 1 e 2 abaixo. |
| Consultar catálogo, analisar ranking e acompanhar candidaturas | Painel Streamlit. Selecione o perfil onde a página pedir. |
| Revisar o currículo base, aprovar e exportar a versão | Swagger UI. A geração de sugestões com IA é opcional e exige um provedor configurado. |
| Registrar entrevista e consultar o funil | Painel Streamlit, em **Candidaturas** e **Analytics**. |
| Guardar ou recuperar uma cópia do banco | Terminal com Docker Compose. [Backup e restauração](backup-restauracao.md) |

O fluxo determinístico pode ser usado com `LLM_PROVIDER` vazio. Chaves de fontes externas só são necessárias para as fontes autenticadas. [Configuração de fontes](job-sources-setup.md)

## Fluxo da Fase 1

Com a API em execução, abra [http://localhost:8000/docs](http://localhost:8000/docs).
Em cada rota, clique em **Try it out**, preencha os campos e clique em **Execute**.
Use um banco local de desenvolvimento para os exemplos fictícios abaixo.

1. **Crie o perfil** em `POST /candidates` com `{"name":"Ana Silva","resume_text":"Experiência com análise de dados."}`.
   A resposta `201` fornece o `id` que você usará como `candidate_id`. Em
   `PUT /candidates/{candidate_id}/preferences`, envie
   `{"desired_titles":["Analista de dados"],"work_modes":["remoto"]}`.
   A [referência da API](api.md#candidato) também explica como editar
   o perfil, cadastrar habilidades e registrar experiências.

2. **Importe vagas.** Salve este conteúdo como `vagas.csv` em UTF-8.

   ```csv
   title,company,description,url,work_mode
   Analista de dados,Empresa X,Relatórios,https://example.com/jobs/demo-fase-1-remoto,remoto
   Analista de dados,Empresa Y,Painéis,https://example.com/jobs/demo-fase-1-presencial,presencial
   ```

   Em `POST /jobs/import`, escolha o arquivo em `file` e digite
   `demo-fase-1` em `source`. Na primeira importação em um catálogo vazio,
   confira `inserted: 2` e `rejected: 0`. Envie o mesmo arquivo novamente e
   confira `inserted: 0` e `duplicates: 2`. O relatório identifica linhas
   inválidas em `errors`. Para outras colunas, veja o [formato CSV](import-csv.md).
   Para inserir uma única vaga, use [`POST /jobs`](api.md#post-jobs).

3. **Filtre o catálogo.** Em `GET /jobs`, use `q=Analista de dados`,
   `work_mode=remoto` e `source=demo-fase-1`. Copie o `id` da vaga da
   Empresa X como `job_id`. Preencha os filtros com os valores desejados
   mesmo quando já tiver registrado preferências no perfil. Se precisar
   revisar possíveis repetições, use [`GET /jobs/duplicates`](api.md#revisão-de-duplicatas)
   e confirme a referência após comparar as vagas.

4. **Salve e acompanhe a candidatura.** Em
   `POST /candidates/{candidate_id}/jobs/{job_id}/save`, informe os dois
   identificadores. A resposta `201` contém o `id` da candidatura em
   `salva`. Use esse valor como `application_id` em
   `PATCH /candidates/{candidate_id}/applications/{application_id}`.
   Envie `{"status":"planejada"}` e, depois que enviar a candidatura por
   conta própria, registre `{"status":"aplicada"}`.

5. **Confira o histórico.** Em
   `GET /candidates/{candidate_id}/applications/{application_id}`, verifique
   a sequência `salva` → `planejada` → `aplicada` em `status_history` e
   a data em `applied_at`. Para encontrar essas vagas no catálogo, combine
   `candidate_id` e `application_status=aplicada` em `GET /jobs`.
   Use [`POST /jobs/{job_id}/archive`](api.md#post-jobsjob_idarchive)
   para ocultar uma vaga da listagem padrão e manter seu histórico.

Consulte a [API](api.md), o [modelo de dados](data-model.md) e o
[changelog](../CHANGELOG.md) para mais detalhes sobre a fase.

## Fluxo da Fase 2

No Swagger UI, use o `candidate_id` de um perfil fictício recém-criado conforme
o passo 1 do fluxo da Fase 1. Para o exemplo, o perfil começa sem habilidades.

1. **Declare a habilidade.** Em `POST /candidates/{candidate_id}/skills`,
   envie `{"canonical_name":"Postgres"}`.
2. **Cadastre a vaga.** Em `POST /jobs`, envie o JSON abaixo e copie
   `job.id` da resposta como `job_id`.

   ```json
   {
     "title": "Analista de Dados",
     "company": "Equipe A",
     "url": "https://example.com/jobs/demo-fase-2",
     "description": "Requisitos: PostgreSQL e Docker. Diferenciais: Kubernetes.",
     "work_mode": "remoto",
     "location": "São Paulo"
   }
   ```

3. **Calcule a compatibilidade.** Em `POST /candidates/{candidate_id}/matches/{job_id}`,
   envie `{"confirmed_absent":["Docker"]}` para registrar essa ausência
   no cálculo. Na resposta, `scoring_version` é `deterministico-v1` e
   `match_score` representa 0,35. Confira em `analysis` PostgreSQL em `met`
   por alias, Docker em `absent` e Kubernetes em `unconfirmed`.
4. **Consulte o resultado persistido.** Em `GET /candidates/{candidate_id}/matches/{job_id}`,
   veja os requisitos e os trechos de evidência. Em
   `GET /candidates/{candidate_id}/matches`, use `work_mode=remoto` para listar
   o ranking de avaliações calculadas para vagas remotas.

O golden set usa descrições expurgadas e um perfil sintético. Confira da
raiz do repositório se o relatório corresponde à avaliação local.

```bash
uv run python -m scripts.evaluate_matching --check
```

[Rotas de matching](api.md#matching) · [Metodologia](matching-methodology.md) · [Resultados e limitações](evaluation.md)

## Fluxo da Fase 3

A análise é acionada sob demanda pelo serviço Python. Calcule o matching e
use a versão retornada pela API. Configure o Ollama como provedor, aplique as
migrações e execute a função abaixo a partir da raiz do repositório, em um
ambiente Python iniciado com `uv run python`. Passe como argumentos os UUIDs
e a versão do matching. O exemplo grava a análise no banco configurado.
[Fluxo da Fase 2](#fluxo-da-fase-2) · [Configuração do provedor](desenvolvimento.md#provedor-llm-opcional)

```python
from uuid import UUID

from app.core.config import settings
from app.core.database import SessionLocal
from app.llm.providers import build_llm_provider
from app.repositories.matching import MatchRepository
from app.services.job_analysis import JobAnalysisService
from app.services.llm_cache import LLMCacheService


def analisar_vaga(candidate_id: str, job_id: str, scoring_version: str):
    provider = build_llm_provider(settings)
    if provider is None:
        raise ValueError("Configure LLM_PROVIDER para executar a análise.")

    with SessionLocal() as session:
        service = JobAnalysisService(
            MatchRepository(session), LLMCacheService(provider)
        )
        return service.analyze(UUID(candidate_id), UUID(job_id), scoring_version)
```

A função devolve `prompt_version` e `analysis`. O serviço confere a saída,
tenta um reparo quando a resposta é inválida ou vazia e registra falhas que
impedem a geração. A seleção de vagas por score ≥ 0,80 e top-10 é o funil medido
para uso local sob demanda. A chamada acima analisa uma vaga por vez.

Para verificar o fluxo com dados sintéticos e respostas controladas, execute
os testes de integração com PostgreSQL. Eles cobrem cache, reparo e validação
das evidências sem uma chamada real ao modelo.

```bash
uv run pytest tests/db/test_job_analysis.py tests/db/test_llm_cache.py
```

[Contrato, cache e reprodução da avaliação](llm-strategy.md) · [Medições e escolha do funil](evaluation.md#funil-de-custo)

## Executar um lote pela API

Com a API em execução, abra `http://localhost:8000/docs`. O exemplo usa um
perfil fictício e uma vaga nova no catálogo local.

1. Em `POST /candidates`, envie `{"name":"Ana","resume_text":"Perfil fictício."}`
   e copie o `id` retornado. Em `POST /candidates/{candidate_id}/skills`, use
   esse UUID e envie `{"canonical_name":"Python"}`.
2. Salve o conteúdo abaixo em UTF-8 como `lote-mvp.csv`.

   ```csv
   title,company,description,url
   Analista de dados,Equipe MVP,Requisitos: Python.,https://example.invalid/mvp/analista
   ```

3. Em `POST /pipeline/runs`, preencha os campos do formulário com o
   `candidate_id`, o arquivo e um novo `run_id` (no PowerShell, use
   `[guid]::NewGuid()`). Guarde esse UUID. Deixe `llm_enabled=false` e execute.
   A resposta `200` traz `status=completed` e uma vaga em `recommendations_for_review`.
4. Em `GET /pipeline/runs/{id}`, informe o `run_id`. Confira a recomendação e
   os contadores do lote. Repetir o POST com os mesmos parâmetros e arquivo
   recupera a execução. Para salvar a vaga, escolha explicitamente a operação
   `POST /candidates/{candidate_id}/jobs/{job_id}/save`.

Para usar a análise local, configure o Ollama e envie um novo lote com
`llm_enabled=true`. Uma execução `partial` identifica em `errors` as vagas
que falharam. [Configuração do provedor](desenvolvimento.md#provedor-llm-opcional) · [Contrato e exemplo em PowerShell](api.md#pipeline)

## Revisar a estrutura do currículo base

Em `develop` ou no marco `fase-05`, aplique as migrações e abra o Swagger
UI local para seguir o fluxo com um perfil fictício.

1. Cadastre um perfil em `POST /candidates` com
   `{"name":"Perfil sintético","resume_text":"## Experiência\n- Automatizei rotinas com Python."}`
   e guarde o `id` retornado.
2. Consulte `GET /candidates/{candidate_id}/resume-structure` e confira as
   linhas de origem. Envie `{"revision":"<revision retornada>"}` para
   `PUT /candidates/{candidate_id}/resume-structure/confirmation`.
3. Com o Ollama em modo offline, use
   `POST /candidates/{candidate_id}/resume-structure/suggestions` com a
   `revision` confirmada e um `job_id` opcional. Confira a evidência de cada
   proposta. O campo `validation` indica se ela preserva a evidência ou
   se precisa de revisão. [Configuração do provedor](llm-strategy.md#sugestões-de-currículo)
4. Envie a `revision` e a lista `suggestions` para
   `POST /candidates/{candidate_id}/resume-versions`. Se usou uma vaga,
   inclua o mesmo `job_id`. Para cada proposta
   escolhida com `preserva_evidencia`, copie `type`, `proposal` e
   `evidence.id` no campo `excerpt_id`. Use uma lista vazia para criar uma
   versão do currículo base. [Campos e exemplos](api.md#versões-de-currículo)
5. Confira o conteúdo e o diff do rascunho. Envie
   `{"status":"aprovada"}` ou `{"status":"rejeitada"}` para
   `PUT /candidates/{candidate_id}/resume-versions/{version_id}/decision`.
6. Baixe a versão aprovada em
   `GET /candidates/{candidate_id}/resume-versions/{version_id}/export`.
   O download retorna `409` enquanto a versão estiver em rascunho ou
   rejeitada. [Contrato do download](api.md#get-candidatescandidate_idresume-versionsversion_idexport)

O teste abaixo reproduz o fluxo HTTP em PostgreSQL isolado com respostas
simuladas e dados sintéticos.

```bash
uv run pytest tests/integration/test_resume_workflow.py
```

## Consultar o funil de candidaturas

No Swagger, execute `GET /analytics/funnel` com o `candidate_id` do perfil.
A resposta reúne os marcos acumulados e as taxas de resposta, entrevista e
oferta. [Definições das métricas](analytics.md) · [Contrato HTTP](api.md#analytics)
