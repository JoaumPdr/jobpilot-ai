# ADR 0013 — Fontes locais BYOK e permissões por operação

Data de aceitação pelo JP — 2026-12-06.

## Contexto

O JobPilot AI é um projeto open source com distribuição oficial gratuita e não comercial. A licença MIT rege o código do cliente. Os direitos sobre anúncios, marcas e dados derivados pertencem aos respectivos titulares. Cada usuário opera sua própria instalação. O pacote distribui o cliente e suas instruções. As vagas chegam diretamente da fonte à instalação por ação do usuário.

## Decisão

Usar adaptadores síncronos atrás de `JobSource`, com HTTP, limites, validação e tratamento de falhas compartilhados. Cada usuário obtém suas próprias credenciais e consome sua quota. A distribuição dispensa intermediário central, credenciais coletivas, revenda e redistribuição pública do catálogo. Manual e CSV atendem ao uso essencial gratuito.

```mermaid
flowchart LR
    UI[Streamlit] --> API[FastAPI local]
    API --> S[Serviço de coleta e política da fonte]
    S --> A[Adaptador JobSource]
    A --> F[API oficial]
    S --> V[Resultados transitórios com atribuição]
    V --> API
    API --> UI
    UI -->|Salvar uma vaga escolhida| API
    S -->|Seleção autorizada| I[Importação estruturada]
    I --> B[(PostgreSQL local)]
```

O retorno à interface passa sempre pelo FastAPI. O registro de cada fonte declara operações permitidas e condições de retenção e atribuição. A aplicação verifica a decisão no ponto de uso, inclusive na leitura posterior para matching, analytics e análise por LLM. Credenciais válidas, uma flag de configuração ou a autorização para consulta não concedem direitos adicionais. Uma operação ambígua fica desabilitada e as demais seguem sua própria política. A evidência e a data da revisão ficam na [política de fontes](../privacy-and-sources.md).

## Alternativas consideradas

Um bloqueio único por fornecedor impediria busca legítima por causa de uma restrição de armazenamento. Um catálogo central ou uma chave compartilhada concentraria dados, quotas e custos. A execução local permite busca e exibição transitórias e, quando permitida, importação estruturada no catálogo do usuário.

## Consequências

O serviço usa `ImportBatch.kind=api` somente no fluxo de persistência. A deduplicação e a normalização continuam nos serviços de vagas. A autorização de matching local, LLM local, LLM externo e analytics é independente. A política de retenção alcança também cache, snapshots e backups quando aplicável. Antes de liberar persistência, verificar se a instalação consegue aplicar a exclusão exigida sem perder o histórico pessoal de candidaturas.

Na revisão de 16 de dezembro de 2026, o ticket #2035693 da Jooble fundamentou o salvamento seletivo. O FastAPI confirma a escolha com um comprovante temporário vinculado ao item original e grava somente esse item. A deduplicação mantém a primeira cópia, sem mesclar conteúdo ou transferir permissões. O lote API identifica a procedência no catálogo. A exclusão retira o conteúdo do anúncio e conserva o identificador necessário ao histórico pessoal. Os resumos de funil continuam contando os próprios eventos do usuário. Agrupamentos que usam dados das vagas exigem autorização de analytics. A premissa do JP para Remotive e Adzuna prepara o mesmo desenho. As operações reais seguem as evidências de cada fonte. [Matriz](../privacy-and-sources.md)

Para o gate da v1.0.0, validar no mínimo uma fonte externa utilizável no painel dentro das condições comprovadas. Se todas forem inviáveis, cabe ao JP escolher entre adiar o gate, avaliar uma alternativa autorizada ou rever expressamente o escopo da versão.
