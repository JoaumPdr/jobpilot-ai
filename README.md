# JobPilot AI

**Repositório:** https://github.com/JoaumPdr/jobpilot-ai

[![CI](https://github.com/JoaumPdr/jobpilot-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/JoaumPdr/jobpilot-ai/actions/workflows/ci.yml)

Assistente pessoal para buscar, analisar e gerir candidaturas a vagas. Desenvolvido como demonstração de engenharia de software, engenharia de dados e **orquestração multiagente** (com apoio da Alethe).

## Princípios

1. **O sistema recomenda e prepara; o usuário revisa e decide.**
2. **Nunca** automatizar envio de candidatura.
3. **Nunca** inventar experiência, competência ou fato no currículo.
4. Respostas de LLM são **dados não confiáveis** — sempre validar.
5. Não usar LLM onde uma função Python resolve melhor.

## Status Atual

**Fase 7 — candidato à `v1.0.0`.** A branch `phase/07-hardening-release` reúne o pacote local e a configuração inicial. A equipe validou a instalação com volume vazio, a persistência e a recuperação de dados. A F7-T09 prevê dois ensaios técnicos de instalação limpa por agentes de IA independentes, antes e depois das melhorias. Ambos aguardam execução. [Instalação do candidato](#distribuição-local-com-docker-compose) · [Evidências da Fase 7](RELATORIO.md#fase-7--hardening-e-release) · [Changelog](CHANGELOG.md#em-desenvolvimento)

**MVP da Fase 4.** A API local recebe um CSV, calcula a compatibilidade das
vagas com um perfil e devolve recomendações para revisão. O UUID da execução
permite consultar os resultados e retomar um lote interrompido. A análise com
LLM é opcional. O MVP corresponde à versão `v0.1.0`.
[Executar um lote](#executar-um-lote-pela-api) · [Evidências dos dez critérios](docs/tasks/FASE-04/F4-T08.md#evidências-dos-dez-critérios)

**Fase 1 — Núcleo sem IA** concluída e integrada em `develop`. A API permite cadastrar perfil, importar e filtrar vagas, revisar duplicatas e acompanhar candidaturas. Veja o [roteiro de uso](#fluxo-da-fase-1) e o [marco `fase-01`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-01).

**Fase 2 — Matching** concluída e integrada em `develop`. A API calcula compatibilidade com evidências e permite consultar o ranking por candidato. [Roteiro de matching](#fluxo-da-fase-2) · [Avaliação no golden set](docs/evaluation.md) · [Marco `fase-02`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-02)

**Fase 3 — Camada LLM** concluída e integrada em `develop`. O serviço Python gera análises opcionais com evidências verificadas e cache em PostgreSQL. O matching determinístico continua como padrão. [Uso da análise](#fluxo-da-fase-3) · [Comparação no golden set](docs/evaluation.md#avaliação-com-llm) · [Marco `fase-03`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-03)

**Fase 5 — Assistente de currículo** concluída e integrada em `develop`. A API gera sugestões com evidência e permite revisar, aprovar e exportar versões em Markdown. [Roteiro de currículo](#revisar-a-estrutura-do-currículo-base) · [Marco `fase-05`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-05)

**Fase 6 — Dashboard e analytics** concluída e integrada em `develop`. O painel reúne vagas, ranking, candidaturas, entrevistas e métricas de funil. [Execução e capturas](#painel-streamlit) · [Marco `fase-06`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-06)

### Roadmap

- [x] Fase 0: Fundação (repo, CI, Docker, FastAPI `/health`, Alembic, docs-base)
- [x] Fase 1: Núcleo sem IA (perfil, vagas, CSV, dedup, filtros, candidaturas)
- [x] Fase 2: Matching (taxonomia, extração, score explicável, golden set)
- [x] Fase 3: Camada LLM (provedor abstrato, cache, análise validada)
- [x] Fase 4: Orquestração (LangGraph pipeline) → **MVP v0.1.0**
- [x] Fase 5: Assistente de currículo · marco `fase-05` · versão prevista `v0.2.0`
- [x] Fase 6: Dashboard e analytics · marco `fase-06` · versão prevista `v0.3.0`
- [ ] Fase 7: Hardening e release → **v1.0.0** com distribuição local por Docker Compose, interface no navegador, configuração documentada, dados persistentes e backup/restauração testados em instalação limpa

## Distribuição local com Docker Compose

### Pré-requisitos do pacote

- Git para obter o código e um navegador para abrir o painel.
- Docker iniciado em modo de contêineres Linux, com o comando `docker compose`. No Windows, inicie o Docker Desktop antes de abrir o terminal. [Instalação do Compose](https://docs.docker.com/compose/install/)
- Acesso à internet na primeira construção para obter imagens e dependências. O pacote inclui Python, `uv` e PostgreSQL nos contêineres.

Confira se `docker version` mostra o servidor e se `docker compose version` informa a versão do plugin. A distribuição usa `!reset` e `up --wait`. Se o Compose não reconhecer esses recursos, atualize o plugin. [Combinação de arquivos Compose](https://docs.docker.com/reference/compose-file/merge/) · [Opções de inicialização](https://docs.docker.com/reference/cli/docker/compose/up/)

### Instalar e configurar

```bash
git clone --branch phase/07-hardening-release https://github.com/JoaumPdr/jobpilot-ai.git
cd jobpilot-ai
git rev-parse HEAD
```

Se recebeu um commit específico para testar, selecione-o com `git switch --detach SHA_DO_CANDIDATO` após substituir `SHA_DO_CANDIDATO` pelo valor informado. Registre o resultado de `git rev-parse HEAD` junto à cópia privada da configuração e aos backups.

Em uma instalação nova, copie `.env.example` para `.env`. No PowerShell, execute `Copy-Item -LiteralPath .env.example -Destination .env`. No Bash, execute `cp .env.example .env`. Se a instalação já tiver um `.env`, edite o arquivo existente.

Edite o `.env` na raiz do projeto. Preencha `JOBPILOT_POSTGRES_PASSWORD` com uma senha própria em uma única linha. Use aspas simples ao redor do valor se a senha contiver caracteres como `$` ou `#`. O Compose monta a senha como segredo somente no PostgreSQL, na migração e na API. Guarde o arquivo localmente.

Para a primeira execução do pacote, mantenha os exemplos de `DATABASE_URL`, `APP_ENV` e `TEST_DATABASE_URL` como estão. A distribuição define internamente o ambiente da API e a conexão com o banco. Essas variáveis do arquivo servem ao fluxo de desenvolvimento no host.

Na primeira execução, você pode deixar `LLM_PROVIDER` vazio. Cadastro de vagas, busca, matching determinístico e gestão de candidaturas funcionam sem credenciais de IA. `fake` usa respostas fictícias para testes. `ollama` exige `LLM_MODEL` e um servidor Ollama acessível no loopback da API. O Ollama instalado no host pode ser usado pelo fluxo de desenvolvimento local descrito abaixo. Os provedores atuais dispensam chave de IA. As chaves opcionais de Jooble e Adzuna são credenciais das fontes de vagas. [Guia de fontes externas](docs/job-sources-setup.md)

### Iniciar e conferir os serviços

Combine `docker-compose.yml` e `docker-compose.local.yml` nessa ordem em todos os comandos do pacote. O primeiro arquivo, usado sozinho, inicia o PostgreSQL de desenvolvimento. A opção `--quiet` valida a configuração do pacote sem imprimi-la.

```bash
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml config --quiet
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml up --build --wait
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml ps --all
```

Após o `up`, `postgres`, `api` e `dashboard` devem estar saudáveis, e `migrate` deve ter encerrado com código `0`. Abra [o painel](http://127.0.0.1:8501) e confirme **API conectada e operacional** na página **Conexão com a API**. A documentação interativa fica em [Swagger UI](http://127.0.0.1:8000/docs). Se uma porta estiver ocupada, ajuste `JOBPILOT_DASHBOARD_PORT` ou `JOBPILOT_API_PORT` no `.env`, execute `up` novamente e use a nova porta no navegador.

O Compose aguarda o PostgreSQL, aplica as migrações e inicia a API e o painel. O painel usa a API da rede interna. O PostgreSQL da distribuição fica nessa rede e guarda o catálogo no volume nomeado `jobpilot-local_postgres_data`.

### Conferir a persistência e recuperar os dados

Para verificar o catálogo, cadastre uma vaga fictícia pelo [`POST /jobs` no Swagger UI](docs/api.md#post-jobs) e confira se ela aparece em **Vagas** no painel. Execute `restart` com os mesmos argumentos do pacote para reiniciar os serviços e confira a vaga novamente. Para recriar os contêineres preservando o banco, execute `down` e repita o `up` acima. A vaga deve continuar consultável.

```bash
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml restart
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml down
```

Siga o procedimento de backup para guardar uma cópia do banco fora do Docker e recuperar os dados em um volume vazio. [Backup e restauração](docs/backup-restauracao.md)

### Diagnosticar a inicialização

Se a inicialização falhar, consulte os logs com os mesmos argumentos do Compose. O serviço `migrate` termina após aplicar o esquema.

```bash
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml logs postgres migrate api dashboard
```

Confira a variável indicada no diagnóstico. Se a falha ocorrer na conexão da migração com o PostgreSQL, verifique `JOBPILOT_POSTGRES_PASSWORD`. Em um volume já inicializado, a senha em `.env` precisa corresponder à senha do banco. Depois de corrigir a configuração, repita o comando `up`. Se corrigiu a senha, acrescente `--force-recreate` para remontar o segredo nos contêineres. O volume do PostgreSQL é preservado.

## Pré-requisitos para desenvolvimento

Use estas instruções para executar a API e o painel no host durante o desenvolvimento.

- **uv** instalado para gerenciar o Python 3.12 do projeto e as dependências. [Instalação do uv](https://docs.astral.sh/uv/)
- **Docker** e **Docker Compose** (para PostgreSQL)
- **Git**

## Instalação

```bash
git clone --branch phase/07-hardening-release https://github.com/JoaumPdr/jobpilot-ai.git
cd jobpilot-ai

# Instalar as versões do lockfile, incluindo o LangGraph do pipeline local
uv sync --locked
```

## Configuração

```bash
# Copiar exemplo de variáveis de ambiente
cp .env.example .env

# O DATABASE_URL do exemplo já usa a porta 5433 do PostgreSQL do Compose.
# Ajuste a URL se usar outro banco de desenvolvimento.

# Opcional: banco de testes isolado.
# Se omitido, os testes usam DATABASE_URL com o sufixo "_test"
# (ex.: jobpilot_test), recriado automaticamente pela suíte.
# TEST_DATABASE_URL=postgresql+psycopg://jobpilot:jobpilot@localhost:5433/jobpilot_test
```

### Provedor LLM opcional

Deixe `LLM_PROVIDER` vazio para manter o LLM desativado. Use `LLM_PROVIDER=fake`
para obter uma resposta fixa sem rede ou `LLM_PROVIDER=ollama` para usar um modelo
instalado no Ollama. No segundo caso, defina `LLM_MODEL` no `.env` com o nome do
modelo local e inicie o Ollama com `OLLAMA_NO_CLOUD=1` no ambiente do servidor.
A conexão usa `127.0.0.1` e a porta `LLM_OLLAMA_PORT`, com padrão `11434`.
A API local dispensa chave. [Configuração do Ollama](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features)

`LLM_TIMEOUT` define o timeout de rede de cada tentativa. `LLM_RETRIES` limita
as tentativas adicionais após uma falha transitória, e `LLM_MAX_TOKENS` limita
a geração de cada resposta. A inferência local dispensa cobrança por chamada.
No pipeline, a análise opcional recebe até dez vagas com score ≥ 0,80 por lote.
`LLM_BUDGET_USD` é uma configuração reservada para uso futuro.
[Estratégia LLM](docs/llm-strategy.md)

## Configuração das fontes de vagas

Hoje você pode cadastrar vagas manualmente ou importar uma planilha CSV. Essas opções funcionam na sua instalação sem conta externa, chave ou assinatura paga. [Como cadastrar e importar vagas](#fluxo-da-fase-1)

Abra **Vagas → Fontes externas** para buscar na Remotive, configurar uma chave regional da Jooble ou conferir o acesso da sua conta Adzuna. Na Jooble, use **Salvar esta vaga** para guardar somente o anúncio escolhido. O botão **Acompanhar candidatura** no catálogo vincula a vaga ao perfil selecionado. [Guia de configuração das fontes](docs/job-sources-setup.md)

| Fonte | Cobertura | Cadastro e credenciais | Acesso gratuito e limites |
|---|---|---|---|
| Remotive | Vagas remotas internacionais, com possíveis restrições de país | API pública sem cadastro ou chave. Busca real e exibição no painel verificadas | Atraso de 24 h. A Remotive recomenda até quatro consultas diárias. [Documentação e limites](https://github.com/remotive-com/remote-jobs-api) |
| Jooble | Vagas por país, com Brasil como padrão | Chave pessoal do domínio do mercado escolhido | 100 requisições por chave e país por dia. Renovação à meia-noite UTC. [Cadastro brasileiro](https://br.jooble.org/api/about) · [Condições e limites](https://help.jooble.org/en/support/solutions/articles/60001448238-rest-api-documentation) |
| Adzuna | Vagas por mercado, incluindo o Brasil | Conta de desenvolvedor com identificador da aplicação (App ID) e chave (App Key) | A busca pessoal é prevista nos termos. O acesso gratuito é para avaliação. Consulte o limite e os planos da sua conta. [Criar conta](https://developer.adzuna.com/signup) · [Termos](https://developer.adzuna.com/docs/terms_of_service) |

As integrações Jooble e Adzuna foram exercitadas com respostas simuladas. A validação real requer uma credencial própria da Jooble ou uma conta Adzuna com acesso confirmado ao mercado e às operações descritas no guia.

O JobPilot AI tem distribuição oficial gratuita e não comercial. Cada pessoa executa o cliente no próprio computador. A licença MIT permite reutilizar o código. Cada fornecedor define os direitos sobre seus anúncios, as condições de exibição e os limites de acesso, que podem mudar. A distribuição do aplicativo não inclui um banco público de vagas. [Licença do código](LICENSE)

Nas integrações autenticadas, você obterá suas próprias credenciais no site do fornecedor e as configurará na instalação local. É isso que significa **BYOK**. A instalação usará a chave diretamente com o serviço escolhido e as consultas consumirão a quota da sua conta. Guarde suas chaves em local privado. O projeto não fornece chaves compartilhadas nem opera um servidor de coleta.

### Primeira busca na Remotive

1. Inicie a [distribuição Docker Compose](#distribuição-local-com-docker-compose) ou siga a seção [Execução](#execução) para aplicar as migrações e subir a API no host.
2. No `.env`, defina `REMOTIVE_ENABLED=true`. Reexecute o `up` da distribuição ou reinicie a API de desenvolvimento para aplicar o ajuste. A fonte vem desligada e dispensa cadastro e chave.
3. No painel, abra **Vagas → Fontes externas**, confira se a Remotive aparece como disponível e preencha as palavras-chave, a categoria ou a empresa. Escolha o máximo de resultados e clique em **Buscar nas fontes**. Cada envio autorizado consome uma tentativa. [Painel no fluxo de desenvolvimento](#painel-streamlit)
4. Confira a contagem de vagas exibidas e de anúncios descartados. Use **Abrir anúncio na Remotive** para acessar a origem. Ao atualizar ou sair da tela, os anúncios são descartados. A parte da busca que falhar terá uma mensagem própria.

Para fazer a mesma busca pela API, abra `http://127.0.0.1:8000/docs`, selecione **POST /sources/search → Try it out** e envie o corpo abaixo.

```json
{"sources":["remotive"],"query":{"search":"python","limit":5}}
```

Confira o crédito à Remotive e abra o anúncio pelo campo `url`. As vagas chegam com atraso de 24 horas. O campo `location` indica a região elegível quando informada pelo fornecedor. Se `items` estiver vazio, confira também o contador `rejected`.

A instalação admite duas tentativas por minuto e quatro em uma janela móvel de 24 horas. Para reduzir o limite diário, ajuste `REMOTIVE_DAILY_LIMIT` entre 1 e 4. O timeout padrão é de 5 segundos (`REMOTIVE_TIMEOUT`). O padrão de `REMOTIVE_RETRIES` é 0 e o máximo é 1. A tentativa adicional também consome quota. Para desativar a busca, defina `REMOTIVE_ENABLED=false` e reinicie a API. [Respostas e diagnóstico](docs/api.md#busca-em-fontes-externas)

## Execução

```bash
# Subir o banco de dados
docker compose up -d --wait

# Rodar migrações
uv run alembic upgrade head

# Iniciar a API
uv run uvicorn app.main:app --reload

# Acessar http://localhost:8000/docs para usar a API
```

### Painel Streamlit

Com a API em execução, abra outro terminal na raiz do projeto e inicie o
painel local.

```bash
uv run streamlit run streamlit_app.py --server.address 127.0.0.1
```

Abra `http://127.0.0.1:8501` e selecione **Conexão com a API**. Se a API
estiver indisponível, confira se o Uvicorn está em execução e clique em
**Verificar novamente**. Se a API indicar serviço degradado, confira o
PostgreSQL.

O painel usa `http://127.0.0.1:8000` como URL base da API. Para alterar,
defina `JOBPILOT_API_URL` no `.env` ou no ambiente do processo, que tem
precedência. Informe a URL base, como `http://127.0.0.1:9000`.

**Vagas** permite buscar por título, empresa ou descrição e abrir o anúncio.
Para usar **Ranking** e **Candidaturas**, informe o UUID do perfil na barra
lateral. O UUID é retornado no [cadastro do candidato](docs/api.md#post-candidates).
No ranking, selecione uma vaga para ver o cálculo e as evidências. Em
candidaturas, selecione um registro para ver o histórico e escolha um dos
próximos status apresentados pela API. [Fluxo de cadastro e candidaturas](#fluxo-da-fase-1)

Na mesma candidatura, a seção **Entrevistas** permite registrar o tipo,
o horário em UTC, observações e resultado. Selecione um registro para
editar ou excluir. [Contrato de entrevistas](docs/api.md#entrevistas)

Em **Analytics**, informe o mesmo UUID e, se quiser limitar o período,
preencha a data inicial, a final ou ambas. O painel mostra o funil, as
competências mais demandadas e as taxas de resposta, entrevista e oferta
por fonte, cargo ou competência. [Definições e datas das métricas](docs/analytics.md#período-e-dimensões-do-painel)

#### Capturas do painel

As telas abaixo foram capturadas no painel em execução com dados fictícios.

![Analytics com filtros por data, taxas do funil, demanda por competência e desempenho por fonte](docs/images/dashboard/analytics.png)

<details>
<summary>Ver a explicação do ranking</summary>

![Ranking com a pontuação de uma vaga e seus requisitos atendidos, ausentes e não confirmados](docs/images/dashboard/ranking.png)

</details>

<details>
<summary>Ver candidaturas, histórico e entrevista</summary>

![Painel de candidaturas com estados, histórico de transições e dados de uma entrevista técnica](docs/images/dashboard/candidaturas.png)

</details>

## Fluxo da Fase 1

Com a API em execução, abra [http://localhost:8000/docs](http://localhost:8000/docs).
Em cada rota, clique em **Try it out**, preencha os campos e clique em **Execute**.
Use um banco local de desenvolvimento para os exemplos fictícios abaixo.

1. **Crie o perfil** em `POST /candidates` com `{"name":"Ana Silva","resume_text":"Experiência com análise de dados."}`.
   A resposta `201` fornece o `id` que você usará como `candidate_id`. Em
   `PUT /candidates/{candidate_id}/preferences`, envie
   `{"desired_titles":["Analista de dados"],"work_modes":["remoto"]}`.
   A [referência da API](docs/api.md#candidato) também explica como editar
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
   inválidas em `errors`. Para outras colunas, veja o [formato CSV](docs/import-csv.md).
   Para inserir uma única vaga, use [`POST /jobs`](docs/api.md#post-jobs).

3. **Filtre o catálogo.** Em `GET /jobs`, use `q=Analista de dados`,
   `work_mode=remoto` e `source=demo-fase-1`. Copie o `id` da vaga da
   Empresa X como `job_id`. Preencha os filtros com os valores desejados
   mesmo quando já tiver registrado preferências no perfil. Se precisar
   revisar possíveis repetições, use [`GET /jobs/duplicates`](docs/api.md#revisão-de-duplicatas)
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
   Use [`POST /jobs/{job_id}/archive`](docs/api.md#post-jobsjob_idarchive)
   para ocultar uma vaga da listagem padrão e manter seu histórico.

Consulte a [API](docs/api.md), o [modelo de dados](docs/data-model.md) e o
[changelog](CHANGELOG.md) para mais detalhes sobre a fase.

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

[Rotas de matching](docs/api.md#matching) · [Metodologia](docs/matching-methodology.md) · [Resultados e limitações](docs/evaluation.md)

## Fluxo da Fase 3

A análise é acionada sob demanda pelo serviço Python. Calcule o matching e
use a versão retornada pela API. Configure o Ollama como provedor, aplique as
migrações e execute a função abaixo a partir da raiz do repositório, em um
ambiente Python iniciado com `uv run python`. Passe como argumentos os UUIDs
e a versão do matching. O exemplo grava a análise no banco configurado.
[Fluxo da Fase 2](#fluxo-da-fase-2) · [Configuração do provedor](#provedor-llm-opcional)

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

[Contrato, cache e reprodução da avaliação](docs/llm-strategy.md) · [Medições e escolha do funil](docs/evaluation.md#funil-de-custo)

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
que falharam. [Configuração do provedor](#provedor-llm-opcional) · [Contrato e exemplo em PowerShell](docs/api.md#pipeline)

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
   se precisa de revisão. [Configuração do provedor](docs/llm-strategy.md#sugestões-de-currículo)
4. Envie a `revision` e a lista `suggestions` para
   `POST /candidates/{candidate_id}/resume-versions`. Se usou uma vaga,
   inclua o mesmo `job_id`. Para cada proposta
   escolhida com `preserva_evidencia`, copie `type`, `proposal` e
   `evidence.id` no campo `excerpt_id`. Use uma lista vazia para criar uma
   versão do currículo base. [Campos e exemplos](docs/api.md#versões-de-currículo)
5. Confira o conteúdo e o diff do rascunho. Envie
   `{"status":"aprovada"}` ou `{"status":"rejeitada"}` para
   `PUT /candidates/{candidate_id}/resume-versions/{version_id}/decision`.
6. Baixe a versão aprovada em
   `GET /candidates/{candidate_id}/resume-versions/{version_id}/export`.
   O download retorna `409` enquanto a versão estiver em rascunho ou
   rejeitada. [Contrato do download](docs/api.md#get-candidatescandidate_idresume-versionsversion_idexport)

O teste abaixo reproduz o fluxo HTTP em PostgreSQL isolado com respostas
simuladas e dados sintéticos.

```bash
uv run pytest tests/integration/test_resume_workflow.py
```

## Consultar o funil de candidaturas

No Swagger, execute `GET /analytics/funnel` com o `candidate_id` do perfil.
A resposta reúne os marcos acumulados e as taxas de resposta, entrevista e
oferta. [Definições das métricas](docs/analytics.md) · [Contrato HTTP](docs/api.md#analytics)

## Testes e Qualidade

```bash
# Testes
uv run pytest

# Lint e formatação
uv run ruff check
uv run ruff format --check

# Tipagem das rotas do pipeline
uv run --with ty ty check app/api/routes/pipeline.py
```

Os testes de integração usam um banco **isolado** (`jobpilot_test`): a fixture
recria o banco, aplica `alembic upgrade head` e o remove no fim. Se
`TEST_DATABASE_URL` não estiver definida, o nome é derivado de `DATABASE_URL`
acrescentando `_test`; a suíte aborta se o alvo não terminar em `_test` ou for
igual ao banco de desenvolvimento.

## Arquitetura Resumida

```
Swagger UI / Streamlit → FastAPI
               ├─ serviços de perfil, vagas e candidaturas → PostgreSQL
               └─ serviço do pipeline → grafo LangGraph
                                         ├─ importação, filtros e matching → PostgreSQL
                                         ├─ análise opcional → cache / Ollama local
                                         └─ progresso por etapa → pipeline_runs
```

Ver [`design.md`](design.md) para detalhes.

## Estrutura de Pastas

```
jobpilot-ai/
├── app/                    # Código da aplicação
│   ├── api/routes/         # Rotas finas
│   ├── core/               # Config, logging, erros
│   ├── models/             # SQLAlchemy
│   ├── schemas/            # Pydantic
│   ├── repositories/       # Acesso a dados
│   ├── services/           # Regras de negócio
│   ├── matching/           # Taxonomia, extração, score
│   ├── llm/                # Interface, provedores, prompts, cache
│   ├── orchestration/      # State, nodes, graph (LangGraph)
│   └── main.py
├── dashboard/              # Páginas Streamlit e cliente HTTP da API
├── streamlit_app.py        # Entrada e navegação do painel
├── migrations/             # Alembic
├── prompts/                # Prompts versionados
├── data/                   # Taxonomia, golden set (anonimizado)
├── tests/                  # Testes organizados por camada
├── docs/                   # Documentação do projeto
├── scripts/                # Scripts utilitários
├── docker-compose.yml
├── docker-compose.local.yml # Complemento da distribuição local
├── .env.example
├── pyproject.toml
├── uv.lock
├── .python-version
└── README.md · RELATORIO.md · design.md · CHANGELOG.md
```

## Como Contribuir / Retomar

- Ponto de entrada para agentes: [`AGENTS.md`](AGENTS.md)
- Estado vivo: [`docs/STATUS.md`](docs/STATUS.md)
- Instruções de execução: [`docs/ALETHE_INSTRUCOES.md`](docs/ALETHE_INSTRUCOES.md)
- Guia de docs e Git: [`docs/GUIA_DOCS_E_GIT.md`](docs/GUIA_DOCS_E_GIT.md)
- Backlog: [`docs/BACKLOG.md`](docs/BACKLOG.md)
- Plano mestre: [`docs/PLANO.md`](docs/PLANO.md)

## Privacidade e Fontes

Ver [`docs/privacy-and-sources.md`](docs/privacy-and-sources.md).

## Licença

[MIT](LICENSE) — © 2026 João Pedro
