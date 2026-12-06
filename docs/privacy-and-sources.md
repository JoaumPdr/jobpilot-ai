# JobPilot AI — Privacidade e Fontes de Vagas

> Documento base da política de privacidade (LGPD) e regras para fontes externas de vagas.
> Atualizado a cada nova fonte de vagas adicionada.

---

## 1. Privacidade de dados (LGPD)

O JobPilot AI é um assistente pessoal para gerir candidaturas a vagas. Os dados tratados incluem:

- **Dados do candidato:** nome, e-mail, currículo em texto, skills, experiências, formação, idiomas, preferências de emprego.
- **Dados de vagas:** título, empresa, descrição, localização, modalidade, senioridade, URL, salário.
- **Dados de candidaturas:** status, histórico de mudanças, observações.

### Princípios aplicados

1. **Minimização de dados:** Apenas os dados necessários para o funcionamento do sistema são coletados e armazenados.
2. **Nenhum dado pessoal em logs:** Textos de currículo, nomes, e-mails e outros PII **nunca** são gravados em logs.
3. **Dados do usuário ficam local:** O banco de dados PostgreSQL roda localmente (Docker Compose). Nenhum dado é enviado a terceiros sem ação explícita do usuário.
4. **LLM recebe dados mínimos:** Quando a camada LLM é usada (Fase 3+), apenas o estritamente necessário é enviado ao provedor, e a descrição da vaga é tratada como *dado delimitado*, nunca como instrução.
5. **Direito do usuário:** O usuário pode editar, excluir ou exportar seus dados a qualquer momento (via API ou interface).

### Variáveis de ambiente

Segredos (chaves de API, senhas de banco) ficam exclusivamente no arquivo `.env`, que **não é versionado**. O `.env.example` contém apenas placeholders sem valores reais.

---

## 2. Política de fontes de vagas

O JobPilot AI obtém vagas das seguintes fontes, em ordem de preferência:

| Fonte | Método | Autorizada? | Observações |
|-------|--------|-------------|-------------|
| Entrada manual | Usuário cadastra via API | ✅ Sim | Fonte primária do MVP |
| CSV | Usuário importa arquivo | ✅ Sim | Validação linha a linha, relatório de erros |
| APIs oficiais | Coletor autorizado (Fase 7) | ⚠️ Condicional | Somente com API oficial/feed permitido, respeitando termos de uso e rate limits |
| Scraping | Extração automática de sites | ❌ Não | **Não é feito.** Nunca contornar login, CAPTCHA ou proteções. |

