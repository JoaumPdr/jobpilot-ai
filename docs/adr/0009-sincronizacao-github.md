# ADR 0009 — GitHub como remoto e fonte da verdade
- Data: 2026-11-14
- Status: aceito

## Contexto
O projeto precisa de um repositório remoto para backup, colaboração e CI. É necessário definir a estratégia de sincronização com o GitHub.

## Decisão
O repositório remoto no GitHub (`JoaumPdr/jobpilot-ai`) é o **backup e a fonte da verdade** do projeto. Operado pelo MCP do GitHub no VS Code (repositório, branches, PRs, CI) e pelo git local (commits e push). Push após cada commit significativo; nenhum trabalho confirmado fica só local; sem force push em branches compartilhadas; tags publicadas no remoto.

O projeto começou em um repositório privado. Em 4 de dezembro de 2026, o JP confirmou que a visibilidade pública observada no GitHub era intencional e autorizou publicar a F7-T01 nesse repositório. [Revisão de segurança e privacidade](../security.md)

Em 6 de dezembro de 2026, o JP autorizou encerrar a preservação de
`phase/00-fundacao` e antecipar a limpeza das branches da F7-T01 e F7-T02.
Suas pontas `0a40d79`, `5b8aed2` e `08dbac3` estavam integradas. A tag
`fase-00` preserva a fundação e a branch da Fase 7 preserva os merges
dos PRs #75 e #76. A autorização abrangeu essas referências e a lista
auditada de 47 branches, com verificação local e remota por ponta.

## Alternativas consideradas
- **Git local apenas:** Sem backup, sem CI, sem possibilidade de colaboração.
- **GitLab/Bitbucket:** Funcionariam, mas o JP já tem conta e MCP configurado no GitHub.

## Consequências
- Melhorias: Backup contínuo, CI automático, PRs para revisão, tags para retorno rápido a versões boas.
- Piores: Dependência de conta GitHub; credenciais nunca entram em arquivos, URLs do remoto ou commits.
- Proteções: Branches `main` e `develop` devem ter proteção (PR obrigatório, CI verde) — se não disponível no plano, seguir por disciplina e registrar no STATUS.md.
