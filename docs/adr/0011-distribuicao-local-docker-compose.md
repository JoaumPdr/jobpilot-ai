# ADR 0011 — Distribuição local da v1.0.0 com Docker Compose
- Data: 2026-11-19
- Status: aceito

A [ADR 0015](0015-validacao-tecnica-independente.md) altera o critério de avaliação independente a partir de 2026-12-17. A decisão original sobre a distribuição permanece vigente.

## Contexto
O fluxo de desenvolvimento usa `uv` no host e já conta com um Docker Compose para PostgreSQL 16, com volume nomeado e verificação de saúde. A primeira distribuição precisa funcionar em uma máquina diferente da usada no desenvolvimento, preservar os dados do usuário e oferecer recuperação verificável.

## Decisão
Adotar Docker Compose para a primeira distribuição local e reproduzível da `v1.0.0`, com API FastAPI, interface Streamlit no navegador e PostgreSQL persistente, sem exigir Python, `uv` ou PostgreSQL instalados no host. A entrega inclui configuração inicial segura por `.env`, procedimentos documentados de backup e restauração e validação por uma terceira pessoa em ambiente limpo.

## Alternativas consideradas
- **Distribuir pelo fluxo de desenvolvimento com `uv`.** Reaproveita a instalação atual, mas exige preparar o ambiente Python e iniciar os componentes manualmente.
- **Empacotar para Docker Compose.** Reaproveita o serviço PostgreSQL existente e coordena a inicialização dos componentes. Exige Docker com Compose no host.
- **Distribuir por instalador gráfico ou executável independente.** Pode reduzir o uso do terminal, mas exige solução própria para preparar, atualizar e manter os serviços e os dados.

## Consequências
- API, interface e banco poderão subir de forma coordenada, preservando a arquitetura do monólito modular. A configuração de distribuição reaproveitará o PostgreSQL, seu volume e a verificação de saúde conforme aplicável.
- No Windows, o usuário poderá precisar do Docker Desktop. A primeira instalação envolve comandos de terminal e a edição do `.env`. A documentação indicará como proteger a configuração local e as cópias de dados.
- O gate da Fase 7 exigirá evidência de instalação por terceiro, persistência após reinício e recriação dos containers com o volume preservado e recuperação de dados a partir de um backup documentado.
- Uma experiência de instalação simplificada poderá ser avaliada para a `v1.1.0`: instalador gráfico para Windows, executável independente, assistente visual de configuração, atalho que gerencia serviços, atualizador automático, backup pela interface e diagnóstico visual avançado.

## Implementação

O arquivo `docker-compose.local.yml` complementa a configuração PostgreSQL de desenvolvimento. Usa projeto e volume próprios para a distribuição, publica API e painel em loopback e conecta o painel pelo endereço interno da API. O serviço de migração executa uma vez por inicialização e a API aguarda sua conclusão bem-sucedida. API e painel compartilham uma imagem com versões do Python e do `uv` fixadas e dependências do lockfile. [Primeira execução](../../README.md#distribuição-local-com-docker-compose) · [Ficha da F7-T06](../tasks/FASE-07/F7-T06.md)

A F7-T07 monta a senha do PostgreSQL como segredo somente no banco, na migração e na API. O Compose repassa à API as variáveis das funções suportadas. A aplicação valida a configuração na inicialização e identifica as variáveis inválidas sem expor seus valores. [Ficha da F7-T07](../tasks/FASE-07/F7-T07.md)
