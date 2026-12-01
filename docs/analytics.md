# Analytics de candidaturas

O funil acumula marcos de todas as candidaturas de um candidato. Cada
candidatura conta uma vez por métrica, mesmo quando vários eventos satisfazem
o mesmo critério. O identificador usado na contagem é o da candidatura.

| Campo | Critério |
|---|---|
| `counts.saved` | Candidaturas registradas, incluindo as que já avançaram no funil. |
| `counts.planned` | Candidaturas com pelo menos uma entrada em `planejada` no histórico. |
| `counts.applied` | Candidaturas com `applied_at` preenchido. O fluxo registra a data na primeira transição para `aplicada`. |
| `counts.responded` | Candidaturas enviadas com pelo menos uma entrada em `entrevista`, `oferta` ou `rejeitada` no histórico. |
| `counts.interviewed` | Candidaturas enviadas com pelo menos uma entrada em `entrevista` no histórico. |
| `counts.offered` | Candidaturas enviadas com pelo menos uma entrada em `oferta` no histórico. |

Um encerramento sem resposta registrada mantém os marcos já atingidos. Uma
rejeição anterior ao envio fica fora do cálculo de respostas. A taxa de
resposta mede os desfechos registrados no JobPilot. Contatos que não foram
registrados podem fazer a taxa observada ficar abaixo da taxa real.

| Campo | Fórmula |
|---|---|
| `rates.response` | `counts.responded / counts.applied` |
| `rates.interview` | `counts.interviewed / counts.applied` |
| `rates.offer` | `counts.offered / counts.applied` |

As taxas ficam entre 0 e 1. Uma taxa de 0,6 equivale a 60%. Quando o candidato
ainda não registrou envios, as taxas retornam `null` e as contagens continuam
disponíveis. Quando há envios e o marco ainda não ocorreu, a taxa correspondente
é zero.

## Período e dimensões do painel

O intervalo usa datas UTC, com os dias inicial e final inclusivos. Cada limite
é opcional. O funil e o desempenho selecionam as candidaturas pelo dia de
cadastro (`applications.created_at`) e consideram todos os marcos registrados
dessas candidaturas, inclusive os que ocorreram após o último dia do intervalo.
Assim, os gráficos acompanham a evolução de um mesmo conjunto de candidaturas.

As taxas por fonte e cargo usam os valores de `jobs.source` e `jobs.title`
cadastrados na vaga vinculada. Por competência, a candidatura entra em cada
grupo de requisito obrigatório ou desejável registrado em `job_skills`. Cada
candidatura conta uma vez por grupo. A mesma candidatura pode pertencer a
vários grupos de competência. As taxas usam os envios de cada grupo como
denominador, e o histórico é preservado para candidaturas de vagas arquivadas.

A demanda usa o dia da coleta (`jobs.collected_at`) e conta vagas distintas
por competência registrada. Vagas arquivadas continuam no histórico e
duplicatas confirmadas ficam fora da demanda. O painel destaca as dez
competências com maior contagem. As contagens refletem os requisitos persistidos
na base, inclusive quando eles cobrem apenas parte do catálogo.

Consulte o [contrato HTTP](api.md#analytics) para solicitar o funil e os
indicadores do painel.

## Como ler os gráficos

O exemplo fictício tem oito candidaturas cadastradas e cinco enviadas. Das
cinco enviadas, quatro tiveram resposta, três chegaram a entrevista e uma
chegou a oferta. Isso produz taxas de 80%, 60% e 20%, respectivamente.

O gráfico de demanda mostra SQL em oito vagas coletadas. Em desempenho,
a tabela mostra a quantidade de envios de cada grupo junto das taxas. No
exemplo, os 100% de resposta de **Indicação** correspondem a um único
envio. Use a quantidade de envios para interpretar a taxa de cada grupo.
Ao trocar **Agrupar por** para **Cargo** ou **Competência**, o período
selecionado continua valendo.

![Exemplo fictício de Analytics com cinco envios, quatro respostas e desempenho agrupado por fonte](images/dashboard/analytics.png)
