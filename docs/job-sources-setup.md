# Configuração das fontes externas

O cadastro manual, a importação CSV e o acompanhamento de candidaturas funcionam sem contas nas fontes de vagas. Para as APIs autenticadas, **BYOK** significa que você obtém sua própria chave e a coloca no arquivo `.env` privado da sua instalação. Cada consulta usa a quota da sua conta. A Remotive dispensa cadastro e chave.

## Ativar e fazer a primeira busca

1. Na distribuição por Docker Compose, siga a instalação local do README. No fluxo de desenvolvimento, aplique as migrações com `uv run alembic upgrade head`. [Instalação local](../README.md#distribuição-local-com-docker-compose)
2. Edite o `.env` na raiz do projeto com a configuração da fonte escolhida. Use valores reais somente nesse arquivo privado.
3. Execute novamente o `up` da distribuição para aplicar as variáveis. No desenvolvimento, reinicie o FastAPI. Abra o Streamlit e entre em **Vagas → Fontes externas**.
4. Selecione as fontes disponíveis e preencha os filtros. Para testar a Jooble no Brasil, use **dados** nas palavras-chave e **Recife** em localidade. Comece com poucos resultados e uma página.
5. Abra o anúncio pelo botão com o nome da fonte. O link original abre diretamente. Se um anúncio oferecer **Salvar esta vaga**, acione o botão somente para aquela vaga.

## Remotive

Defina `REMOTIVE_ENABLED=true`. A pesquisa aceita palavras-chave, categoria e empresa. A vaga é remota e pode ter restrição de elegibilidade geográfica. A API publica anúncios com atraso de 24 horas. A instalação reserva até duas tentativas por minuto e quatro em 24 horas. A Remotive oferece resultados transitórios com atribuição clicável e link original. [API pública e termos](https://remotive.com/remote-jobs/api) · [Filtros e limites](https://github.com/remotive-com/remote-jobs-api)

## Jooble

Solicite a chave no domínio do seu mercado. Este cliente oferece Brasil (`BR`), Estados Unidos (`US`) e Reino Unido (`GB`). Use a chave correspondente ao país configurado. [Cadastro brasileiro](https://br.jooble.org/api/about) · [Guia oficial](https://help.jooble.org/en/support/solutions/articles/60000922689-how-to-connect-to-the-jooble-rest-api)

```dotenv
JOOBLE_ENABLED=true
JOOBLE_COUNTRY=BR
JOOBLE_API_KEY=exemplo-chave-jooble
```

Na busca, informe palavras-chave e localidade. Você pode escolher até cinco páginas, uma por envio. Cada página e cada tentativa usam uma requisição. A quota gratuita é de 100 requisições por chave e país e renova à meia-noite UTC. A data exibida é de atualização. O texto da vaga é um trecho. [Contrato da API](https://help.jooble.org/en/support/solutions/articles/60001448238-rest-api-documentation)

Em **Catálogo local**, encontre o anúncio salvo, selecione seu perfil e use **Acompanhar candidatura**. Se o anúncio já estiver no catálogo, a aplicação informa a duplicata. **Excluir dados da vaga** remove o conteúdo da fonte, mantendo a candidatura, os eventos e as entrevistas que você registrou. As operações de matching, ranking, análise com IA e exportação de conteúdo aguardam permissão específica.

## Adzuna

Crie uma conta, obtenha seu App ID e sua App Key e consulte os mercados e limites exibidos nela. O plano gratuito serve para avaliação. Use o Brasil (`br`) ou o Reino Unido (`gb`) quando o mercado estiver disponível na sua conta. Defina `ADZUNA_ACCESS_CONFIRMED=true` somente após verificar as condições de busca pessoal e exibição para o mercado escolhido. [Cadastro](https://developer.adzuna.com/signup) · [Termos e atribuição](https://developer.adzuna.com/docs/terms_of_service)

```dotenv
ADZUNA_ENABLED=true
ADZUNA_COUNTRY=br
ADZUNA_APP_ID=exemplo-id-adzuna
ADZUNA_APP_KEY=exemplo-chave-adzuna
ADZUNA_MINUTE_LIMIT=
ADZUNA_DAILY_LIMIT=
ADZUNA_ACCESS_CONFIRMED=false
```

Preencha os dois limites com os valores concedidos à conta. A busca aceita palavras-chave, categoria e localidade, até 50 vagas por página. O painel exibe descrições parciais e o salário anunciado quando identificado, com a indicação de período ausente se a resposta não o informar. As estimativas são omitidas. Os anúncios mantêm o crédito clicável da Adzuna e o redirecionamento original. O uso em seu plano e mercado precisa estar vigente.

## Resultados transitórios e falhas

Uma busca apresenta resultados transitórios. Somente o clique de salvamento de um anúncio autorizado cria um registro de vaga no PostgreSQL. A seleção da Jooble fica disponível na sessão local por até 20 minutos para que você possa escolher. Esse prazo é um limite técnico da aplicação. A Jooble confirmou cache de curta duração sem indicar um prazo contratual numérico. Proteja os backups locais e aplique a política de retenção também às cópias que incluam anúncios. [Matriz de permissões](privacy-and-sources.md)

| Mensagem | Ação |
|---|---|
| Desativada | Confira a variável `*_ENABLED` e reinicie a API depois de editar o `.env`. |
| Sem credenciais | Configure suas chaves no `.env` local. |
| Configuração incompleta | Confira o mercado e, para Adzuna, os limites exibidos na conta. |
| Em espera | Confira as condições da conta Adzuna e o acesso ao mercado. |
| Acesso recusado (401 ou 403) | Verifique o país da chave, a situação da conta e a validade da credencial. Para Jooble, confirme com o suporte se a chave regional está ativa. |
| Quota atingida (429) | Aguarde o prazo informado. Para a Jooble, a janela diária renova à meia-noite UTC. |
| Recurso retirado (410), falha de rede ou timeout | Confira a situação do endpoint oficial. As demais fontes seguem disponíveis conforme sua configuração. |

Para desligar uma fonte, defina sua variável `*_ENABLED=false` e reinicie a API. Para substituir a credencial, obtenha uma nova no fornecedor, atualize o `.env`, reinicie a API e revogue a anterior pelo portal ou suporte. Nunca envie credenciais em capturas de tela, logs ou issues.