O adaptador brasileiro da Jooble é exercitado com HTTP simulado. Em 6 de dezembro de 2026 o JP confirmou que a resposta sobre a instalação pessoal seguia pendente. O registro da aplicação bloqueia consulta e exibição antes da rede. A chave fica em `SecretStr` e entra somente no caminho HTTPS da chamada autorizada. A quota no PostgreSQL usa um resumo da chave por país. [Cadastro e gestão da chave](../README.md#jooble-brasil)

### Fonte do golden set

A avaliação da F2-T06 usa fatos técnicos expurgados de uma edição aberta
do Djinni Recruitment Dataset, publicada sob MIT. O benchmark roda
localmente a partir do snapshot em `data/golden/`. A curadoria omite
currículos, nomes, contatos, locais e links de anúncio.
[Procedência e protocolo](../data/golden/README.md)

### Permissões por operação para a v1.0.0

Revisão documental de 6 de dezembro de 2026. A integração Remotive permite busca e exibição transitórias por ação explícita. A quota registra apenas metadados de acesso. O adaptador Jooble foi validado com dados sintéticos. A elegibilidade para a instalação pessoal continua pendente. Uma conta habilitada no fornecedor dá acesso técnico à API. A aplicação também precisa cumprir as condições da operação solicitada. Cada usuário utiliza a própria conta quando exigida.

| Operação | Remotive | Jooble | Adzuna |
|---|---|---|---|
| Consulta | API pública para divulgar vagas remotas | Busca documentada para integradores com chave regional. Confirmar elegibilidade de uma instalação pessoal sem site público | Busca pessoal por emprego expressamente permitida, conforme acesso concedido à conta |
| Exibição | Com crédito à Remotive, link original e acesso ao anúncio sem exigir cadastro | A documentação prevê exibição de resultados. Confirmar condições para o cliente local e crédito exigido | Permitida com marca e link exigidos por anúncio. Preservar o redirecionamento fornecido |
| Persistência local | Pendente | Pendente | Pendente |
| Matching determinístico local e ranking | Pendente | Pendente | Pendente |
| LLM local | Pendente | Pendente | Pendente |
| LLM externo | Pendente | Pendente | Pendente |
| Analytics | Pendente | Pendente | Pesquisa pessoal ou acadêmica consta nos termos, com condições específicas. Analytics do produto pendente |
| Retenção e exclusão | Prazo de cache e cópias duráveis pendentes | Prazo e condições de exclusão pendentes | Revogação exige remoção de dados exibidos. Prazo de retenção local, cache e backups pendentes |
| Atribuição | Identificar a Remotive como origem e preservar sua URL | Preservar origem e URL retornadas. Confirmar a forma de atribuição com a Jooble | Marca Adzuna com ao menos 116 × 23 px e link regional. Estimativas Jobsworth têm marca, texto e destino próprios |

**Remotive.** Busca sem chave. Há atraso de 24 horas na publicação pela API. O fornecedor recomenda até quatro consultas por dia e informa que mais de duas por minuto podem resultar em bloqueio. Aplicar o orçamento a todas as pesquisas da instalação, inclusive tentativas repetidas. O link de candidatura deve passar pela Remotive. A divulgação tem restrições sobre envio dos anúncios a outras plataformas. [API pública](https://remotive.com/remote-jobs/api) · [Instruções e limites](https://github.com/remotive-com/remote-jobs-api) · [Termos gerais](https://support.remotive.com/en/article/terms-of-service-u4kbkf/)

**Jooble.** A chave gratuita é individual por país e chega por e-mail após o cadastro regional. A documentação indica 100 requisições diárias por chave e país, com reposição à meia-noite UTC. O formulário solicita dados de contato e site. A chave integra o caminho HTTP e precisa ser suprimida de logs, exceções e telemetria. O resultado contém trecho da descrição e data de atualização. [Cadastro brasileiro](https://br.jooble.org/api/about) · [Contrato técnico e quotas](https://help.jooble.org/en/support/solutions/articles/60001448238) · [Conexão](https://help.jooble.org/en/support/solutions/articles/60000922689-how-to-connect-to-the-jooble-rest-api) · [Termos gerais](https://br.jooble.org/info/terms)

**Adzuna.** A conta recebe credenciais gratuitas para avaliação. Os limites e planos disponíveis aparecem na conta. Os termos distinguem a busca pessoal da avaliação de 14 dias por organizações e reservam outros usos a acordo escrito. Para uso continuado, confirmar o plano aplicável ao usuário. Suprimir App ID e App Key dos registros de requisição. Preservar a distinção entre salário anunciado e estimativa. [Cadastro](https://developer.adzuna.com/signup) · [Busca](https://developer.adzuna.com/docs/search) · [Termos da API e obrigações de atribuição](https://developer.adzuna.com/docs/terms_of_service)

Uma célula pendente mantém aquela operação desabilitada. Busca e exibição transitórias exigem apenas as permissões correspondentes e as condições da fonte. Nesse fluxo, descartar os anúncios ao fim da interação e impedir cópias em banco, relatórios persistidos, cache do painel, logs ou serviços de IA. Antes de permitir importação, conferir retenção, exclusão e a possibilidade de aplicar as restrições em todas as leituras subsequentes. Se uma duplicata tiver mais de uma origem, preservar a procedência e impedir que a deduplicação amplie permissões. O JP consultará os fornecedores sobre as lacunas. Registrar a resposta, sua abrangência e a data antes de liberar cada operação.

Após a v1.0.0 poderão ser avaliados os quadros de carreira Greenhouse, Lever e Ashby. Gupy depende de API ou feed com autorização verificável para este uso. [Decisão de arquitetura](adr/0013-fontes-locais-por-capacidade.md)

### Checklist para nova fonte (Fase 7-T03)

Antes de adicionar qualquer coletor de vagas externo:

- [ ] A fonte disponibiliza API oficial ou feed público permitido.
- [ ] Registrar evidência e data para cada operação, condições de acesso, atribuição, retenção e exclusão. Testar a desativação das capacidades pendentes.
- [ ] O coletor respeita rate limits e limites de quota da fonte.
- [ ] O coletor pode ser desabilitado a qualquer momento.
- [ ] Nenhum dado pessoal do candidato é enviado à fonte externa.
- [ ] `docs/privacy-and-sources.md` foi atualizado com a nova fonte.
- [ ] ADR registrado para a decisão de adicionar a fonte.

---

## 3. Dados não confiáveis

Respostas de LLM e dados de fontes externas são tratados como **dados não confiáveis**:

- Saídas de LLM são validadas por Pydantic antes de serem persistidas.
- Itens sem evidência vão para `unknown_requirements`, nunca são inventados.
- Currículo do usuário nunca é inventado ou alterado automaticamente sem aprovação explícita (Fase 5).
