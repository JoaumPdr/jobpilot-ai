# ADR 0015 — Validação técnica independente do candidato à v1.0.0

- Data: 2026-12-17
- Status: aceito pelo proprietário

## Contexto

A [ADR 0011](0011-distribuicao-local-docker-compose.md) definiu a distribuição por Docker Compose e previu uma pessoa externa para validar a instalação limpa. Não há participante disponível. O JP ampliou a F7-T09 para auditar e estabilizar o produto antes da v1.0.0 e autorizou dois ensaios independentes conduzidos por IA.

## Decisão

Preservar o candidato inicial do PR #84. Antes das melhorias, um avaliador com contexto separado deve instalar essa revisão seguindo a documentação pública, em máquina descartável ou ambiente com isolamento equivalente. Após a auditoria e as melhorias, repetir o ensaio no candidato final, em ambiente limpo e com avaliador independente das soluções. Manter a primeira evidência íntegra para comparação.

Preservar os critérios de pré-requisitos, configuração, Docker Compose real, navegador, persistência e recuperação. O host da instalação deve estar livre de Python, uv e PostgreSQL e de qualquer estado do desenvolvimento. O líder guarda as instruções internas. O avaliador recebe URL, SHA, documentação pública, critérios e modelo de registro. [Ficha do ensaio](../tasks/FASE-07/F7-T09-a.md)

## Alternativas consideradas

- Aguardar uma pessoa externa manteria o método anterior, com prazo indeterminado.
- Reusar o host de desenvolvimento deixaria dependências e dados preexistentes influenciarem a instalação.
- Testes de API e simulações seguem úteis para a regressão, mas não exercitam a jornada real no navegador.

## Consequências

A evidência mede reprodutibilidade técnica e dificuldades observadas pelo agente. A compreensão, o aprendizado e a experiência de pessoas usuárias exigem estudo de usabilidade com participantes humanos. A avaliação por IA não estabelece equivalência com esse estudo.

O backlog separa a F7-T09 em seis unidades e mantém o requisito da fonte autorizada e funcional no F7-GATE. Se faltar isolamento, acesso real ou independência, registrar os critérios não executados e as alternativas antes de prosseguir. O gate e os atos de release exigem autorização posterior do proprietário.
