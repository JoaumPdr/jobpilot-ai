# F5-GATE — Validação de saída da Fase 5

## Critérios técnicos

A revisão `8671d1d` de `phase/05-assistente-curriculo` inclui as seis
tarefas da fase. A base de integração é `develop` em `b2f34aa`.
[Backlog](../../BACKLOG.md) · [Plano mestre, §11](../../PLANO.md#11-fases-resultados-e-gates-de-saída)

| Critério | Evidência verificada |
|---|---|
| RF-12, sugestões com evidência | A API parte da revisão confirmada, confere o ID e a citação literal de cada proposta e apresenta as linhas de origem para revisão. [Geração de sugestões](../../llm-strategy.md#sugestões-de-currículo) · [Teste integrado](../../../tests/integration/test_resume_workflow.py) |
| Validador anti-invenção ativo | O serviço sinaliza propostas só parcialmente respaldadas. Os testes marcaram as oito alterações sintéticas do conjunto da F5-T03. No fluxo integrado, a API recusa a seleção que acrescenta um fato e conserva o histórico vazio. [Validador](../../../app/services/resume_validation.py) · [Teste da F5-T03](../../../tests/api/test_resume_suggestions_api.py) · [Teste integrado](../../../tests/integration/test_resume_workflow.py) |
| Aprovação explícita e exportação | Toda versão nasce como rascunho. As decisões preservam o conteúdo e o diff, e o download retorna `409` para rascunhos ou versões rejeitadas. O fluxo integrado verifica os bytes do Markdown após a aprovação. [Testes de versões](../../../tests/api/test_resume_versions_api.py) · [Contrato HTTP](../../api.md#versões-de-currículo) |

Os 589 testes locais passaram em PostgreSQL. Ruff, formatação, OpenAPI,
tipagem dos módulos de currículo e sincronização do lock também passaram.
O CI de `8671d1d` registrou 585 testes aprovados e quatro omitidos,
cobertura de 97,57% em `app` e 96,14% nos serviços, e o ciclo da migração
`000000000010`. [CI da revisão validada](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46709899084)

Execução direta com `gpt-6.2-sol` em `high`. O launcher confirmou a
política Base e o hook passivo do projeto.

## Integração

- [x] Conferir F5-T01 a F5-T06, o RF-12, o bloqueio de fatos novos e a exportação.
- [x] Abrir com autorização do JP o PR #65 para `develop` e conferir o CI da revisão `4848486`. [PR #65](https://github.com/JoaumPdr/jobpilot-ai/pull/65) · [CI do PR](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46714618988)
- [x] Mesclar com histórico em `fefebcc` em 1º de dezembro de 2026 às 18h27 UTC, após o CI verde. O CI do merge confirmou testes, cobertura e migração. [CI em develop](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46714884315)
- [x] Publicar a tag anotada `fase-05` (objeto `e65a365`). O GitHub confirmou o destino `fefebcc`. [Tag publicada](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-05)
