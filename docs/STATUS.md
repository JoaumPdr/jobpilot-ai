# JobPilot AI — STATUS (estado vivo)

> Vira `docs/STATUS.md`. **Atualizar ao final de toda sessão** (e após cada tarefa concluída).
> Objetivo: qualquer agente ou pessoa retoma o trabalho em menos de 2 minutos lendo só este arquivo.
> Só o Orquestrador (ou o agente único) edita este arquivo.

---

## 1. Retomada rápida

| Campo | Valor |
|-------|-------|
| **Última atualização** | 2026-12-18 (UTC) |
| **Fase atual** | Fase 7 — Hardening e release |
| **Branch base para retomada** | `phase/07-hardening-release`, criada de `develop` em `b83ca6b` |
| **Última tarefa integrada** | [F7-T09-b — Auditoria integral pré-release](tasks/FASE-07/F7-T09-b.md), em `86e52d9` pelo [PR #87](https://github.com/JoaumPdr/jobpilot-ai/pull/87). |
| **Tarefa atual** | [F7-T09-c — Documentação pública e contribuição](tasks/FASE-07/F7-T09-c.md), iniciada em `docs/f7-t09-c-documentacao-publica` a partir de `b8dccf4`. |
| **Estado** | O inventário B01–B10 está na fase. A instalação pelo roteiro público (B03) e a recuperação integral na sequência independente (B04) continuam bloqueando a prontidão para release. [Evidências e plano](tasks/FASE-07/F7-T09-b.md) |
| **Último merge de fase** | `1ca8b93` em `develop` pelo PR #73 |
| **Suíte de partida** | F7-T09-c em `b8dccf4`, base conferida com o GitHub. `uv sync` e `uv run pytest` aprovados, 683 testes em 128,05 s e quatro avisos conhecidos do FastAPI. |
| **CI da F7-T02** | Aprovado na revisão `08dbac3` e no merge `c9f1dad`. [CI do PR](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/47674740055) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/47674889394) |
| **CI do MVP v0.1.0** | [CI em develop](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/45919679044) · [CI em main](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/45919956283) |
| **Repositório remoto** | `https://github.com/JoaumPdr/jobpilot-ai` |
| **Base para as próximas alterações** | Ponta sincronizada de `phase/07-hardening-release`, após o merge da auditoria em `86e52d9`. |
| **Branch da última tarefa integrada** | `docs/f7-t09-b-auditoria-pre-release` |
| **Último merge de fase no remoto** | Fase 6, em 2026-12-01 às 21h11 UTC em `develop`. [PR #73](https://github.com/JoaumPdr/jobpilot-ai/pull/73) |
| **Tags e release** | [`fase-06`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-06) → `1ca8b93` · [`fase-05`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-05) → `fefebcc` · [MVP `v0.1.0`](https://github.com/JoaumPdr/jobpilot-ai/releases/tag/v0.1.0) → `b36000c` |
| **GitHub** | O conector conferiu issues, PRs, fase e CI. A integração usou o `gh` autorizado após o 403 na abertura anterior. [PR #87](https://github.com/JoaumPdr/jobpilot-ai/pull/87) · [CI do PR](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/50323398978) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/50323781555) |

### Próxima ação exata (uma frase, imperativa)

> Confira o CI do PR da [F7-T09-c](tasks/FASE-07/F7-T09-c.md), integre a documentação na fase e aguarde autorização da F7-T09-d.

---

## 2. O que foi feito na última sessão

- **F7-T09-c documentada.** Sol em esforço alto, perfil Base confirmado e execução direta. Os READMEs bilíngues, os guias e a arquitetura renomeada foram revisados. Os quatro diagramas renderizaram. O JP autorizou os controles manuais do B02 e a correção dos dois destinos movidos, confirmados na repetição. Para a F7-T09-d recomenda-se Astra em esforço alto pela validação da subida, da jornada e da preservação dos dados.

- **F7-T09-b auditada.** GPT-6.2 Astra em esforço alto, perfil Base confirmado, execução direta. Dez itens documentados com evidência e destino. O JP reservou a correção do estado público dos ensaios para c e a automação dos hooks para e, autorizando os controles manuais antes de cada commit e push da auditoria. B03 e B04 seguem abertos para a prontidão. Para c, recomenda-se Sol em esforço alto pela revisão bilíngue e rastreabilidade dos links.

- **F7-T09-b integrada.** O PR #87 integrou `2d45523` na fase em `86e52d9`. A regressão local de entrega passou com 683 testes e quatro avisos conhecidos. Os controles de pré-push aprovaram os 388 unitários, lint, formato, lock, tamanho dos arquivos, diff e varredura de segredos do commit enviado. A branch local da fase avançou por fast-forward.

- **F7-T09-a integrada.** O PR #86 foi mesclado com histórico em `56b324e` às 06h35min56s UTC de 18 de dezembro de 2026. A branch local da fase avançou por fast-forward. O líder usou GPT-6.2 Sol em esforço alto e perfil Base, com integração direta. [PR #86](https://github.com/JoaumPdr/jobpilot-ai/pull/86) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/50241273449)

- **Relato inicial encerrado pelo JP.** Os 19 critérios foram consolidados com resultados, tempos e causas de bloqueio. O líder usou GPT-6.2 Sol em esforço alto e realizou o fechamento diretamente. Para a F7-T09-b, quando autorizada, recomenda-se GPT-6.2 Astra em esforço alto pela revisão de arquitetura, segurança e prontidão. [Relato final](tasks/FASE-07/F7-T09-a.md#encerramento-do-relato-inicial--2026-12-18)

- **Nova evidência do critério 15 classificada.** O mesmo avaliador confirmou a persistência na cópia e manteve bloqueado o 16 da sequência original. A política Base foi confirmada. O líder e o worker usaram GPT-6.2 Sol em esforço alto, com o worker no tier `standard` e no perfil MXC. A Alethe reportou consumo acima do orçamento da rodada. [Decisão e consumo](tasks/FASE-07/F7-T09-a.md#classificação-da-nova-evidência--2026-12-18)

- **Persistência verificada na cópia reativada.** A VM original permaneceu parada e o controlador reativou uma cópia do disco com o mesmo SHA e volume. O Swagger devolveu o UUID do cadastro e o catálogo local exibiu a vaga 18,60 s após o clique no Edge. A execução foi direta. [Recibos e captura](tasks/FASE-07/F7-T09-a.md#verificação-na-cópia-reativada--2026-12-18)

- **F7-T09-a reconciliada até o critério 15.** O mesmo avaliador classificou os recibos de conexão, cadastro, catálogo e tentativa após o reinício. A verificação do critério 15 aguarda nova autorização. `check-session` confirmou o perfil Base e o líder usou GPT-6.2 Sol em esforço alto. A rodada do avaliador foi de somente leitura, tier `standard`, com o mesmo modelo e esforço. O total informado ultrapassou o orçamento de tokens da rodada. [Evidências](tasks/FASE-07/F7-T09-a.md#classificação-do-avaliador--2026-12-18)

- **Subida assistida e primeira rodada de navegador.** O override de 45 s e 6 min ficou na VM. O mesmo avaliador classificou os recibos. O painel permaneceu em carregamento no Edge e o Swagger retornou HTTP 422 no cadastro fictício. As duas falhas originais do Compose continuam registradas. [Evidências](tasks/FASE-07/F7-T09-a.md)

- **Diagnóstico da API concluído na VM.** O Uvicorn iniciou e `/health` respondeu `healthy`. A sonda Python original passou manualmente, mas o limite de 5 s do Docker fez o contêiner permanecer `unhealthy`. O teste assistido condicionado à saúde do contêiner não foi iniciado. [Evidências](tasks/FASE-07/F7-T09-a.md#diagnóstico-autorizado-da-api)

- **Repetição do Compose interrompida.** O comando original foi repetido na mesma VM e no mesmo volume. O PostgreSQL ficou saudável, a migração concluiu e as sondagens da API expiraram. Nenhuma ação de navegador foi iniciada. [Recibo e evidências](tasks/FASE-07/F7-T09-a.md#repetição-autorizada-da-inicialização)

- **F7-T09-a avançou até a primeira inicialização.** Rede da VM corrigida e A1 passou após o socket ficar disponível. B1 confirmou o SHA, B2 configurou a instalação e B3 construiu a imagem. O PostgreSQL ficou saudável depois que `up` retornou erro. [Ficha e evidências](tasks/FASE-07/F7-T09-a.md#primeira-inicialização-na-vm)

- **F7-T09-a iniciada com avaliador isolado.** O perfil MXC negou a leitura externa na prova do worker. O avaliador Sol em esforço alto, tier `standard`, leu somente o material público do candidato e conduziu o roteiro inicial. A instalação dos pacotes A1 foi exercitada. O erro de rede do OpenRC bloqueou a inicialização do Docker e interrompeu o lote.

- **Infraestrutura da F7-T09-a verificada.** A VM Alpine iniciou sem Python, uv ou PostgreSQL. O controlador entrou por SSH e abriu uma página neutra no navegador com perfil novo. O terminal e o túnel são locais. A pasta autorizada passou no launcher, mas o perfil padrão do worker mantém leitura do checkout. O MXC avulso demonstrou a restrição necessária. Nenhum worker executou. [Evidências](tasks/FASE-07/F7-T09-a.md)

- **F7-T09-a interrompida na preparação.** O SHA e o README público conferiram. A prova do QEMU funcionou com TCG. A validação do plano externo retornou código 2. Sol em esforço alto e perfil Base foram confirmados. A configuração da pasta externa depende da decisão do JP. Nenhum worker foi iniciado. [Evidências](tasks/FASE-07/F7-T09-a.md)

- **Replanejamento da F7-T09 integrado.** O PR #85 foi mesclado com histórico às 15h33 UTC de 17 de dezembro de 2026. A branch local da fase avançou por fast-forward. Integração direta com GPT-6.2 Sol em esforço alto e política Base confirmada. Recomenda-se manter Sol em esforço alto na liderança do ensaio inicial. O avaliador independente usará tier `standard` com o modelo e o esforço conferidos pelo launcher.

- **F7-T09 replanejada.** JP aprovou a [ADR 0015](adr/0015-validacao-tecnica-independente.md) e a execução de uma unidade por autorização. Líder confirmado nos metadados do turno como GPT-6.2 Astra, esforço alto, política Base `passive-observed`, execução direta. O próximo ensaio requer um avaliador independente GPT-6.2 Sol, esforço alto.
- **F7-T09 preparada.** A base `1cbf124` e o candidato `4d5118c` foram conferidos. O launcher confirmou a política Base e o líder usou `gpt-6.2-sol` em esforço alto, com execução direta. A ficha fixa a revisão e indica as evidências que o participante deve registrar. [Ficha](tasks/FASE-07/F7-T09.md)
- **F7-T05 integrada.** O PR #84 foi mesclado com histórico em `4d5118c` às 03h55 UTC de 17 de dezembro de 2026. O CI passou no PR e no merge. A branch local da fase avançou por fast-forward. [PR #84](https://github.com/JoaumPdr/jobpilot-ai/pull/84) · [Ficha](tasks/FASE-07/F7-T05.md#integração)
- **F7-T05 validada localmente.** O README ganhou pré-requisitos operacionais, revisão do candidato e critérios verificáveis de inicialização. Design, relatório e changelog descrevem as entregas da Fase 7. A triagem Alethe usou um worker Codex de tier `cheap`. Configuração do Compose, links e 683 testes passaram. [Ficha](tasks/FASE-07/F7-T05.md#validação-local)
- **F7-T08 integrada.** O PR #83 foi mesclado com histórico em `7f5250a` às 03h23 UTC de 17 de dezembro de 2026. O CI do PR e o do merge passaram. A branch local da fase avançou por fast-forward. [PR #83](https://github.com/JoaumPdr/jobpilot-ai/pull/83) · [Ficha](tasks/FASE-07/F7-T08.md#integração)
- **F7-T08 validada localmente.** O guia de backup foi exercitado com projetos separados. O volume da origem sobreviveu à recriação, e a recuperação em banco vazio devolveu os mesmos registros anteriores ao backup. A regressão aprovou 683 testes. A Alethe usou um revisor Codex de tier `standard` e os cinco apontamentos foram incorporados. [Ficha](tasks/FASE-07/F7-T08.md#validação-local)
- **F7-T07 integrada.** O PR #82 foi mesclado com histórico em `31be5c4` às 02h59 UTC de 17 de dezembro de 2026. O CI passou no PR e no merge. A branch local da fase avançou por fast-forward. [PR #82](https://github.com/JoaumPdr/jobpilot-ai/pull/82) · [Ficha](tasks/FASE-07/F7-T07.md#integração)
- **F7-T07 validada localmente.** O launcher confirmou o perfil Base e a execução direta usou `gpt-6.2-sol` em esforço alto. A correção codifica os espaços da senha na URL usada pelo Alembic e pela API. A suíte com 683 testes, Ruff, formatação, Pyright e lockfile passaram. [Ficha com a validação do Compose](tasks/FASE-07/F7-T07.md#validação-local)
- A F7-T06 foi integrada pelo PR #81 em `24dd262` após o CI passar. A branch local da fase avançou por fast-forward. Para a F7-T07, recomenda-se `gpt-6.2-sol` em esforço alto para revisar configuração, validação e proteção de credenciais.
- A F7-T06 reuniu os serviços em Docker Compose e foi validada em volume vazio. O Chrome exibiu a saúde da API e uma vaga criada pela API. O teste negativo confirmou que a falha de migração bloqueia a inicialização. [Ficha](tasks/FASE-07/F7-T06.md)
- A F7-T03-e foi integrada pelo PR #80 em `bb75adc`. A branch local da Fase 7 avançou por fast-forward até o merge. A F7-T04 permanece integrada pelo PR #79 e foi exercitada na regressão completa. Para a F7-T06, recomenda-se `gpt-6.2-sol` em esforço alto para a integração de inicialização da API, do painel e do PostgreSQL.
- A F7-T03-e reaproveitou os adaptadores Jooble e Adzuna, aplicou a permissão de salvamento seletivo Jooble e completou os estados e o fluxo do painel. O teste real Remotive retornou HTTP 200 com uma vaga, atribuição e link original no Streamlit, sem gravar anúncio ou lote. [Ficha](tasks/FASE-07/F7-T03-e.md)
- A base da Fase 7 estava limpa e sincronizada com o GitHub em `8d0114d`, commit de documentação posterior ao merge `24acb36`. O launcher confirmou a política Base da sessão. O prompt produziu o aviso passivo. A reprodução no PowerShell confirmou o UserPromptSubmit em 1,50 s e cinco PostToolUse concorrentes abaixo de 2,20 s.

- A F7-T04 passou com 650 testes em PostgreSQL. O cenário da importação ao funil no Streamlit usa LLM simulado e verifica a revisão humana do currículo e da candidatura. A cobertura atingiu 97,74% na aplicação e 96,23% nos serviços. [Ficha](tasks/FASE-07/F7-T04.md)
- O cenário foi publicado em `6d0ed9e`. Após o HTTP 403 do conector, JP autorizou o `gh` para abrir o PR da F7-T04, acompanhar o CI e mesclar após aprovação. [Branch da F7-T04](https://github.com/JoaumPdr/jobpilot-ai/tree/test/f7-t04-fluxo-completo)

- F7-T03-d publicada em `72255b2`, com 650 testes aprovados, quatro avisos conhecidos do FastAPI e as metas de cobertura e desempenho atendidas. O conector retornou HTTP 403 ao abrir o PR. JP autorizou o `gh` para abrir o PR da F7-T03-d, acompanhar o CI e mesclar com a verificação aprovada. [Validação](tasks/FASE-07/F7-T03-d.md#validação-local)

- F7-T03-b e c foram publicadas separadamente, com busca real bloqueada. As suítes passaram com 655 testes na Jooble e 656 na Adzuna, ambas com quatro avisos conhecidos. JP autorizou a F7-T03-d apenas com a Remotive disponível no painel. [Jooble](https://github.com/JoaumPdr/jobpilot-ai/commit/063d772) · [Adzuna](https://github.com/JoaumPdr/jobpilot-ai/commit/e521f2c)

- **F7-T03-a validada localmente.** O JP autorizou a migração da quota. O modelo usa a diretiva de nome de tabela de `Base`. A busca Remotive descarta itens inválidos e apresenta as vagas válidas com atribuição. O ciclo de migração, os limites sob concorrência e os retries passaram em PostgreSQL. Suíte completa de 648 testes, quatro avisos conhecidos, Ruff, formatação, Pyright e lock aprovados. A cobertura atingiu 97,74% na aplicação e 96,23% nos serviços. Execução direta com o perfil Base do projeto. [Medições do RNF-09](tasks/FASE-07/F7-T03-a.md#execução) · [Quota](adr/0014-quota-das-fontes.md)

- **F7-T03-a em andamento.** O serviço devolveu uma vaga sintética com atribuição sem acionar os consumidores de dados. A importação autorizada usou lote `api` e a repetição contou uma duplicata. Duas fontes com a mesma URL produziram uma vaga. Somente o primeiro lote ficou vinculado à vaga. A persistência real segue bloqueada. Execução direta com `gpt-6.2-astra` em esforço alto e perfil Base do projeto. [Ficha e decisão pendente](tasks/FASE-07/F7-T03-a.md#primeira-verificação)
- **Validação do ciclo.** 633 testes passaram em PostgreSQL, com os quatro avisos conhecidos do FastAPI. Ruff, formatação e Pyright aprovados nos arquivos alterados. Com 10 mil vagas, a primeira página levou 33,75 ms e a página filtrada profunda 59,57 ms, com um SELECT cada. A importação CSV de 5 mil vagas levou 3,42 s e fez 20 consultas de pré-carga.

- **Marco A validado em 2026-12-06 (UTC).** Na sessão `01a24c88-7ca6-7632-82bf-f2755cfc3633`, o primeiro prompt produziu o aviso passivo às 18h05. `Get-Location` confirmou a raiz do checkout e `check-session` retornou 0 no contexto do usuário, com perfil `base` e estado `passive-observed`. Na sessão `01a24c8b-a76d-7373-b44a-57c9ad683b88`, iniciada pelo launcher, o Codex informou `completed` para UserPromptSubmit às 18:09:14 (1,246 s, aviso passivo) e PostToolUse após `Get-Location` às 18:09:18 (0,934 s, saída vazia). O registro mostrou os dois handlers de origem `user` como `trusted`, com prazos de 10 e 20 s, respectivamente.
- **Repetição sob concorrência.** Na sessão `01a24c8c-5f89-7e70-b623-90904c92cc1f`, o launcher carregou o mesmo registro. O prompt concluiu às 18:10:01. As cinco leituras simultâneas cobriram o código do launcher, os manifestos e o cache do plugin, as referências Git e os metadados da configuração. Todas retornaram 0. Entre 18:10:14 e 18:10:18, o Codex informou `completed` para os cinco PostToolUse, com durações de 3,154 a 5,609 s. O mais lento ultrapassou o prazo antigo de 5 s. As três sessões gravaram estado passivo no diretório do projeto. [Procedimento e histórico do timeout](ALETHE_INSTRUCOES.md#7a-ativação-da-política-do-projeto)
- O JP já consultou Remotive, Jooble e Adzuna por e-mail. Respostas pendentes. As permissões documentadas continuam sendo as de referência.
- **Validação anterior do launcher.** Partida com 625 testes. Após as regressões do launcher, 630 testes passaram em PostgreSQL, com quatro avisos conhecidos do FastAPI. Ruff, formatação, tipagem dos arquivos alterados e lockfile aprovados. Logo após o ajuste de prazo autorizado pelo JP, `check-session` retornou 2 enquanto o PostToolUse tinha confiança `modified`.

- **Preparação da F7-T03.** O JP aprovou as subtarefas a–d e a meta mínima de uma fonte funcional e autorizada no painel. O líder confirmou a política e o hook da Alethe do projeto e usou `gpt-6.2-astra` com esforço alto, em execução direta. A infraestrutura pode avançar com dados sintéticos enquanto o JP esclarece as permissões pendentes dos fornecedores. [Decisão](adr/0013-fontes-locais-por-capacidade.md) · [Matriz de permissões](privacy-and-sources.md) · [Ficha de partida](tasks/FASE-07/F7-T03-a.md)

- **Administração Git — 2026-12-06.** Na base `e674e93`, o JP aprovou a exclusão das 47 candidatas auditadas e de três referências adicionais. As 43 branches de tarefas e as sete de fases encerradas foram excluídas localmente e no GitHub em dois lotes. A verificação por ponta cobriu PR mesclado, ancestralidade, proteção e worktree. Depois da limpeza, as 50 pontas continuavam alcançáveis em `main`, `develop` ou `phase/07-hardening-release`. As três referências coincidiam com o remoto. As oito tags e o release `v0.1.0` foram conferidos. [ADR 0009](adr/0009-sincronizacao-github.md)

- **F7-T02 integrada.** O PR #76 foi mesclado com histórico em `c9f1dad`
  às 16h44 UTC de 6 de dezembro de 2026. O CI passou no PR e no merge.
  [PR #76](https://github.com/JoaumPdr/jobpilot-ai/pull/76) ·
  [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/47674889394)

- **F7-T02 validada localmente.** Os dois cenários de listagem ficaram abaixo
  de 500 ms e a importação de 5 mil linhas ficou abaixo de 30 s no PostgreSQL.
  Suíte de 625 testes, Ruff e tipagem dos testes alterados aprovados.
  Execução direta com Sol em esforço alto, perfil Base e hook passivo
  confirmados. [Ficha](tasks/FASE-07/F7-T02.md)

- **F7-T01 integrada.** O PR #75 foi mesclado na branch da fase em 4 de dezembro de 2026 às 23h46 UTC. O CI passou no PR e no merge. [PR #75](https://github.com/JoaumPdr/jobpilot-ai/pull/75)

- **F7-T01 validada localmente.** A suíte passou com 625 testes. O JP confirmou a visibilidade pública do repositório e autorizou publicar a tarefa. [Checklist](security.md) · [Ficha](tasks/FASE-07/F7-T01.md) · [ADR 0009](adr/0009-sincronizacao-github.md)

- **F6-GATE concluído (2026-12-01 UTC).** O PR #73 integrou a Fase 6 em
  `1ca8b93` às 21h11 UTC. O CI passou no PR e no merge. A tag anotada
  `fase-06` aponta para o merge aprovado no GitHub. A retomada segue na
  F7-T01. [Ficha do gate](tasks/FASE-06/F6-GATE.md) · [Tag](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-06)

- **F6-GATE validado tecnicamente (2026-12-01 UTC).** As seis tarefas,
  o RF-13 e as definições de métricas foram conferidos. Suíte de partida
  com 620 testes e CI da base verde. Execução direta com `gpt-6.2-sol`
  em esforço médio, perfil Base e hook passivo confirmados.
  [Ficha do gate](tasks/FASE-06/F6-GATE.md)

- **F6-T06 integrada (2026-12-01 UTC).** O PR #72 foi mesclado com histórico
  em `6c8f5e8` às 20h59 UTC. O CI passou no PR e no merge.
  [PR #72](https://github.com/JoaumPdr/jobpilot-ai/pull/72) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46743908011)

- **F6-T06 documentada (2026-12-01 UTC).** README ilustrado com as telas
  reais de Ranking, Candidaturas e Analytics usando dados fictícios.
  O exemplo explica as taxas e o volume de envios por grupo. Execução
  direta com `gpt-6.2-sol` em esforço médio, perfil Base e hook passivo.
  [Ficha](tasks/FASE-06/F6-T06.md)

- **F6-T05 integrada (2026-12-01 UTC).** O PR #71 foi mesclado com histórico
  em `4bd751e` às 20h47 UTC. O CI passou no PR e no merge.
  [PR #71](https://github.com/JoaumPdr/jobpilot-ai/pull/71) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46741608500)

- **F6-T05 implementada (2026-12-01 UTC).** A migração cria o vínculo de
  entrevistas com a candidatura. O CRUD e o painel foram verificados no
  PostgreSQL de teste, incluindo horários em UTC, isolamento e exclusão.
  Execução direta com `gpt-6.2-sol` em esforço médio, perfil Base e hook
  passivo do projeto confirmados. [Ficha](tasks/FASE-06/F6-T05.md)

- **F6-T04 integrada (2026-12-01 UTC).** O PR #70 foi mesclado com histórico
  em `cbb6ab4` às 20h25 UTC. O CI passou no PR e no merge.
  [PR #70](https://github.com/JoaumPdr/jobpilot-ai/pull/70) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46737600073)

- **F6-T04 implementada (2026-12-01 UTC).** O painel exibe gráficos de
  funil, demanda e desempenho por fonte, cargo e competência. O cenário com
  PostgreSQL conferiu os limites UTC, os desfechos posteriores e os
  agrupamentos. Execução direta com `gpt-6.2-sol` em esforço médio e
  política Base com hook passivo. [Ficha](tasks/FASE-06/F6-T04.md)

- **F6-T03 integrada (2026-12-01 UTC).** O PR #69 foi mesclado com histórico
  em `2c5c08c` às 19h36 UTC. O CI passou no PR e no merge.
  [PR #69](https://github.com/JoaumPdr/jobpilot-ai/pull/69) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46728181280)

- **F6-T03 implementada (2026-12-01 UTC).** O painel exibe vagas, ranking
  com evidências e candidaturas com histórico e transições. A API valida as
  mudanças na mesma máquina de estados usada para oferecer opções ao painel.
  Execução direta com `gpt-6.2-sol` em esforço médio, política Base e hook
  passivo confirmados. [Ficha](tasks/FASE-06/F6-T03.md)

- **F6-T02 integrada (2026-12-01 UTC).** O PR #68 foi mesclado com histórico
  em `4095f39` às 19h15 UTC. O CI passou no PR e no merge.
  [PR #68](https://github.com/JoaumPdr/jobpilot-ai/pull/68) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46724223180)

- **F6-T02 implementada (2026-12-01 UTC).** O painel navega entre início e
  conexão, lê `JOBPILOT_API_URL` e consulta `GET /health` por HTTP. A
  página confirmou a conexão com FastAPI real em loopback. Execução direta
  com `gpt-6.2-sol` em esforço médio, perfil Base e hook passivo confirmados.
  [Ficha](tasks/FASE-06/F6-T02.md)

- **F6-T01 integrada (2026-12-01 UTC).** O PR #67 foi mesclado com histórico
  em `3d86651` às 18h54 UTC. O CI passou no PR e no merge.
  [PR #67](https://github.com/JoaumPdr/jobpilot-ai/pull/67) · [CI do merge](https://github.com/JoaumPdr/jobpilot-ai/actions/runs/46720246423)

- **F6-T01 implementada (2026-12-01 UTC).** A rota `GET /analytics/funnel`
  retorna os marcos acumulados e as taxas por candidato. Execução direta com
  `gpt-6.2-sol` em esforço médio, perfil Base e hook passivo confirmados.
  [Definições das métricas](analytics.md) · [Ficha](tasks/FASE-06/F6-T01.md)

- **F5-GATE concluído (2026-12-01 UTC).** O PR #65 integrou a Fase 5 em `fefebcc` às 18h27 UTC. O CI passou no PR e no merge. A tag anotada `fase-05` aponta para o merge aprovado no GitHub. A retomada segue na F6-T01. [Ficha do gate](tasks/FASE-05/F5-GATE.md) · [Tag](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-05)

- **F5-GATE validado tecnicamente (2026-12-01 UTC).** As seis tarefas da fase estão integradas. A suíte local e o CI da base confirmaram o fluxo de currículo, o bloqueio de fatos novos na criação de versões e a exportação condicionada à aprovação. O changelog e a ficha registram o marco. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados. [Ficha do gate](tasks/FASE-05/F5-GATE.md)

- **F5-T06 integrada (2026-12-01 UTC).** O PR #64 foi mesclado com histórico em `8fa3530` às 17h59 UTC. O CI passou no PR e no merge. A retomada segue no F5-GATE. [PR #64](https://github.com/JoaumPdr/jobpilot-ai/pull/64)

- **F5-T06 implementada e validada (2026-12-01 UTC).** O teste integrado confirmou o bloqueio de uma proposta com fato novo e a exportação após aprovação. README, relatório e estratégia LLM atualizados. A suíte passou de 588 para 589 testes em PostgreSQL. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-05/F5-T06.md)

- **F5-T05 integrada (2026-12-01 UTC).** O PR #63 foi mesclado com histórico em `132a3b5` às 17h45 UTC. O CI passou no PR e no merge. A retomada segue na F5-T06. [PR #63](https://github.com/JoaumPdr/jobpilot-ai/pull/63)

- **F5-T05 implementada e validada (2026-12-01 UTC).** A exportação entrega os bytes da versão aprovada em Markdown. Os três casos HTTP verificaram o download, o escopo por candidato e a recusa de rascunhos e versões rejeitadas. A suíte passou de 585 para 588 testes. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados. [Contrato da API](api.md#get-candidatescandidate_idresume-versionsversion_idexport)

- **F5-T04 integrada (2026-12-01 UTC).** O PR #62 foi mesclado com histórico em `a119f76` às 17h32 UTC. O CI passou no PR e no merge. A retomada segue na F5-T05. [PR #62](https://github.com/JoaumPdr/jobpilot-ai/pull/62)

- **F5-T04 implementada e validada (2026-12-01 UTC).** A API guarda rascunho, conteúdo, evidência e diff, registra decisões explícitas e preserva o histórico. Após ajustar o apontamento de lint autorizado, a suíte passou novamente com 585 testes. OpenAPI, tipagem e ciclo da migração também passaram. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-05/F5-T04.md)

- **F5-T03 integrada (2026-12-01 UTC).** O PR #61 foi mesclado com histórico em `167bf36` às 17h08 UTC. O CI passou no PR e no merge. A retomada segue na F5-T04. [PR #61](https://github.com/JoaumPdr/jobpilot-ai/pull/61)

- **F5-T03 implementada e validada (2026-12-01 UTC).** O fluxo de sugestões passou a devolver a validação da proposta contra o trecho citado. Todas as oito propostas do conjunto sintético foram sinalizadas para revisão. A suíte passou com 573 testes em PostgreSQL. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-05/F5-T03.md)

- **F5-T02 integrada (2026-12-01 UTC).** O PR #60 foi mesclado com histórico em `7d66d19` às 16h54 UTC. O CI passou no PR e no merge. A retomada segue na F5-T03. [PR #60](https://github.com/JoaumPdr/jobpilot-ai/pull/60)

- **F5-T02 implementada e validada (2026-12-01 UTC).** A API gera propostas para a revisão confirmada e verifica o ID e a citação literal de cada trecho. A suíte passou com 571 testes e provedor simulado. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-05/F5-T02.md)

- **F5-T01 integrada (2026-12-01 UTC).** O PR #59 foi mesclado com histórico em `4994c6a` às 16h37 UTC. O CI passou no PR e no merge. A retomada segue na F5-T02. [PR #59](https://github.com/JoaumPdr/jobpilot-ai/pull/59)

- **F5-T01 implementada e validada (2026-12-01 UTC).** A prévia local preserva as linhas originais e identifica cada trecho. A confirmação fica vinculada à revisão exibida e é invalidada ao editar o texto. A suíte passou com 561 testes após o ajuste autorizado no teste histórico do cache. A migração preservou o texto no ciclo de ida e volta. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-05/F5-T01.md)

- **F4-GATE concluído (2026-11-27 UTC).** As tags anotadas apontam para os merges aprovados em `develop` e `main`. A release do primeiro MVP está disponível com as notas do changelog. [Ficha](tasks/FASE-04/F4-GATE.md) · [Release v0.1.0](https://github.com/JoaumPdr/jobpilot-ai/releases/tag/v0.1.0)

- **F4-GATE validado tecnicamente (2026-11-27 UTC).** O RF-11 e os dez critérios do MVP têm evidências na ficha. A suíte passou com 558 testes em PostgreSQL. A publicação depende dos merges em `develop` e `main` com CI verde. [Ficha](tasks/FASE-04/F4-GATE.md)

- **F4-T08 integrada (2026-11-27 UTC).** O PR #55 integrou o fechamento documental do MVP em `cc863cb`. O CI passou no PR e no merge. A próxima tarefa é o F4-GATE. [PR #55](https://github.com/JoaumPdr/jobpilot-ai/pull/55)

- **F4-T08 validada (2026-11-27 UTC).** Os dez critérios têm evidências na ficha. O exemplo do README passou em banco isolado, inclusive na repetição do lote e na escolha manual de salvar a vaga. Changelog e relatório atualizados. [Ficha](tasks/FASE-04/F4-T08.md)

- **F4-T07 integrada (2026-11-27 UTC).** O PR #54 integrou as rotas de execução e consulta do pipeline em `12fdb5d`. O CI passou no PR e no merge. O ponto de retomada é a F4-T08. [PR #54](https://github.com/JoaumPdr/jobpilot-ai/pull/54)

- **F4-T07 validada (2026-11-27 UTC).** As rotas de execução e consulta passaram nos cinco testes HTTP com PostgreSQL, incluindo o fluxo completo e a falha parcial com provedor falso. O JP autorizou manter os avisos de depreciação do FastAPI na dívida técnica existente. [Ficha](tasks/FASE-04/F4-T07.md)

- **F4-T06 integrada (2026-11-26 UTC).** O PR #53 integrou a lista de recomendações para revisão humana em `72830d4`. O CI passou no PR e no merge. A retomada segue na F4-T07. [PR #53](https://github.com/JoaumPdr/jobpilot-ai/pull/53)

- **F4-T06 validada (2026-11-26 UTC).** O grafo entrega recomendações para revisão humana. O teste em PostgreSQL verificou a escolha explícita da vaga e a preservação dessa escolha na reexecução. Suítes de partida e entrega com 551 e 553 testes. [Ficha](tasks/FASE-04/F4-T06.md)

- **F4-T05 integrada (2026-11-26 UTC).** O PR #52 integrou a persistência e a retomada em `5fd5d6c`. O CI passou no PR e na branch da fase. O ponto de retomada é a F4-T06. [PR #52](https://github.com/JoaumPdr/jobpilot-ai/pull/52)

- **F4-T05 validada (2026-11-26 UTC).** Persistência por nó, logs com `run_id` e retomada verificados em PostgreSQL. A suíte de partida passou com 546 testes e a de entrega com 551. O JP autorizou a correção dos dois apontamentos de lint e a repetição das verificações. [Ficha](tasks/FASE-04/F4-T05.md)

- **F4-T04 integrada (2026-11-25 UTC).** O PR #51 integrou o grafo com transições condicionais, retry e falhas por vaga em `5c94a08`. O CI passou na revisão e no merge. O ponto de retomada é a F4-T05. [PR #51](https://github.com/JoaumPdr/jobpilot-ai/pull/51)
- **F4-T04 implementada (2026-11-25 UTC).** O grafo LangGraph executa o funil e registra falhas por vaga no estado. Matching admite uma repetição para falhas transitórias. O serviço de análise mantém seu orçamento. Suítes de partida e entrega com 540 e 546 testes. [Ficha](tasks/FASE-04/F4-T04.md)
- **F4-T03 integrada (2026-11-25 UTC).** O PR #50 integrou os nós de matching, seleção e análise LLM em `9b9b000`. O CI passou na revisão e no merge. O ponto de retomada é a F4-T04. [PR #50](https://github.com/JoaumPdr/jobpilot-ai/pull/50)
- **F4-T03 implementada (2026-11-25 UTC).** Os três nós usam a versão do matching, o limiar inclusivo de 0,80 e o top-10 da F3-T06. Em PostgreSQL, onze vagas empataram e o provedor simulado recebeu somente as dez selecionadas. Suítes de partida e entrega com 533 e 540 testes. Execução direta com Astra em esforço `high`, política Base e hook confirmados. [Ficha](tasks/FASE-04/F4-T03.md)
- **F4-T02 integrada (2026-11-25 UTC).** O PR #49 integrou os quatro nós determinísticos em `7814c97`. O CI passou na revisão e no merge. O ponto de retomada é a F4-T03. [PR #49](https://github.com/JoaumPdr/jobpilot-ai/pull/49)
- **F4-T02 implementada (2026-11-25 UTC).** Os quatro nós usam os dados persistidos pelo importador e os filtros do catálogo. A suíte passou de 524 para 533 testes. Após a correção autorizada, a tipagem dos três módulos passou. Política Base e hook confirmados, execução direta com Astra em esforço `high`. [Ficha](tasks/FASE-04/F4-T02.md)
- **F4-T01 integrada (2026-11-25 UTC).** O PR #48 integrou o estado tipado e os contratos dos nós em `54badc1`. O CI passou na revisão `1ae2f2b` e no merge. O ponto de retomada é a F4-T02. [PR #48](https://github.com/JoaumPdr/jobpilot-ai/pull/48)
- **F4-T01 implementada.** A suíte de partida em `b6fb209` passou com 507 testes na repetição autorizada, após seis falhas relacionadas a horários. O líder foi ajustado para `gpt-6.2-astra` com esforço `high`. O launcher confirmou a política Base e o hook do projeto. Execução direta. [Contratos](pipeline.md) · [Ficha](tasks/FASE-04/F4-T01.md)
- **F3-GATE concluído (2026-11-25 UTC).** O PR #46 integrou a Camada LLM em `b7348cc`. O CI passou na revisão `7ecab9d` e no merge em `develop`, e a tag anotada `fase-03` foi publicada e conferida no GitHub. Próximo ponto de retomada na F4-T01 após integrar o encerramento documental. [PR #46](https://github.com/JoaumPdr/jobpilot-ai/pull/46) · [Tag `fase-03`](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-03)
- **F3-GATE validado tecnicamente (2026-11-25 UTC).** RF-10, proteção contra persistência de respostas inválidas, custo e latência por vaga e CI com respostas simuladas conferidos. Os 507 testes locais passaram, assim como Ruff, formatação e reprodução offline da linha de base. Execução direta com `gpt-6.2-sol` e esforço `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-03/F3-GATE.md)
- **F3-T07 integrada (2026-11-25 UTC).** O PR #45 foi mesclado com histórico e autorização em `7b930d4`. CI aprovado em `bb79bab` e no merge, com 503 testes aprovados e quatro exclusivos do Windows omitidos no CI do PR. A branch da fase avançou por fast-forward. Ponto de retomada no F3-GATE. [PR #45](https://github.com/JoaumPdr/jobpilot-ai/pull/45)
- **F3-T07 documentada (2026-11-25 UTC).** README com exemplo do serviço Python, estratégia atualizada e síntese das evidências em `evaluation.md` e `RELATORIO.md`. Suítes de partida e entrega com 507 testes. O exemplo foi conferido em PostgreSQL isolado com resposta simulada e reutilização pelo cache. Execução direta em `gpt-6.2-sol` com esforço `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-03/F3-T07.md)
- **F3-T06 integrada (2026-11-25 UTC).** O [PR #44](https://github.com/JoaumPdr/jobpilot-ai/pull/44) foi mesclado com histórico e autorização em `6f5ef4d`. CI verde na revisão `807eef8` e no merge. A branch local da fase avançou por fast-forward. Ponto de retomada na F3-T07.
- **F3-T06 implementada (2026-11-25 UTC).** Avaliação local com 34 vagas, 68 chamadas a Qwen2.5 1.5B em CPU, mediana de 24,23 s e tarifa total de USD 0. A revocação caiu de 71,88% para 39,38%. Funil local sob demanda de score ≥ 0,80 e top-10. Suítes de partida e entrega com 506 e 507 testes. Execução direta em `gpt-6.2-sol` com esforço `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-03/F3-T06.md) · [Relatório](evaluation.md#avaliação-com-llm)
- **F3-T05 integrada (2026-11-25 UTC).** O [PR #43](https://github.com/JoaumPdr/jobpilot-ai/pull/43) foi mesclado com histórico e autorização em `01da5d6`. CI verde na revisão `fc96823` e no merge. A branch local da fase avançou por fast-forward. Ponto de retomada na F3-T06.
- **F3-T05 implementada (2026-11-25 UTC).** Análise validada e persistida no matching, com conferência de evidências, reparo único e reutilização via cache. Suíte de partida com 496 testes aprovados e suíte de entrega com 506. Execução direta em `gpt-6.2-sol` com esforço `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-03/F3-T05.md)
- **F3-T04 integrada (2026-11-25 UTC).** O [PR #42](https://github.com/JoaumPdr/jobpilot-ai/pull/42) foi mesclado com histórico e autorização em `8fe13f8`. CI verde na revisão `9556229` e no merge. A branch local da fase avançou por fast-forward. Ponto de retomada na F3-T05.
- **F3-T04 implementada (2026-11-25 UTC).** Cache de análises validadas em PostgreSQL, bloqueio transacional por chave e métricas por chamada. A revisão `000000000007` passou no ciclo de migração em banco isolado. Suíte de partida com 490 testes aprovados e suíte de entrega com 496. Execução direta em `gpt-6.2-sol` com esforço `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-03/F3-T04.md)
- **F3-T03 integrada (2026-11-25 UTC).** O [PR #41](https://github.com/JoaumPdr/jobpilot-ai/pull/41) foi mesclado com histórico e autorização em `5543a11`. CI verde na revisão `e9fff2d` e no merge. A branch local da fase avançou por fast-forward. Ponto de retomada na F3-T04.
- **F3-T03 implementada (2026-11-25 UTC).** Descrição delimitada em JSON, limite de 8.000 caracteres, seleção do perfil a partir do matching e prompt `job-analysis-v2`. Suíte de partida com 481 testes aprovados e suíte de entrega com 490. Execução direta em `gpt-6.2-sol` com esforço `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-03/F3-T03.md)
- **F3-T02 integrada (2026-11-25 UTC).** O [PR #40](https://github.com/JoaumPdr/jobpilot-ai/pull/40) foi mesclado com histórico e autorização em `a97e8c8`. CI verde na revisão `c08edb2` e no merge. A branch local da fase avançou por fast-forward. Ponto de retomada na F3-T03.
- **F3-T02 implementada (2026-11-25 UTC).** Contrato Pydantic, prompt `job-analysis-v1` e registro de `prompt_version` a partir do prompt efetivamente usado. Suíte de partida com 461 testes aprovados e suíte da entrega com 481 testes. Execução direta em `gpt-6.2-sol` com esforço `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-03/F3-T02.md)
- **F3-T01 integrada (2026-11-25 UTC).** O [PR #39](https://github.com/JoaumPdr/jobpilot-ai/pull/39) foi mesclado com histórico e autorização em `100666d`. CI verde na revisão `b9d7b7e` e no merge. A branch local da fase avançou por fast-forward. Ponto de retomada na F3-T02.
- **F3-T01 implementada (2026-11-25 UTC).** Interface tipada, provedor falso, Ollama local e limites configuráveis. Suíte de partida com 440 testes aprovados após liberar o diretório temporário do Windows. Suíte de entrega com 461 testes aprovados, Ruff e formatação verdes. Execução direta em `gpt-6.2-sol` com esforço `high`, política Base e hook passivo confirmados. [Ficha](tasks/FASE-03/F3-T01.md)
- **Encerramento documental da Fase 2 conferido.** O PR #38 foi mesclado em `aa23972` com seis arquivos de documentação. As branches da Fase 3 e da F3-T01 foram criadas a partir dessa base. [PR #38](https://github.com/JoaumPdr/jobpilot-ai/pull/38)
- **F2-GATE concluído (2026-11-24 UTC).** O [PR #37](https://github.com/JoaumPdr/jobpilot-ai/pull/37) foi mesclado com autorização em `d30f0fc`. O CI do merge passou em `develop`, e a tag anotada `fase-02` foi publicada e conferida no GitHub. Ponto de retomada na F3-T01 após o encerramento documental.
- **PR do F2-GATE aberto (2026-11-24 UTC).** O [PR #37](https://github.com/JoaumPdr/jobpilot-ai/pull/37) foi aberto de `phase/02-matching` para `develop` com `gh` autenticado após autorização do JP.
- **F2-GATE validado tecnicamente (2026-11-24 UTC).** RF-07 a RF-09 cobertos por testes, `deterministico-v1` ativa e golden set reproduzido. Suíte com 440 testes em PostgreSQL, cobertura de 97,14% em `app` e 95,14% em `app/services`. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados. [Ficha do gate](tasks/FASE-02/F2-GATE.md)
- **F2-T08 integrada (2026-11-24 UTC).** O [PR #36](https://github.com/JoaumPdr/jobpilot-ai/pull/36) foi mesclado com histórico e autorização em `6600b97`, após CI verde na revisão `be9d320`. A branch local da fase avançou por fast-forward. Ponto de retomada no F2-GATE.
- **PR da F2-T08 aberto (2026-11-24 UTC).** O [PR #36](https://github.com/JoaumPdr/jobpilot-ai/pull/36) foi aberto de `docs/f2-t08-documentacao-matching` para `phase/02-matching` com `gh` autenticado após autorização do JP.
- **F2-T08 documentada (2026-11-24 UTC).** README com roteiro de cálculo, detalhe e ranking, metodologia com fluxo de persistência e relatório de avaliação regenerado com as mesmas métricas. Roteiro confirmado em PostgreSQL isolado, 440 testes aprovados, Ruff e formatação aprovados. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados.
- **F2-T07 integrada (2026-11-24 UTC).** O [PR #35](https://github.com/JoaumPdr/jobpilot-ai/pull/35) foi mesclado com histórico e autorização em `55064a5`, após CI verde na revisão `09b139e`. A branch local da fase avançou por fast-forward. Ponto de retomada na F2-T08.
- **PR da F2-T07 aberto (2026-11-24 UTC).** O [PR #35](https://github.com/JoaumPdr/jobpilot-ai/pull/35) foi aberto de `docs/f2-t07-adiar-embeddings` para `phase/02-matching` com `gh` autenticado após autorização do JP. O MCP do GitHub recusou a abertura com 403.
- **F2-T07 documentada (2026-11-24 UTC).** O [ADR 0012](adr/0012-adiar-embeddings-multilingues.md) adia a adoção de embeddings até haver evidência comparativa de ganho. O relatório disponível mede a linha de base determinística. Suíte de partida com 440 testes aprovados em PostgreSQL. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados.
- **F2-T06 integrada (2026-11-24 UTC).** O [PR #34](https://github.com/JoaumPdr/jobpilot-ai/pull/34) foi mesclado com histórico e autorização em `8209788`, após CI verde na revisão `92f139e`. A branch local da fase avançou por fast-forward. Ponto de retomada na decisão condicional da F2-T07.
- **F2-T06 implementada (2026-11-24 UTC).** Curadoria de 34 vagas expurgadas e rotuladas, script offline e relatório reproduzível. Precisão de 99,24%, revocação de 67,53% e concordância ordinal de 86,48%. 437 testes de partida e 440 na entrega. Execução direta com `gpt-6.2-sol` em `high`. Política Base e hook passivo confirmados.
- **F2-T05 integrada (2026-11-24 UTC).** O [PR #33](https://github.com/JoaumPdr/jobpilot-ai/pull/33) foi mesclado com histórico e autorização em `673cdd5`, após CI verde na revisão `fb4ed4d`. A branch local da fase avançou por fast-forward. Ponto de retomada na F2-T06.
- **F2-T05 implementada (2026-11-24 UTC).** Persistência versionada em `job_matches`, cálculo, ranking e detalhe de matching. Suíte de partida com 434 testes e entrega com 437. Execução direta com `gpt-6.2-sol` em `high`, política Base e hook passivo confirmados.
- **CI atualizado para Node.js 24 (2026-11-24 UTC).** [PR #32](https://github.com/JoaumPdr/jobpilot-ai/pull/32) integrado em `7426146`. `checkout` v7.0.1 e `setup-uv` v10.4.0 passaram no PR e na fase sem a anotação de Node.js 20.
- **F2-T04 integrada (2026-11-24 UTC).** O [PR #31](https://github.com/JoaumPdr/jobpilot-ai/pull/31) foi mesclado com histórico e autorização em `4c353db`, após CI verde na revisão `003c06a`. A branch local da fase avançou por fast-forward. Ponto de retomada na F2-T05.
- **F2-T04 implementada (2026-11-24 UTC).** Cálculo puro, explicação por requisito e configuração `deterministico-v1`. 420 testes na partida e 434 na entrega. Política Base e hook passivo confirmados. Execução direta com `gpt-6.2-sol` em `high`.
- **F2-T03 integrada (2026-11-24 UTC).** O [PR #30](https://github.com/JoaumPdr/jobpilot-ai/pull/30) foi mesclado com histórico e autorização em `8b740b4`, após CI verde na revisão `c4f597a`. A branch local da fase avançou por fast-forward. Ponto de retomada na F2-T04.
- **F2-T03 implementada (2026-11-23 UTC).** Flags eliminatórias com decisão de elegibilidade, validação das listas de preferências e leitura dos requisitos obrigatórios persistidos. 400 testes na partida e 420 na entrega. Política Base e hook passivo confirmados. Execução direta com `gpt-6.2-sol` em `high`.
- **F2-T02 integrada (2026-11-23 UTC).** O [PR #29](https://github.com/JoaumPdr/jobpilot-ai/pull/29) foi mesclado com histórico e autorização em `24ce540`, após CI verde na revisão `e9ac9ec`. A branch local da fase avançou por fast-forward. Ponto de retomada na F2-T03.
- **F2-T02 implementada (2026-11-23 UTC).** Extração determinística em PT/EN, persistência em `job_skills` no cadastro e na importação e reprocessamento de vagas existentes. 387 testes na partida, 400 na entrega, com ciclo da migração em PostgreSQL. Execução direta com `gpt-6.2-sol` em `high`, após ajuste confirmado pelo JP. Política Base e hook passivo confirmados.
- **Limpeza de branches autorizada (2026-11-23 UTC).** Excluídas sete branches locais e seis remotas de `docs/*`, `test/*` e `fix/*`. Todas as pontas já pertenciam a `origin/develop` e nenhuma tinha PR aberto. A branch `docs/f1-t01-padronizacao-documental` existia só localmente.
- **F2-T01 integrada (2026-11-23 UTC).** O [PR #28](https://github.com/JoaumPdr/jobpilot-ai/pull/28) foi mesclado com histórico e autorização em `62649a8`, após CI verde na revisão `6b109a6`. A branch local da fase avançou por fast-forward. Ponto de retomada na F2-T02.
- **PR da F2-T01 aberto (2026-11-23 UTC).** O [PR #28](https://github.com/JoaumPdr/jobpilot-ai/pull/28) foi aberto com `gh` autenticado após autorização do JP. O MCP do GitHub recusou a abertura com 403.
- **F2-T01 implementada (2026-11-23 UTC).** Catálogo em TOML com 184 habilidades em 9 categorias, busca por nome ou alias e relatório em memória dos termos não reconhecidos. A suíte de partida teve 360 testes aprovados e a da entrega, 387. Política Base e hook passivo do JobPilot confirmados. Execução direta em `gpt-6.2-sol` com esforço `medium`.
- **F1-GATE concluído (2026-11-19 UTC).** O [PR #26](https://github.com/JoaumPdr/jobpilot-ai/pull/26) foi mesclado com autorização em `bbea363`. O CI do merge passou em `develop`, e a tag anotada `fase-01` foi publicada e conferida no GitHub. Ponto de retomada na F2-T01.
- **F1-GATE validado tecnicamente (2026-11-19 UTC).** A ficha reúne as evidências de RF-01 a RF-06, reimportação idempotente, cobertura e documentação. A suíte local passou com 360 testes. Cobertura de 96,60% em `app` e 95,33% em `app/services`. Execução direta com Sol/Medium, política e hook confirmados. [PR #26](https://github.com/JoaumPdr/jobpilot-ai/pull/26) aberto para `develop`.
- **F1-T13 integrada (2026-11-19 UTC).** O [PR #25](https://github.com/JoaumPdr/jobpilot-ai/pull/25) foi mesclado com autorização em `5fa4999`. A branch local da fase avançou por fast-forward e o CI do merge passou. O gate de saída é o ponto de retomada.
- **F1-T13 documentada (2026-11-19 UTC).** README com roteiro pelo Swagger UI, referências da API e do banco atualizadas, relatório consolidado e changelog da fase em desenvolvimento. O roteiro foi exercitado com seus exemplos exatos em PostgreSQL isolado. Rotas e links locais conferidos, 360 testes aprovados, Ruff e formatação verdes. Execução direta com Sol/Medium. [PR #25](https://github.com/JoaumPdr/jobpilot-ai/pull/25) aberto para a fase.
- **F1-T12 integrada (2026-11-19 UTC).** O [PR #24](https://github.com/JoaumPdr/jobpilot-ai/pull/24) foi revisado e mesclado com autorização em `3bb0df1`. Suíte de partida com 360 testes aprovados, política do JobPilot AI e hook confirmados pelo launcher. Revisão direta com Sol/Medium. A branch da fase foi atualizada por fast-forward e o CI do merge ficou verde. Ponto de retomada na F1-T13.
- **F1-T12 implementada (2026-11-19 UTC).** O teste pela API cobriu perfil, preferências, importação e reimportação CSV, filtros e candidatura com histórico. A suíte local passou com 360 testes em PostgreSQL. Adicionado `coverage.py` ao grupo de desenvolvimento, com os limites de 70% global e 85% nos serviços aplicados no CI. Execução direta com Sol/Medium.
- **Limpeza de branches (2026-11-19 UTC).** Removidas 12 branches de tarefas da F1-T01 à F1-T11 no Git local e no GitHub. Todos os commits removidos das referências já pertenciam ao histórico da fase. As branches de fase, `develop` e `main` foram verificadas após a limpeza.
- **F1-T11 implementada (2026-11-19 UTC).** O arquivamento oculta a vaga na listagem padrão. O atalho de salvar cria uma candidatura em `salva` com histórico inicial. O fluxo até `aplicada` foi validado com PostgreSQL. Suíte com 359 testes aprovados, Ruff e formatação verdes. Execução direta com Sol/Medium, no perfil Base.
- **F1-T11 integrada (2026-11-19 UTC).** [PR #23](https://github.com/JoaumPdr/jobpilot-ai/pull/23) mesclado em `5b11e45` com CI verde. Branch da fase atualizada por fast-forward. Ponto de retomada na F1-T12.
- **Correção do launcher integrada (2026-11-19 UTC).** O [PR #22](https://github.com/JoaumPdr/jobpilot-ai/pull/22) substituiu o PR #21 e foi mesclado em `010b9c6` com CI verde. O launcher inicia o Codex com servidor embutido e exige tier e provedor também em `run`. A nova sessão confirmou a política, os playbooks, o diretório de estado do JobPilot AI e `Hook Alethe (confirmed)`. Suíte local com 356 testes aprovados, incluindo 15 regressões do launcher.
- **Validação da intervenção.** Com Codex CLI 0.170.0 e Alethe 24, os três tiers resolveram no `dry-run`. Planos sem tier, política ausente ou inválida e provedor indisponível foram recusados. Em duas chamadas pela assinatura ChatGPT, uma sessão nova confirmou Sol/medium e gravou o estado do hook no diretório do projeto, e um worker somente leitura confirmou Luna/low e retornou `DONE` sem alterações. A suíte existente passou com 341 testes, e Ruff e formatação passaram.
- **F1-T10 implementada (2026-11-19 UTC).** Candidaturas com rotas por candidato, observações editáveis e histórico gravado junto da transição. `GET /jobs` aceita status da candidatura combinado com candidato e os filtros existentes. A suíte de partida passou com 289 testes. A suíte com a entrega passou com 341 testes. Execução direta no perfil Base da Alethe, com etapas do `plan-execute` e revisão local do diff.
- **F1-T10 integrada (2026-11-19 UTC).** [PR #20](https://github.com/JoaumPdr/jobpilot-ai/pull/20) mesclado em `e982147` com CI verde. A branch da fase recebeu o merge por fast-forward. A branch da tarefa foi preservada no GitHub.
- **F1-T09 implementada (2026-11-19 UTC):** modelos de candidaturas e histórico, com unicidade por par candidato/vaga, FKs e validação de status na migração `000000000004`. Suíte com 289 testes e ciclo de migração validado em PostgreSQL.
- **F1-T09 integrada (2026-11-19 UTC):** [PR #19](https://github.com/JoaumPdr/jobpilot-ai/pull/19) mesclado em `1b7f7da` com CI verde. Título do PR com o identificador `(F1-T09)` ao final, conforme solicitado pelo JP.
- **F1-T08 implementada (2026-11-19 UTC):** `GET /jobs` com filtros combináveis, paginação estável por data de cadastro e UUID, e opções independentes para incluir arquivadas e duplicatas confirmadas. O JP aprovou entregar o filtro por status de candidatura na F1-T10, após o modelo da F1-T09.
- **F1-T08 integrada (2026-11-19 UTC):** PR #18 mesclado com CI verde (`f612b3f`). Suíte local com 276 testes, incluindo o RNF-09 em PostgreSQL com 10 mil vagas.
- **Planejamento da v1.0.0 integrado (2026-11-19 UTC):** PR #17 mesclado em `18dd9be`. ADR 0011 aceito, tarefas de distribuição local registradas na Fase 7.
- **Adequação documental integrada (2026-11-19 UTC):** alterações commitadas em `05fe43a`, publicadas e mescladas na fase pelo PR #16 (`deef8b5`), com CI verde. A suíte local passou com 253 testes. A F1-T08 foi conferida contra o backlog e o plano mestre, e aguarda a decisão sobre o filtro por status de candidatura.
- **Adequação ao Codex CLI e à Alethe (2026-11-19 UTC):** login do Codex via ChatGPT confirmado. Política local isolada com perfil Base, teto de dois workers simultâneos, alerta de cota em 80% e bloqueio em 90%. `doctor`, `policy show`, `playbook --pick` e `usage` validados. `validate` e `dry-run` confirmaram os três tiers, o modo de leitura para revisão, o isolamento das escritas e a rejeição de `custom` em somente leitura. A cota semanal do Codex foi medida em 2%. A janela de 5 h segue desconhecida. Codex é o único provedor inicialmente habilitado e nenhum worker foi iniciado. Ponto de entrada em `AGENTS.md` e ativação da política em `docs/ALETHE_INSTRUCOES.md` §7A. A F1-T08 continua por iniciar.
- F0-T01 concluída: repositório GitHub criado, branches enviadas, estrutura de docs e arquivos base commitados.
- F0-T02 concluída: ambiente Python configurado com `uv`, dependências de dev, pre-commit, teste de sanidade e ADR 0008.
- F0-T03 concluída: `docker-compose.yml` com PostgreSQL 16 (porta 5433 no host devido a conflito com Docker Desktop backend na 5432), `.env.example` e `alembic.ini` atualizados para porta 5433, `app/core/config.py` com validação de ambiente, `app/api/routes/health.py` com conversão de URL SQLAlchemy para psycopg v3. Verificado com banco real: container saudável, `alembic upgrade head` + `downgrade -1` funcionam, `/health` retorna 200 com database.status = healthy.
- F0-T04 concluída: `app/main.py` com FastAPI, middleware `request_id`, handler global de exceções; `app/api/routes/health.py` com `GET /health`; `app/core/logging.py` com structlog JSON; `tests/api/test_health.py` com 3 testes de API. 4 testes passando, lint limpo.
- F0-T05 concluída: `app/models/base.py` com Base declarativa (UUID, __tablename__ automático), `app/core/database.py` com engine/SessionLocal/get_db, Alembic inicializado, ADR 0010 (UUID) registrado.
- F0-T06 concluída: `.github/workflows/ci.yml` com `uv sync --locked`, ruff, pytest com serviço PostgreSQL, teste de migração Alembic.
- F0-T07 concluída: ADRs 0001–0007 e 0009 criados (total de 10 ADRs incluindo 0008 e 0010), `docs/privacy-and-sources.md` criado, README revisado e completo conforme GUIA_DOCS_E_GIT.md.
- F0-GATE **concluído**: PR #4 (`phase/00-fundacao` → `develop`) mesclado com CI verde e merge commit `cbbeb65`; tag `fase-00` recriada nesse commit (a tag anterior apontava para `3df13a3`, que falhou no CI); `PR_BODY_F0.md` removido da raiz.
- Higiene pós-gate: skill de terceiros ignorado no `.gitignore` (permanece instalado localmente), `skills-lock.json` restaurado, baseline de `ruff format` aplicado e `ruff format --check` adicionado ao CI. Preparação da F1-T01 documentada, sem código.
- Sessão de padronização documental (2026-11-16): divisão de responsabilidades entre `BACKLOG.md` (fonte canônica), `STATUS.md` (retomada) e fichas `docs/tasks/` (execução); política de fichas just-in-time formalizada em `ALETHE_INSTRUCOES.md` §3A; ficha `docs/tasks/FASE-01/F1-T01.md` criada com o plano antes detalhado aqui. PR #7 aberto (docs → `phase/01`) com CI verde. Nenhum código alterado.
- **F1-T01 implementada (2026-11-16):** 5 tabelas do perfil + migração reversível `000000000002`, `migrations/env.py` registrando todos os modelos, 17 testes de constraint contra PostgreSQL real com banco isolado `jobpilot_test` (salvaguarda `_test`), `docs/data-model.md` com Mermaid e `TEST_DATABASE_URL` documentada. PR #8 integrado por merge commit com CI verde.
- **F1-T02 dividida (2026-11-16):** decisões do JP — rotas REST por `candidate_id`, JSONB estruturado validado por Pydantic, `POST /skills` permitido (na `-b`) e divisão em `F1-T02-a` (candidato + preferências + erros + `api.md`) e `F1-T02-b` (habilidades + experiências). Divisão registrada no `BACKLOG.md`.
- **F1-T02-a implementada (2026-11-16):** schemas com `education`/`languages` estruturados, exceções de domínio com handlers 404/409/422 e `request_id`, repositórios, serviço (e-mail único, upsert 1:1) e rotas REST de candidato/preferências. Fixtures de banco movidas para `tests/conftest.py` com cliente de API; 18 testes de API, 31 unitários, `docs/api.md` e `email-validator`. Suíte: 70 passed. **PR #9 integrado por merge commit (`359fbfa`) com CI verde.**
- **F1-T02-b implementada (2026-11-17):** a sessão retomou com o trabalho já escrito e não commitado (13 arquivos novos + 7 modificados). Revisão do diff, suíte completa contra PostgreSQL real (**119 passed**), lint e formatação limpos. Commits `d6513a6` (código + testes) e `eb7481d` (`docs/api.md`, BACKLOG e ficha); branch publicada e **PR #10 aberto** com CI verde (run `44187596274`). Escopo entregue: catálogo com busca `q`, `POST /skills`, vínculo por `skill_id`/`canonical_name`, `PATCH`/`DELETE` do vínculo, CRUD de experiências, `InvalidDataError` (422) para faixa de datas no `PATCH`, `CandidateRead` com `skills`/`experiences` e `selectinload` contra N+1.
- **Ambiente da sessão (2026-11-17):** Docker Desktop estava desligado, o que gerou 63 erros de conexão na primeira execução dos testes (falso vermelho). Subido o container `jobpilot-postgres` via `docker compose up -d`; suíte completa ficou verde.
- **F1-T02-b integrada (2026-11-17):** STATUS registrado em `eca1e4b`, branch sincronizada e **PR #10 mesclado** em `phase/01-nucleo-sem-ia` (merge commit `4136bf2`) com CI verde (run `44188162643`). `phase/01-nucleo-sem-ia` atualizada localmente por fast-forward; `feat/f1-t02b-skills-experiencias` preservada no remoto.
- **F1-T03 implementada e integrada (2026-11-17):** modelos `Job`/`ImportBatch` com enums (`WorkMode`, `Seniority`, `ImportKind`), migração `000000000003` reversível (upgrade → downgrade → upgrade testados), índice único parcial `(source, external_id)`, índices de `fingerprint`/`canonical_url`, FKs com `SET NULL`, CHECKs de salário/contadores; 19 testes de constraint novos; suíte **138 passed**. Commit `11ffb68`, **PR #11 mesclado** (`b837c3d`) com CI verde (run `44189183645`); `data-model.md`, BACKLOG e ficha atualizados.
- **F1-T04 implementada e integrada (2026-11-17):** funções puras em `app/services/normalization.py` (`clean_text`, `comparison_text`, `normalize_work_mode`, `normalize_seniority`, `canonicalize_url`, `job_fingerprint`), 46 testes unitários sem banco, suíte **184 passed**. Commit `3cfd4fb`, **PR #12 mesclado** (`396e851`) com CI verde (run `44191309228`); BACKLOG e ficha atualizados.
- **Sessão encerrada (2026-11-17):** 4 tarefas fechadas ou integradas (fechamento da F1-T02-b, F1-T03, F1-T04 e registros de STATUS), 3 PRs mesclados (#10, #11, #12) e 2 commits de documentação na fase. Ponto de retomada: F1-T05.
- **F1-T05 implementada (2026-11-18):** ficha criada, branch `feat/f1-t05-cadastro-manual`; `POST /jobs` com schemas validados (URL canônica, moeda ISO, faixa salarial, `posted_at` em UTC), `JobRepository` com consultas de dedup, `JobService` com as camadas 1/2 → `409` com `details` e camada 3 → `201` + `duplicates[]`, `BaseRepository` extraída para `app/repositories/base.py`, router registrado, 17 testes novos (9 unitários + 8 de API) e `docs/api.md` atualizado. Suíte **201 passed**; lint/format limpos.
- **F1-T05 integrada (2026-11-19 UTC):** commit `3279f7b`, **PR #13 mesclado** em `phase/01-nucleo-sem-ia` (`0a3ca2b`) com CI verde (run `44439397111`). `phase/01-nucleo-sem-ia` atualizada por fast-forward; `feat/f1-t05-cadastro-manual` preservada no remoto. Ponto de retomada: F1-T06.
- **F1-T06 implementada (2026-11-19 UTC):** ficha criada, branch `feat/f1-t06-importacao-csv`; `POST /jobs/import` em `multipart/form-data` com `file` + `source` opcional, `JobImportService` com validação por linha (erro com `row`/`field`/`message` sem abortar o lote), `ImportBatch` com contadores e `finished_at`, dedup pelas camadas 1/2 com pré-carga em blocos de 500 e um único `commit`, `prepare_job` extraído do `create_manual` e `docs/import-csv.md` criado. Suíte **219 passed**; o teste de 5 mil linhas fica em ~5 s (RNF-09).
- **F1-T06 integrada (2026-11-19 UTC):** commit `5af3d20`, **PR #14 mesclado** em `phase/01-nucleo-sem-ia` (`528a872`) com CI verde (run `44441646029`). `phase/01-nucleo-sem-ia` atualizada por fast-forward; `feat/f1-t06-importacao-csv` preservada no remoto. Ponto de retomada: F1-T07.
- **F1-T07 implementada (2026-11-19 UTC):** ficha criada, branch `feat/f1-t07-dedup-revisao`; camada 4 com RapidFuzz (`token_set_ratio`, limiar 85, só na mesma empresa), `JobDedupService` agrupando fingerprint e similaridade com a vaga mais antiga como referência, `GET /jobs/duplicates` (filtro por camada, limite e `truncated` com teto de 5 000 vagas), `POST /jobs/{job_id}/duplicate` (idempotente, 404/409/422) e `DELETE` para desfazer. Nada é apagado ou mesclado; nenhuma migração foi necessária. **34 testes novos**, suíte **253 passed**.
- **F1-T07 integrada (2026-11-19 UTC):** commit `7a8e4a7`, **PR #15 mesclado** em `phase/01-nucleo-sem-ia` (`430dc17`) com CI verde (run `44443291243`). `phase/01-nucleo-sem-ia` atualizada por fast-forward; `feat/f1-t07-dedup-revisao` preservada no remoto. Ponto de retomada: F1-T08.

---

## 3. O que falta na tarefa atual (lista concreta)

**Última tarefa integrada.** F7-T09-b, [PR #87](https://github.com/JoaumPdr/jobpilot-ai/pull/87).
**Ponto de retomada.** A [F7-T09-c](tasks/FASE-07/F7-T09-c.md) está na integração. A F7-T09-d exige autorização específica.

- [x] Preservar o candidato inicial, o isolamento do avaliador e os resultados por tentativa.
- [x] Encerrar os 19 critérios no relato, com a ausência de execução dos critérios 16 a 19 registrada.
- [x] Integrar o relato na branch da fase com CI aprovado.
- [x] Auditar a base autorizada e consolidar evidências, decisões externas e plano ordenado.

- [x] Alinhar README, design, relatório e changelog ao pacote e conferir o roteiro localmente.
- [x] Publicar a branch da F7-T05 e confirmar a ponta no GitHub.
- [x] Abrir o PR #84 com `gh` autorizado, conferir o CI e integrar a F7-T05 na branch da fase.

- [x] Validar a persistência, copiar um backup para o host e restaurar em volume vazio.
- [x] Publicar a branch da F7-T08 e confirmar a ponta no GitHub.
- [x] Abrir o PR #83 com `gh` autorizado, conferir o CI e integrar a F7-T08 na branch da fase.

- [x] Validar a configuração inicial em um projeto Compose isolado e concluir a regressão local.
- [x] Publicar `feat/f7-t07-configuracao-segura` e confirmar a ponta no GitHub.
- [x] Abrir o PR #82 com `gh` autorizado, conferir o CI e integrar a F7-T07 na branch da fase.

- [x] Confirmar a base sincronizada, a suíte de partida e a política do projeto.
- [x] Medir os dois fluxos do RNF-09, conferir os planos e proteger as contagens de consultas.
- [x] Conferir o Ruff, a tipagem e a suíte completa.
- [x] Publicar a branch e abrir o PR após autorização.
- [x] Conferir o CI, integrar e marcar a F7-T02 no backlog.
- [x] Registrar o planejamento aprovado da F7-T03 e os critérios da primeira subtarefa.
- [x] Implementar o contrato e validar as capacidades com fixtures sintéticas.
- [x] Integrar a importação estruturada e validar Remotive sob as condições documentadas.
- [x] Integrar a F7-T03-a na branch da fase com CI verde.

- [x] Conferir o RF-13, as seis entregas e a documentação das métricas.
- [x] Registrar o gate, a suíte e a evidência do CI da fase.
- [x] Integrar em `develop` após o CI verde e conferir o CI do merge.
- [x] Publicar a tag anotada `fase-06`.

- [x] Capturar e conferir as telas reais com dados fictícios.
- [x] Atualizar o README, `analytics.md` e o relatório técnico.
- [x] Abrir o PR e integrar na branch da fase após CI verde.

- [x] Criar a tabela de entrevistas e verificar o downgrade e o upgrade.
- [x] Registrar, consultar, editar e excluir entrevistas pelo painel e pela API.
- [x] Abrir o PR e integrar na branch da fase após CI verde.

- [x] Implementar e documentar os indicadores por período aprovados pelo JP.
- [x] Validar filtros, agregações e gráficos com PostgreSQL de teste.
- [x] Abrir o PR e integrar na branch da fase após CI verde.

- [x] Consultar vagas, ranking e os três grupos de evidências do matching.
- [x] Exibir candidaturas e persistir transições validadas pela API.
- [x] Abrir o PR e integrar na branch da fase após CI verde.

- [x] Criar a navegação e configurar a URL da API.
- [x] Validar a conexão, a indisponibilidade e a recuperação pela interface.
- [x] Abrir o PR e integrar na branch da fase após CI verde.

- [x] Agregar no PostgreSQL e expor o funil acumulado de um candidato pela API.
- [x] Documentar as fórmulas e verificar com dados sintéticos de resultado conhecido.
- [x] Abrir o PR e integrar na branch da fase após CI verde.

- [x] Conferir o RF-12, o bloqueio de fatos novos e a aprovação antes da exportação.
- [x] Integrar a Fase 5 em `develop` pelo PR #65 e conferir o CI do merge.
- [x] Publicar a tag anotada `fase-05` no merge aprovado e confirmar o destino no GitHub.

- [x] Exercitar o fluxo de currículo da confirmação à exportação e documentar a reprodução.
- [x] Abrir o PR #64, conferir o CI e integrar a F5-T06 com autorização do JP.

- [x] Implementar o download do conteúdo aprovado em Markdown.
- [x] Verificar os bytes da versão original e o bloqueio dos estados sem aprovação.
- [x] Abrir o PR #63, conferir o CI e integrar a F5-T05 com autorização do JP.

- [x] Implementar rascunhos com seleção verificada, diff e histórico.
- [x] Validar decisão explícita, isolamento entre perfis, concorrência e migração.
- [x] Abrir o PR #62, conferir o CI e integrar a F5-T04 com autorização do JP.

- [x] Acrescentar a validação determinística ao fluxo de sugestões.
- [x] Conferir o tratamento de todos os casos sintéticos de invenção.
- [x] Abrir o PR #61, conferir o CI e integrar a F5-T03 com autorização do JP.

- [x] Gerar propostas classificadas para uma revisão confirmada.
- [x] Testar o vínculo literal, as rejeições e as falhas do provedor.
- [x] Abrir o PR #60, conferir o CI e integrar a F5-T02 com autorização do JP.

- [x] Converter o texto base em seções e trechos rastreáveis.
- [x] Validar a confirmação explícita, a revisão desatualizada e a migração.
- [x] Abrir o PR #59, verificar o CI e integrar a F5-T01 com autorização do JP.

- [x] Integrar a fase em `develop`, conferir o CI e publicar a tag anotada `fase-04`
- [x] Integrar `develop` em `main`, conferir o CI e publicar a tag anotada e a release `v0.1.0`

- [x] Conferir o CI da F4-T08 no PR, integrar e registrar o merge na fase

- [x] Validar as duas rotas, as respostas consultáveis e a reexecução com provedor falso
- [x] Conferir o CI da F4-T07 no PR, integrar e registrar o merge na fase

- [x] Conferir a ordenação da lista, o término do grafo e a escolha manual da vaga em PostgreSQL
- [x] Conferir o CI da F4-T06 no PR, integrar e registrar o merge na fase

- [x] Validar idempotência, retomada, concorrência, falha parcial e migração reversível
- [x] Conferir o CI da F4-T05 no PR, integrar e registrar o merge na fase

- [x] Validar transições, limite de tentativas, falhas por vaga e propagação de erros de programação
- [x] Abrir o PR da F4-T04 com autorização, conferir o CI, integrar e registrar o merge

- [x] Validar o matching, o corte do top-10 e as análises persistidas com provedor falso
- [x] Abrir o PR da F4-T03 com autorização, conferir o CI, integrar e registrar o merge

- [x] Validar os quatro nós isoladamente e a passagem de um lote entre eles com PostgreSQL
- [x] Abrir o PR da F4-T02 com autorização, conferir o CI, integrar e registrar o merge

- [x] Implementar e documentar o estado e testar as fronteiras dos nós
- [x] Abrir o PR #48, conferir o CI e integrar a F4-T01 na branch da fase
- [x] Conferir RF-10, validação antes de persistir e métricas por vaga
- [x] Confirmar a suíte local, reprodução offline e CI com respostas simuladas
- [x] Abrir o PR da fase para `develop` com autorização e conferir o CI da revisão final
- [x] Mesclar com histórico, confirmar o CI em `develop` e publicar `fase-03`
- [x] Atualizar o status, o backlog, a ficha, o README, o relatório e o changelog com o encerramento
- [x] Confirmar a base sincronizada e a suíte de partida da F3-T07
- [x] Consolidar e validar README, estratégia LLM, avaliação e relatório
- [x] Abrir o PR #45 da F3-T07 para a branch da fase com autorização
- [x] Confirmar o CI, integrar a tarefa e atualizar backlog e ficha
- [x] Conferir a base sincronizada e a suíte de partida da F3-T06
- [x] Medir a qualidade, o custo e a latência no golden set e registrar o funil
- [x] Abrir o PR #44 da F3-T06 para a branch da fase com autorização
- [x] Confirmar o CI, integrar a tarefa e atualizar backlog e ficha
- [x] Conferir a base sincronizada e a suíte de partida da F3-T05
- [x] Implementar e validar evidências, reparo e persistência da análise
- [x] Abrir o PR #43 da F3-T05 para a branch da fase com autorização
- [x] Confirmar o CI, integrar a tarefa e atualizar backlog e ficha
- [x] Conferir a base sincronizada e a suíte de partida da F3-T04
- [x] Implementar e validar o cache, as métricas e a migração reversível
- [x] Abrir o PR #42 da F3-T04 para a branch da fase com autorização
- [x] Confirmar o CI, integrar a tarefa e atualizar backlog e ficha
- [x] Conferir a base sincronizada e a suíte de partida da F3-T03
- [x] Implementar e validar a delimitação, a minimização e o prompt versionado
- [x] Abrir o PR #41 da F3-T03 para a branch da fase com autorização
- [x] Confirmar o CI, integrar a tarefa e atualizar backlog e ficha
- [x] Confirmar base sincronizada e suíte de partida da F3-T02
- [x] Implementar e validar schema, prompt e registro de versão
- [x] Abrir o PR #40 da F3-T02 para a branch da fase com autorização
- [x] Confirmar o CI, integrar a tarefa e atualizar backlog e ficha
- [x] Confirmar a base sincronizada e a suíte de partida da F3-T01
- [x] Implementar e testar o contrato, os provedores e as configurações
- [x] Abrir o PR #39 da F3-T01 para a branch da fase com autorização
- [x] Confirmar o CI, integrar a tarefa e atualizar backlog e ficha
- [x] Verificar RF-07 a RF-09, golden set e versão de score ativa
- [x] Registrar evidências do gate e preparar o changelog da Fase 2
- [x] Abrir o PR #37 da fase para `develop`
- [x] Confirmar o CI do PR #37 e integrar com autorização
- [x] Confirmar o CI em `develop` e publicar a tag anotada `fase-02`
- [x] Consolidar README, metodologia, avaliação e relatório da Fase 2
- [x] Conferir roteiro, relatório gerado e suíte de testes
- [x] Abrir o PR #36 para `phase/02-matching`
- [x] Confirmar o CI e integrar o PR #36 com autorização
- [x] Conferir a condição de adoção da F2-T07 no backlog e no relatório
- [x] Registrar o adiamento dos embeddings no ADR 0012
- [x] Abrir o PR #35 para `phase/02-matching`
- [x] Confirmar o CI e integrar o PR #35 com autorização
- [x] Curar o golden set e reproduzir métricas de extração e ranking
- [x] Confirmar o CI do PR e integrar a F2-T06 na branch da fase
- [x] Persistir e expor resultados de matching por candidato, vaga e versão
- [x] Confirmar o CI do PR e integrar a F2-T05 na branch da fase
- [x] Implementar e testar média ponderada, elegibilidade, explicação e versão
- [x] Confirmar o CI do PR e integrar a F2-T04 na branch da fase
- [x] Implementar e testar as regras eliminatórias e a avaliação de elegibilidade
- [x] Confirmar o CI do PR e integrar a F2-T03 na branch da fase
- [x] Extrair e persistir requisitos do cadastro manual e da importação, com suporte a reprocessamento
- [x] Confirmar o CI do PR e integrar a F2-T02 na branch da fase
- [x] Criar as branches da Fase 2 e da F2-T01 a partir de `develop` sincronizada
- [x] Implementar e testar o catálogo, o índice de aliases e o relatório
- [x] Confirmar o CI do PR e integrar a F2-T01 na branch da fase
- [x] Base da Fase 0 e higiene mescladas (`cbbeb65`, `ff60748`) ✅
- [x] Criar `phase/01-nucleo-sem-ia` a partir de `develop` e publicar ✅
- [x] Padronizar documentação (BACKLOG/STATUS/fichas) — PR #7 mesclado ✅
- [x] F1-T01 concluída: modelos, migração, testes de constraint e `data-model.md` (PR #8) ✅
- [x] F1-T02 dividida em `-a`/`-b` e decisões confirmadas (REST, JSONB, `POST /skills` na `-b`) ✅
- [x] F1-T02-a concluída: candidato/preferências, erros padronizados, testes e `api.md` (PR #9) ✅
- [x] F1-T02-b concluída e integrada: habilidades e experiências (PR #10) ✅
- [x] F1-T03 concluída e integrada: modelos e migração de `jobs`/`import_batches` (PR #11) ✅
- [x] F1-T04 concluída e integrada: normalização e canonização (PR #12) ✅
- [x] Criar ficha `F1-T05.md` e branch `feat/f1-t05-cadastro-manual` ✅
- [x] Schema/repositório/serviço de vaga manual (normaliza, calcula URL canônica/fingerprint) ✅
- [x] Rota REST de cadastro manual e detecção de duplicata certa/provável com aviso claro ✅
- [x] Testes unitários e de API; `docs/api.md` atualizado ✅
- [x] Commit da branch, CI verde e merge do PR #13 (com autorização) ✅
- [x] Criar ficha `F1-T06.md` e branch `feat/f1-t06-importacao-csv` ✅
- [x] Endpoint `POST /jobs/import` com relatório por linha e `import_batches` preenchido ✅
- [x] Idempotência (reimportar = 0 inserções) e 5 mil linhas dentro do RNF-09 ✅
- [x] `docs/import-csv.md`, `docs/api.md` e testes unitários/de API ✅
- [x] Commit da branch, CI verde e merge do PR #14 (com autorização) ✅
- [x] Criar ficha `F1-T07.md` e branch `feat/f1-t07-dedup-revisao` ✅
- [x] Camada 4 (similaridade) e agrupamento de fingerprint para revisão ✅
- [x] Endpoints de listar, confirmar (`duplicate_of_job_id`) e desfazer, sem apagar nada ✅
- [x] `docs/api.md`, ficha e testes unitários/de API ✅
- [x] Commit da branch, CI verde e merge do PR #15 (com autorização) ✅
- [x] Ficha, branch, endpoint de listagem, testes de API e documentação da F1-T08
- [x] Integrar a F1-T08 com CI verde (PR #18)
- [x] Modelos, migração, testes e documentação da F1-T09
- [x] Integrar a F1-T09 com CI verde (PR #19)
- [x] Criar ficha e branch da F1-T10, implementar rotas e filtro, validar suíte local e abrir o PR #20
- [x] Confirmar CI verde, mesclar o PR #20 e marcar o backlog
- [x] Criar ficha e branch da F1-T11
- [x] Implementar arquivamento e atalho para salvar uma vaga
- [x] Validar o fluxo `salva` → `planejada` → `aplicada` em um teste de integração
- [x] Publicar a F1-T11, confirmar o CI e integrar o PR #23
- [x] Criar a ficha e a branch da F1-T12, validar o cenário completo e medir a cobertura local
- [x] Publicar a F1-T12 e abrir o PR #24
- [x] Confirmar no CI os limites de cobertura da F1-T12
- [x] Revisar e integrar o PR #24, com CI verde na fase
- [x] Documentar a Fase 1, validar o roteiro e abrir o PR #25
- [x] Integrar o PR #25 após revisão, CI verde e autorização
- [x] Validar os critérios técnicos do F1-GATE e abrir o PR #26
- [x] Integrar o PR #26 após confirmar CI verde e autorização
- [x] Publicar a tag `fase-01` após confirmar o CI do merge em `develop`

### Itens fora do escopo da Fase 0 (resolvido)

- ~~`skills-lock.json` modificado e `.agents/skills/git-create-repo/` não versionado~~ → skill de terceiros ignorado no `.gitignore` e lock restaurado ao estado versionado (decisão registrada na seção 6).

---

## 4. Progresso por fase

| Fase | Estado | Tag | Gate |
|------|--------|-----|------|
| 0 — Fundação | concluída | `fase-00` (`cbbeb65`) | ✅ PR #4 mesclado com CI verde |
| 1 — Núcleo sem IA | concluída | `fase-01` (`bbea363`) | PR #26 mesclado com CI verde em `develop` |
| 2 — Matching | concluída | `fase-02` (`d30f0fc`) | PR #37 mesclado com CI verde em `develop` |
| 3 — Camada LLM | concluída | `fase-03` (`b7348cc`) | PR #46 mesclado com CI verde em `develop` |
| 4 — Orquestração (MVP v0.1.0) | concluída | `fase-04` (`be137b1`) | PR #56 mesclado com CI verde em `develop` |
| 5 — Assistente de currículo | concluída | `fase-05` (`fefebcc`) | PR #65 mesclado com CI verde em `develop` |
| 6 — Dashboard e analytics | concluída | `fase-06` (`1ca8b93`) | PR #73 mesclado com CI verde em `develop` |
| 7 — Hardening e release (v1.0.0) | em andamento | — | — |

*(Estados: não iniciada · em andamento · gate pendente · concluída)*

---

## 5. Problemas, bloqueios e dívida técnica

| Data | Tipo (bloqueio/bug/dívida/dúvida) | Descrição | Tarefa | Situação |
|------|-----------------------------------|-----------|--------|----------|
| 2026-11-14 | processo | PRs #5 e #6 foram abertos com base `main` em vez de `develop` (o GitHub mantém `main` como base padrão); corrigido por fast-forward de `develop` até `main`. **Mitigação:** abrir PRs sempre pela URL com base explícita (`/compare/develop...branch`) | F0-GATE | resolvido |
| 2026-11-14 | dívida | `app/main.py` usa `@app.on_event` (depreciado no FastAPI); migrar para `lifespan` | F1 | aberto |
| 2026-12-01 | dívida | O `ty` aponta cinco retornos ORM anotados como schemas em `app/api/routes/profile.py` e a anotação `list[Skill]` sombreada pelo método homônimo em `app/repositories/profile.py`. As seis declarações já existiam em `b2f34aa`. O JP autorizou registrar a dívida após a verificação da F5-T01. | F5-T01 | aberto |
| 2026-11-14 | dívida | `.agents/skills/alethe` versionado (~1,5 MB de assets) infla o repositório; reavaliar se precisa ficar versionado | — | aberto |
| 2026-11-17 | dívida | `skills.canonical_name` é único case-sensitive no banco; a API compara em minúsculas, mas concorrência ainda pode criar variações de caixa | F2-T01 | aberto |
| 2026-11-17 | dívida | `CandidateRepository.get` carrega preferências, skills e experiências em toda leitura de candidato; separar consultas se virar gargalo | F1-T03+ | aberto |
| 2026-11-18 | dívida | `canonical_url` não tem índice único: concorrência extrema pode criar duas vagas com a mesma URL canônica (a checagem do serviço é best-effort) | F1-T07 | aberto |
| 2026-11-19 | dívida | revisão de duplicatas varre no máximo 5 000 vagas por chamada (`truncated` avisa); catálogo maior exigirá varredura incremental ou paginação | F1-T08+ | aberto |
| 2026-11-19 | dívida | O Alembic detecta os índices `ix_candidate_experiences_candidate_id` e `ix_candidate_skills_skill_id` no banco, ausentes dos metadados ORM desde a revisão 002. A comparação antes e depois da F1-T09 apontou as mesmas diferenças | F1 | aberto |

*(Testes vermelhos ou `xfail` ativos devem ser listados aqui com o motivo.)*

---

## 6. Decisões tomadas (resumo; detalhe em ADR quando relevante)

| Data | Decisão | Motivo | ADR |
|------|---------|--------|-----|
| 2026-12-01 | Analytics usa cadastro da candidatura para o funil e desempenho, e coleta da vaga para a demanda | O JP aprovou acompanhar os desfechos das candidaturas registradas no período e contar as vagas coletadas por competência. [Definições](analytics.md#período-e-dimensões-do-painel) | — |
| 2026-11-24 | Adiar embeddings multilíngues | A avaliação da F2-T06 fornece a linha de base determinística. A adoção exige evidência comparativa de ganho | [0012](adr/0012-adiar-embeddings-multilingues.md) |
| 2026-11-10 | Repositório GitHub: `JoaumPdr/jobpilot-ai` privado | Nome sugerido no PLANO.md, conta do JP | — |
| 2026-12-04 | Visibilidade pública confirmada pelo JP | Publicação da F7-T01 autorizada no repositório público | [0009](adr/0009-sincronizacao-github.md) |
| 2026-11-10 | Branch strategy: `main` → `develop` → `phase/*` | Modularidade, resiliência, gates por fase | 0009 (sincronização GitHub) |
| 2026-11-13 | Gerenciador de dependências: `uv` | Performance, lock file, grupos de dependências | 0008 |
| 2026-11-14 | Skills de agentes: versionar apenas o Alethe; skills de terceiros ficam fora do repo (`.gitignore`) | plugin de terceiros criava repositórios **públicos** por padrão e fixava outra conta do GitHub, inadequado a repo privado | — |
| 2026-11-14 | `ruff format --check` passa a rodar no CI | GUIA §B.8 exige lint **e** formatação; baseline aplicado antes de iniciar a F1 | — |
| 2026-11-16 | Divisão de responsabilidades documental: BACKLOG é fonte canônica das tarefas/critérios; ficha (`docs/tasks/`) detalha a execução; STATUS registra estado e retomada. Fichas são just-in-time e opcionais por complexidade; sem fichas retroativas para a F0 | eliminar ambiguidade e duplicação (o STATUS acumulava o plano da F1-T01) | — |
| 2026-11-16 | Perfil: e-mail único case-insensitive via `lower(email)`; `level` NULL = desconhecido; `years` em `candidate_skills` e `candidate_experiences` com CHECK; timestamps `TIMESTAMPTZ` com `now()` do servidor; `TEST_DATABASE_URL` isolada | decisões aprovadas pelo JP na preparação da F1-T01 | — |
| 2026-11-17 | `PATCH` de experiência revalida a faixa de datas combinando estado atual + payload e responde `422 invalid_data` (novo `InvalidDataError`) | a regra depende do estado gravado, não só do payload; separar `validation_error` (schema) de `invalid_data` (consistência) deixa o erro diagnosticável | — |
| 2026-11-17 | Vínculo por `canonical_name` cria a habilidade no catálogo quando ela não existe | permite registrar habilidades sem um passo prévio de curadoria; a duplicidade é fechada pela comparação case-insensitive na API | — |
| 2026-11-18 | Dedup do cadastro manual: camadas 1 (`source`+`external_id`) e 2 (`canonical_url`) → `409` com `details`; camada 3 (`fingerprint`) → `201` com `duplicates[]` | as duas primeiras identificam a mesma vaga; o fingerprint pode ser coincidência e a confirmação humana é da F1-T07 (nunca apagar/bloquear às cegas) | — |
| 2026-11-19 | Importação CSV usa `multipart/form-data` em `POST /jobs/import`, exige `title`/`company`/`description`/`url` e só aceita UTF-8 com vírgula | `url` é NOT NULL e base da dedup; adivinhar separador/codificação trocaria colunas silenciosamente (desvio do `PLANO.md` §6.1 documentado em `docs/import-csv.md`) | — |
| 2026-11-19 | Dedup da importação usa só as camadas 1 e 2 (contam em `duplicates`); o lote ignora a camada 3 | garante "reimportar o mesmo arquivo = 0 inserções"; o fingerprint provável continua na revisão humana da F1-T07 | — |
| 2026-11-19 | Importação em duas passadas com pré-carga de chaves em blocos de 500 e um único `commit` | uma consulta de dedup por linha levava ~32 s em 5 mil linhas; o alvo do RNF-09 é < 30 s (agora ~5 s) | — |
| 2026-11-19 | Camada 4 da dedup com RapidFuzz `token_set_ratio` (limiar 85) comparando títulos **na mesma empresa**, com grupos calculados sob demanda | implementa o `PLANO.md` §6.3 sem coluna nova; bloquear pela empresa evita ruído de cargos homônimos em empresas diferentes | — |
| 2026-11-19 | Revisão com `GET /jobs/duplicates`, `POST`/`DELETE /jobs/{job_id}/duplicate`; confirmação idempotente, `409` para trocar referência e `422` para cadeia/auto-referência | grava só `duplicate_of_job_id`, nunca apaga nem mescla; estados inconsistentes ficam diagnosticáveis | — |
| 2026-11-19 | Filtro por status da candidatura fica na F1-T10, após os modelos da F1-T09 | O JP aprovou entregar a listagem, a paginação e os demais filtros na F1-T08 | — |

---

## 7. Perguntas pendentes para o JP

- [ ] Confirmar se deseja configurar proteção de branch no GitHub (requer plano pago ou settings de admin) ou seguir por disciplina registrada no STATUS.md
- [x] O JP autorizou excluir `phase/00-fundacao` após a conferência da ponta em `develop` e na tag `fase-00`. Limpeza concluída em 2026-12-06.

---

## 8. Observações

- **Retomada da F7-T07:** o `STATUS.md` indicava que a inspeção inicial ainda estava pendente. O Git já estava na branch da tarefa, com alterações locais sobre a mesma base `f5f0527`. O JP confirmou a retomada desse trabalho e autorizou diagnosticar e corrigir a falha de saúde da API no Compose.

- **Divergência na retomada da Fase 5:** a tabela da §4 ainda marcava a Fase 4 em andamento na F4-T04. O GitHub confirmou as tags `fase-04` em `be137b1` e `v0.1.0` em `b36000c`. O JP autorizou corrigir a tabela e iniciar a F5-T01 de `develop` sincronizada em `b2f34aa`.

- **Base da Fase 2 (2026-11-23):** a tag `fase-01` continua apontando para o merge do gate em `bbea363`. A ponta de `develop` avançou para `e8d65d2` com o encerramento documental do [PR #27](https://github.com/JoaumPdr/jobpilot-ai/pull/27). Esse merge manteve a F2-T01 como ponto de retomada.
- **Divergência corrigida em 2026-11-18:** o §1 dizia último commit `396e851` (merge do PR #12) e push às 22:34 UTC; o Git/GitHub mostravam `05f69aa` ("docs(status): encerrar sessao...") com push às 22:35 UTC e CI verde (run `44191524901`). Era só documentação posterior ao merge; campos corrigidos. Nenhuma outra divergência.
- **Docker Desktop encerrou sozinho durante a sessão (2026-11-17):** a segunda execução completa de testes gerou 82 erros de conexão; o container `jobpilot-postgres` foi reiniciado (`docker compose up -d`) e a suíte voltou a verde (184 passed). Nenhuma falha de código.
- **Divergência corrigida em 2026-11-17:** o §1 dizia "F1-T02-b não iniciada; ficha a criar", mas o Git já tinha a ficha (`186b575`), a branch publicada e ~1.900 linhas de implementação não commitadas. Confiado o Git; STATUS corrigido e o trabalho revisado, testado e commitado (`d6513a6`, `eb7481d`). Nenhum outro campo divergia do remoto.
- **Divergência corrigida em 2026-11-16:** o §1 mostrava último commit `ff60748` e push 03:05 UTC; o Git/GitHub confirmam `9bc62d1` em `phase/01-nucleo-sem-ia`, push às 06:44 UTC (CI verde, run 43567810203). Corrigido; nenhum outro campo divergia.
- **MCP do GitHub:** indisponível nesta sessão; operações de consulta (PRs e CI) feitas com `gh` CLI autenticado. Git local segue como via de commits/push.
- Variáveis de ambiente novas desde a última sessão: `TEST_DATABASE_URL` (opcional; default deriva de `DATABASE_URL` + `_test`), documentada no `.env.example` e no README.
- **Divergência registrada (F1-T01):** o `PLANO.md` §5.1 prevê `years` em `candidate_skills`; a decisão de 2026-11-16 também alocou `years` em `candidate_experiences`. As duas colunas existem com CHECK `>= 0`; confirmar a duplicidade semântica antes da F1-T02.

---

## 9. Checklist de encerramento de sessão (conferir antes de parar)

- [x] Testes verdes **ou** falhas isoladas e listadas em §5
- [x] Adequação documental commitada, publicada e integrada pelo PR #16 com CI verde
- [x] Campos de sincronização da §1 atualizados (remoto, último push, PR aberto, CI no GitHub)
- [x] §1 e §3 atualizados com a próxima ação exata
- [x] `BACKLOG.md` marcado
- [x] Ficha da tarefa atual atualizada (se existir)
- [x] `RELATORIO.md` com nota curta da tarefa (se concluída) — a seção da Fase 1 será preenchida no gate da fase
- [x] `.env.example` sincronizado (se houve nova variável) — nenhuma variável nova
- [x] `uv.lock` commitado junto com o `pyproject.toml` (se houve mudança de dependência) — `python-multipart` (F1-T06) e `rapidfuzz` (F1-T07)
