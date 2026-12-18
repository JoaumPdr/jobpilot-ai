# Desenvolvimento do JobPilot AI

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
[Estratégia LLM](llm-strategy.md)

## Configuração das fontes de vagas

Hoje você pode cadastrar vagas manualmente ou importar uma planilha CSV. Essas opções funcionam na sua instalação sem conta externa, chave ou assinatura paga. [Como cadastrar e importar vagas](uso.md#fluxo-da-fase-1)

Abra **Vagas → Fontes externas** para buscar na Remotive, configurar uma chave regional da Jooble ou conferir o acesso da sua conta Adzuna. Na Jooble, use **Salvar esta vaga** para guardar somente o anúncio escolhido. O botão **Acompanhar candidatura** no catálogo vincula a vaga ao perfil selecionado. [Guia de configuração das fontes](job-sources-setup.md)

| Fonte | Cobertura | Cadastro e credenciais | Acesso gratuito e limites |
|---|---|---|---|
| Remotive | Vagas remotas internacionais, com possíveis restrições de país | API pública sem cadastro ou chave. Busca real e exibição no painel verificadas | Atraso de 24 h. A Remotive recomenda até quatro consultas diárias. [Documentação e limites](https://github.com/remotive-com/remote-jobs-api) |
| Jooble | Vagas por país, com Brasil como padrão | Chave pessoal do domínio do mercado escolhido | 100 requisições por chave e país por dia. Renovação à meia-noite UTC. [Cadastro brasileiro](https://br.jooble.org/api/about) · [Condições e limites](https://help.jooble.org/en/support/solutions/articles/60001448238-rest-api-documentation) |
| Adzuna | Vagas por mercado, incluindo o Brasil | Conta de desenvolvedor com identificador da aplicação (App ID) e chave (App Key) | A busca pessoal é prevista nos termos. O acesso gratuito é para avaliação. Consulte o limite e os planos da sua conta. [Criar conta](https://developer.adzuna.com/signup) · [Termos](https://developer.adzuna.com/docs/terms_of_service) |

As integrações Jooble e Adzuna foram exercitadas com respostas simuladas. A validação real requer uma credencial própria da Jooble ou uma conta Adzuna com acesso confirmado ao mercado e às operações descritas no guia.

O JobPilot AI tem distribuição oficial gratuita e não comercial. Cada pessoa executa o cliente no próprio computador. A licença MIT permite reutilizar o código. Cada fornecedor define os direitos sobre seus anúncios, as condições de exibição e os limites de acesso, que podem mudar. A distribuição do aplicativo não inclui um banco público de vagas. [Licença do código](../LICENSE)

Nas integrações autenticadas, você obterá suas próprias credenciais no site do fornecedor e as configurará na instalação local. É isso que significa **BYOK**. A instalação usará a chave diretamente com o serviço escolhido e as consultas consumirão a quota da sua conta. Guarde suas chaves em local privado. O projeto não fornece chaves compartilhadas nem opera um servidor de coleta.

### Primeira busca na Remotive

1. Inicie a [distribuição Docker Compose](instalacao-local.md#distribuição-local-com-docker-compose) ou siga a seção [Execução](#execução) para aplicar as migrações e subir a API no host.
2. No `.env`, defina `REMOTIVE_ENABLED=true`. Reexecute o `up` da distribuição ou reinicie a API de desenvolvimento para aplicar o ajuste. A fonte vem desligada e dispensa cadastro e chave.
3. No painel, abra **Vagas → Fontes externas**, confira se a Remotive aparece como disponível e preencha as palavras-chave, a categoria ou a empresa. Escolha o máximo de resultados e clique em **Buscar nas fontes**. Cada envio autorizado consome uma tentativa. [Painel no fluxo de desenvolvimento](#painel-streamlit)
4. Confira a contagem de vagas exibidas e de anúncios descartados. Use **Abrir anúncio na Remotive** para acessar a origem. Ao atualizar ou sair da tela, os anúncios são descartados. A parte da busca que falhar terá uma mensagem própria.

Para fazer a mesma busca pela API, abra `http://127.0.0.1:8000/docs`, selecione **POST /sources/search → Try it out** e envie o corpo abaixo.

```json
{"sources":["remotive"],"query":{"search":"python","limit":5}}
```

Confira o crédito à Remotive e abra o anúncio pelo campo `url`. As vagas chegam com atraso de 24 horas. O campo `location` indica a região elegível quando informada pelo fornecedor. Se `items` estiver vazio, confira também o contador `rejected`.

A instalação admite duas tentativas por minuto e quatro em uma janela móvel de 24 horas. Para reduzir o limite diário, ajuste `REMOTIVE_DAILY_LIMIT` entre 1 e 4. O timeout padrão é de 5 segundos (`REMOTIVE_TIMEOUT`). O padrão de `REMOTIVE_RETRIES` é 0 e o máximo é 1. A tentativa adicional também consome quota. Para desativar a busca, defina `REMOTIVE_ENABLED=false` e reinicie a API. [Respostas e diagnóstico](api.md#busca-em-fontes-externas)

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
lateral. O UUID é retornado no [cadastro do candidato](api.md#post-candidates).
No ranking, selecione uma vaga para ver o cálculo e as evidências. Em
candidaturas, selecione um registro para ver o histórico e escolha um dos
próximos status apresentados pela API. [Fluxo de cadastro e candidaturas](uso.md#fluxo-da-fase-1)

Na mesma candidatura, a seção **Entrevistas** permite registrar o tipo,
o horário em UTC, observações e resultado. Selecione um registro para
editar ou excluir. [Contrato de entrevistas](api.md#entrevistas)

Em **Analytics**, informe o mesmo UUID e, se quiser limitar o período,
preencha a data inicial, a final ou ambas. O painel mostra o funil, as
competências mais demandadas e as taxas de resposta, entrevista e oferta
por fonte, cargo ou competência. [Definições e datas das métricas](analytics.md#período-e-dimensões-do-painel)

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
└── README.md · README.en.md · RELATORIO.md · Technical_Architecture.md · CHANGELOG.md
```
