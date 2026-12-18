# JobPilot AI

**Português** · [English](README.en.md) · [Repositório](https://github.com/JoaumPdr/jobpilot-ai)

[![CI do candidato da Fase 7](https://github.com/JoaumPdr/jobpilot-ai/actions/workflows/ci.yml/badge.svg?branch=phase%2F07-hardening-release)](https://github.com/JoaumPdr/jobpilot-ai/actions/workflows/ci.yml?query=branch%3Aphase%2F07-hardening-release)

JobPilot AI é um assistente pessoal para buscar e analisar vagas e acompanhar candidaturas. Demonstra engenharia de software, engenharia de dados e orquestração multiagente com a Alethe.

## Por onde começar

| Se você quer | Consulte |
| --- | --- |
| Instalar, configurar ou diagnosticar o pacote local | [Guia de instalação](docs/instalacao-local.md) |
| Cadastrar uma vaga fictícia, calcular matching, revisar currículo ou registrar entrevista | [Guia de uso](docs/uso.md) |
| Copiar ou restaurar seus dados | [Backup e restauração](docs/backup-restauracao.md) |
| Preparar o ambiente de desenvolvimento e rodar testes | [Guia de desenvolvimento](docs/desenvolvimento.md) |
| Contribuir ou relatar um problema | [Guia de contribuição](CONTRIBUTING.md) |
| Consultar arquitetura, decisões e evidências | [Arquitetura técnica](Technical_Architecture.md) · [Relatório técnico](RELATORIO.md) · [Changelog](CHANGELOG.md) |

Os guias operacionais e de manutenção estão em português. Com a API em execução, consulte a referência interativa no Swagger UI.

## Status Atual

**Fase 7, candidato à v1.0.0.** A branch `phase/07-hardening-release` contém o pacote local. A equipe exercitou a instalação com volume vazio, a persistência e a restauração. No primeiro ensaio independente em ambiente limpo, a subida pública falhou duas vezes no ambiente testado e a subida assistida funcionou. Uma cópia reativada exibiu a mesma vaga após o reinício. A sequência original terminou com os critérios 16–19 bloqueados. Eles abrangem recriação, backup, destino vazio e restauração. O ensaio independente final aguarda execução. [Ensaio inicial](docs/tasks/FASE-07/F7-T09-a.md) · [Auditoria](docs/tasks/FASE-07/F7-T09-b.md)

O [MVP v0.1.0](https://github.com/JoaumPdr/jobpilot-ai/releases/tag/v0.1.0) cobre perfil, catálogo, matching determinístico, análise opcional com IA e orquestração por lote. Os marcos posteriores [fase-05](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-05) e [fase-06](https://github.com/JoaumPdr/jobpilot-ai/tree/fase-06) acrescentam revisão de currículo, painel, entrevistas e analytics. [Roadmap](docs/BACKLOG.md)

## Distribuição local com Docker Compose

Use Git, navegador, Docker em modo de contêineres Linux e um plugin Compose que reconheça `!reset` e `up --wait`. A primeira construção requer internet. O pacote inclui Python, uv e PostgreSQL.

<a id="instalar-e-configurar"></a>

Siga o [guia de instalação](docs/instalacao-local.md) para obter a revisão do candidato, copiar `compose.env.example` para um `.env` privado e preencher `JOBPILOT_POSTGRES_PASSWORD`. Após a subida, confirme que PostgreSQL, API e painel estão saudáveis e que a migração terminou com código zero. Abra o [painel](http://127.0.0.1:8501) e selecione **Conexão com a API**. Use o [Swagger UI](http://127.0.0.1:8000/docs) para criar um perfil ou cadastrar uma vaga avulsa. Catálogo, matching determinístico e acompanhamento de candidaturas funcionam com a IA desativada. [Exemplos de uso](docs/uso.md) · [Backup e restauração](docs/backup-restauracao.md)

<a id="painel-streamlit"></a>

## Capturas do painel

As telas foram capturadas no painel em execução com dados fictícios. [Registro das capturas](docs/tasks/FASE-06/F6-T06.md)

![Analytics com filtros por data, taxas do funil, demanda por competência e desempenho por fonte](docs/images/dashboard/analytics.png)

[Ranking e evidências de pontuação](docs/images/dashboard/ranking.png) · [Candidaturas e histórico de entrevistas](docs/images/dashboard/candidaturas.png)

## Arquitetura Resumida

```mermaid
flowchart LR
  Browser --> Streamlit
  Browser --> Swagger
  Streamlit --> FastAPI
  Swagger --> FastAPI
  FastAPI --> Services
  Services --> PostgreSQL
  FastAPI --> LangGraph
  LangGraph --> Services
  Services -.-> Ollama
```

[Arquitetura técnica, dados e implantação](Technical_Architecture.md)

## Princípios, privacidade e licença

O sistema recomenda e prepara. Você revisa, decide e envia suas candidaturas. A revisão de currículo usa fatos sustentados por evidências. A aplicação valida a saída do LLM e usa regras determinísticas em Python onde elas bastam.

A base local pode conter dados pessoais. Mantenha `.env`, currículos, dumps e backups privados. O acesso a vagas externas depende dos termos e da configuração de cada fonte. A licença MIT cobre o código. [Privacidade e fontes](docs/privacy-and-sources.md) · [Licença MIT](LICENSE)

## Roteiros de referência

| Você procura | Consulte |
| --- | --- |
| <a id="instalação"></a><a id="configuração"></a> Ambiente e testes de desenvolvimento | [Desenvolvimento](docs/desenvolvimento.md) |
| <a id="fluxo-da-fase-1"></a> Cadastro, importação e candidaturas | [Fluxo da Fase 1](docs/uso.md#fluxo-da-fase-1) |
| <a id="fluxo-da-fase-2"></a> Matching | [Fluxo da Fase 2](docs/uso.md#fluxo-da-fase-2) |
| <a id="fluxo-da-fase-3"></a> Análise opcional com IA | [Fluxo da Fase 3](docs/uso.md#fluxo-da-fase-3) |
| <a id="executar-um-lote-pela-api"></a> Execução em lote | [Pipeline pela API](docs/uso.md#executar-um-lote-pela-api) |
| <a id="revisar-a-estrutura-do-currículo-base"></a> Currículo | [Revisão do currículo base](docs/uso.md#revisar-a-estrutura-do-currículo-base) |
| <a id="primeira-busca-na-remotive"></a> Primeira busca externa | [Remotive](docs/desenvolvimento.md#primeira-busca-na-remotive) |
