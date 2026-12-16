# ADR 0014 — Quota da fonte compartilhada no PostgreSQL

Decisão aprovada pelo JP em 6 de dezembro de 2026.

## Contexto

O limite da Remotive vale para a instalação. Dois processos da API podem consultar a fonte ao mesmo tempo. Um contador em memória também perderia as tentativas ao reiniciar.

## Decisão

Registrar no PostgreSQL uma linha por fornecedor, com horários das tentativas e fim da espera indicada pelo fornecedor. Cada chamada HTTP, inclusive uma repetição, exige uma reserva confirmada. O bloqueio de linha termina antes do acesso à rede.

## Consequências

Uma falha depois da reserva consome a tentativa. A indisponibilidade do controle de quota impede a consulta daquela fonte. As permissões de uso do conteúdo continuam definidas na [ADR 0013](0013-fontes-locais-por-capacidade.md).

Na Jooble, a reserva é por mercado e impressão digital da chave, com 100 tentativas e renovação à meia-noite UTC. Cada página usa sua própria reserva. Na Adzuna, o identificador da aplicação é resumido para compartilhar os limites configurados entre mercados da mesma conta. A instalação limita as tentativas pelas janelas móveis configuradas e respeita as pausas pedidas pelo fornecedor. Os limites de cada fonte são independentes. [Configuração](../job-sources-setup.md)
