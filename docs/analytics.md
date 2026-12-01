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

Consulte o [contrato HTTP](api.md#analytics) para ver como solicitar o funil.
