# F6-GATE — Validação de saída da Fase 6

## Critérios técnicos

A revisão `b180010` de `phase/06-dashboard` inclui F6-T01 a F6-T06, integradas
pelos PRs #67 a #72. A base de integração é `develop` em `448391d`.
[Backlog](../../BACKLOG.md) · [Plano mestre, §11](../../PLANO.md#11-fases-resultados-e-gates-de-saída)

| Critério | Evidência verificada |
|---|---|
| RF-13, painel Streamlit | O painel se conecta ao FastAPI e permite navegar por vagas, ranking, candidaturas, entrevistas e Analytics. Os testes verificam a configuração da URL, a recuperação da conexão, as evidências de matching e as transições de candidatura. [Execução e capturas](../../../README.md#painel-streamlit) · [Testes de conexão](../../../tests/integration/test_dashboard.py) · [Testes das páginas](../../../tests/integration/test_dashboard_pages.py) |
| RF-13, métricas de funil | O painel mostra o funil, a demanda por competência e taxas de resposta, entrevista e oferta por fonte, cargo e competência. Os testes em PostgreSQL verificam contagens sintéticas, isolamento por candidato, limites do período e desfechos posteriores. [Testes da API](../../../tests/api/test_analytics_api.py) · [Teste dos gráficos](../../../tests/integration/test_dashboard_pages.py) |
| Definições das métricas documentadas | O guia descreve fórmulas, denominadores, datas e agrupamentos. O exemplo explica como interpretar as taxas junto ao número de envios, com uma captura do painel real e dados fictícios. [Definições](../../analytics.md) · [Contrato HTTP](../../api.md#analytics) |
| Registro de entrevistas integrado | API e painel registram, consultam, editam e excluem entrevistas no escopo da candidatura. A revisão `000000000011` foi verificada no ciclo de downgrade e upgrade. [Contrato HTTP](../../api.md#entrevistas) · [Testes](../../../tests/api/test_interviews_api.py) |

A suíte local da revisão `b180010` passou com 620 testes no PostgreSQL. O
CI da mesma revisão registrou 616 testes aprovados e quatro omitidos no
Linux, 97,76% de cobertura em `app` e 96,32% nos serviços. Ruff,
formatação e o ciclo da migração também passaram.
[CI da revisão validada](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46744282550)

Execução direta com `gpt-6.2-sol` em esforço médio. O launcher confirmou
o perfil Base e o hook passivo do projeto.

## Integração

- [x] Conferir as seis entregas da fase, o RF-13 e as definições das métricas.
- [x] Abrir com autorização o PR #73 de `phase/06-dashboard` para `develop`. [PR #73](https://github.com/JoaumPdr/jobpilot-ai/pull/73) · [CI do PR](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46745780666)
- [x] Mesclar com histórico em `1ca8b93` em 2026-12-01 às 21h11 UTC após CI verde. [CI em develop](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46746111242)
- [x] Publicar a tag anotada `fase-06` (objeto `6540a82`) com destino em `1ca8b93`, confirmado no GitHub. [Tag publicada](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-06)
