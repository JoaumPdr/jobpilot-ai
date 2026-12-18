# Contribuir com o JobPilot AI

Comece pelo [guia de desenvolvimento](docs/desenvolvimento.md). Use `uv sync`, PostgreSQL de desenvolvimento e dados fictícios. Antes de propor uma mudança, consulte o [backlog](docs/BACKLOG.md) e o [estado da fase](docs/STATUS.md). [English project overview](README.en.md)

## Relatos e propostas

Para um problema comum, informe a revisão, o sistema, as versões das ferramentas, a ação executada e o resultado esperado e observado. Use um exemplo fictício e expurgue logs, capturas e anexos. Nunca publique tokens, arquivos `.env`, currículos, dumps ou dados pessoais. [Issues do projeto](https://github.com/JoaumPdr/jobpilot-ai/issues)

Se o problema envolve exposição de dados ou uma vulnerabilidade, converse em privado com o mantenedor antes de compartilhar detalhes. Envie inicialmente um resumo e confirme um canal privado para as evidências. [Orientações de segurança](docs/security.md)

## Pull requests

1. Escolha a branch da fase indicada no STATUS e crie uma branch de tarefa. Use o [guia de Git](docs/GUIA_DOCS_E_GIT.md) para nomes, commits e integração.
2. Execute as verificações do [guia de desenvolvimento](docs/desenvolvimento.md#testes-e-qualidade). Atualize a documentação afetada e inclua a evidência no PR.
3. Abra o PR para a branch da fase, indique a tarefa e preencha o [modelo](.github/PULL_REQUEST_TEMPLATE.md). A integração depende dos critérios e do CI.

Mantenha a discussão respeitosa e focada no trabalho. Registre divergências técnicas com evidências. Se uma conduta precisar de intervenção, procure o mantenedor em privado.

## Manutenção dos READMEs

Revise [README.md](README.md) e [README.en.md](README.en.md) no mesmo PR quando mudar status, roadmap, pré-requisitos, URLs, limites do pacote, capturas, arquitetura, princípios ou licença. As duas entradas apontam para os mesmos guias em PT-BR. Atualize o procedimento na sua fonte e confirme os links nas duas entradas.

Preserve os roteiros já citados no relatório, nos ADRs e nas fichas. Quando um trecho mudou de lugar, mantenha uma referência resolvível. Use um SHA completo para evidência histórica que precisa mostrar uma versão anterior.

Para retomar o trabalho de agentes, leia [AGENTS.md](AGENTS.md), o [STATUS](docs/STATUS.md) e as [instruções da Alethe](docs/ALETHE_INSTRUCOES.md).
