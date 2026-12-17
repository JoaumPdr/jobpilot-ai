# Changelog

## Em desenvolvimento

### Adicionado

- Distribuição local por Docker Compose com migração automática, PostgreSQL persistente e FastAPI e Streamlit acessíveis pelo navegador local. [Instalação](README.md#distribuição-local-com-docker-compose)
- Busca externa por fonte no Streamlit via FastAPI, com atribuição e link original. Jooble e Adzuna usam credenciais próprias. A Jooble permite salvar anúncios escolhidos no catálogo pessoal e excluir o conteúdo preservando o histórico. [Guia de configuração](docs/job-sources-setup.md)
- Procedimento para criar um backup do PostgreSQL fora dos contêineres e restaurá-lo em um projeto com volume vazio. [Backup e restauração](docs/backup-restauracao.md)

### Alterado

- Configuração inicial do pacote com senha do PostgreSQL montada como segredo e mensagens que identificam variáveis ausentes ou inválidas. A primeira execução pode usar o catálogo e as candidaturas com a IA desativada. [Configuração](README.md#instalar-e-configurar)
- Limites de upload de CSV e controles de origem no navegador. A regressão passou a cobrir o fluxo de ponta a ponta e os cenários de desempenho do catálogo e da importação. [Segurança](docs/security.md) · [Validação da Fase 7](RELATORIO.md#síntese-do-candidato-a-release)

## [fase-06] — Dashboard e analytics — 2026-12-01

### Adicionado

- Painel Streamlit para consultar vagas, explicar o ranking e acompanhar candidaturas com histórico e transições validadas pela API.
- Métricas de funil, demanda por competência e taxas de resposta, entrevista e oferta por fonte, cargo ou competência, com filtro por período.
- Registro e visualização de entrevistas vinculadas às candidaturas.
- Capturas do painel com dados fictícios e exemplo para interpretar as taxas. [Painel](README.md#capturas-do-painel) · [Definições](docs/analytics.md)

## [fase-05] — Assistente de currículo — 2026-12-01

### Adicionado

- Currículo estruturado a partir do texto base, com IDs estáveis, linhas de origem e confirmação explícita da revisão.
- Sugestões geradas localmente com citação literal e verificação determinística. A criação do rascunho recusa propostas sem respaldo no trecho.
- Histórico de versões com diff e decisão explícita de aprovar ou rejeitar. A exportação em Markdown entrega o conteúdo armazenado da versão aprovada.
- Roteiro de uso no Swagger UI e teste integrado em PostgreSQL com provedor simulado. [Roteiro](README.md#revisar-a-estrutura-do-currículo-base) · [Contrato HTTP](docs/api.md#versões-de-currículo)

## [v0.1.0] — MVP da Fase 4 — 2026-11-27

### Adicionado

- Pipeline local em LangGraph para importar vagas de um CSV, aplicar filtros e calcular o matching. A análise opcional usa até dez vagas por lote com score ≥ 0,80.
- Execução e consulta pela API com um UUID por lote. O PostgreSQL guarda o progresso por etapa para permitir a retomada. Em caso de falha parcial, a resposta identifica os erros por vaga e preserva os resultados disponíveis. [Rotas do pipeline](docs/api.md#pipeline)
- Lista de recomendações para revisão humana. O usuário escolhe quais vagas salvar. [Exemplo completo](README.md#executar-um-lote-pela-api) · [Evidências dos dez critérios do MVP](docs/tasks/FASE-04/F4-T08.md#evidências-dos-dez-critérios)

## [fase-03] — 2026-11-25

### Adicionado

- Interface de provedores LLM com adaptador falso para testes e Ollama local sob demanda.
- Análise de vaga com prompts versionados, entrada delimitada, validação de evidências e uma tentativa de reparo para saída inválida ou vazia.
- Cache de análises validadas em PostgreSQL e registro de tokens, custo estimado e latência por chamada.
- Avaliação comparativa no golden set com custo e latência por vaga e um funil para análise local. O matching determinístico segue como padrão.

## [fase-02] — 2026-11-24

### Adicionado

- Taxonomia versionada de 184 habilidades e extração de requisitos com aliases em inglês e português, tipo e evidências da descrição.
- Filtros eliminatórios por modalidade, localização, empresa e habilidades obrigatórias, aplicados antes do cálculo do score.
- Score determinístico explicável e versionado, com cálculo, detalhe persistido e ranking filtrável pela API.
- Golden set de 34 vagas expurgadas e rotuladas, avaliação offline reproduzível e roteiro de matching pelo Swagger UI.

## [fase-01] — 2026-11-19

### Adicionado

- Cadastro e edição do perfil com preferências, habilidades e experiências.
- Cadastro manual e importação de vagas por CSV com relatório por linha, reimportação idempotente e revisão de duplicatas.
- Listagem de vagas com filtros combináveis e paginação. Vagas arquivadas e duplicatas confirmadas ficam ocultas por padrão.
- Arquivamento de vagas e acompanhamento de candidaturas com atalho para salvar, validação de transições e histórico.
- Teste de ponta a ponta em PostgreSQL e limites de cobertura no CI de 70% global e 85% nos serviços.
- Roteiro prático no README e referências do contrato HTTP e do modelo de dados.

## [fase-00] — 2026-11-14

### Adicionado

- Estrutura inicial da API FastAPI com verificação de saúde, PostgreSQL via Docker Compose e migrações Alembic.
- Ambiente gerenciado com `uv`, validações locais, GitHub Actions e documentação de arquitetura e privacidade.

[fase-06]: https://github.com/JoaumPdr/jobpilot-ai/tree/fase-06
[fase-05]: https://github.com/JoaumPdr/jobpilot-ai/tree/fase-05
[fase-03]: https://github.com/JoaumPdr/jobpilot-ai/tree/fase-03
[fase-02]: https://github.com/JoaumPdr/jobpilot-ai/tree/fase-02
[fase-01]: https://github.com/JoaumPdr/jobpilot-ai/tree/fase-01
[fase-00]: https://github.com/JoaumPdr/jobpilot-ai/tree/fase-00
