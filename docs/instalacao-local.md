# Instalação local do JobPilot AI

## Distribuição local com Docker Compose

### Pré-requisitos do pacote

- Git para obter o código e um navegador para abrir o painel.
- Docker iniciado em modo de contêineres Linux, com o comando `docker compose`. No Windows, inicie o Docker Desktop antes de abrir o terminal. [Instalação do Compose](https://docs.docker.com/compose/install/)
- Acesso à internet na primeira construção para obter imagens e dependências. O pacote inclui Python, `uv` e PostgreSQL nos contêineres.

Confira se `docker version` mostra o servidor e se `docker compose version` informa a versão do plugin. A distribuição usa `!reset` e `up --wait`. Se o Compose não reconhecer esses recursos, atualize o plugin. [Combinação de arquivos Compose](https://docs.docker.com/reference/compose-file/merge/) · [Opções de inicialização](https://docs.docker.com/reference/cli/docker/compose/up/)

### Instalar e configurar

```bash
git clone --branch phase/07-hardening-release https://github.com/JoaumPdr/jobpilot-ai.git
cd jobpilot-ai
git rev-parse HEAD
```

Se recebeu um commit específico para testar, selecione-o com `git switch --detach SHA_DO_CANDIDATO` após substituir `SHA_DO_CANDIDATO` pelo valor informado. Registre o resultado de `git rev-parse HEAD` junto à cópia privada da configuração e aos backups.

Em uma instalação nova, copie `compose.env.example` para `.env`. No PowerShell, execute `Copy-Item -LiteralPath compose.env.example -Destination .env`. No Bash, execute `cp compose.env.example .env`. Se a instalação já tiver um `.env`, edite o arquivo existente.

Edite o `.env` na raiz do projeto. Preencha `JOBPILOT_POSTGRES_PASSWORD` com uma senha própria em uma única linha. Use aspas simples ao redor do valor se a senha contiver caracteres como `$` ou `#`. O Compose monta a senha como segredo somente no PostgreSQL, na migração e na API. Guarde o arquivo localmente.

Em uma instalação anterior, mantenha senha, portas e nome do projeto. Acrescente ao `.env` as opções `COMPOSE_FILE` e `COMPOSE_PATH_SEPARATOR` do novo modelo e defina `COMPOSE_PROJECT_NAME` com o nome usado na instalação original (padrão `jobpilot-local`). Esse nome determina qual volume será montado. Use um checkout separado para desenvolvimento, com o modelo `.env.example`.

Na primeira execução, você pode deixar `LLM_PROVIDER` vazio. Cadastro de vagas, busca, matching determinístico e gestão de candidaturas funcionam sem credenciais de IA. `fake` usa respostas fictícias para testes. `ollama` exige `LLM_MODEL` e um servidor Ollama acessível no loopback da API. O Ollama instalado no host pode ser usado pelo [fluxo de desenvolvimento local](desenvolvimento.md#provedor-llm-opcional). Os provedores atuais dispensam chave de IA. As chaves opcionais de Jooble e Adzuna são credenciais das fontes de vagas. [Guia de fontes externas](job-sources-setup.md)

### Iniciar e conferir os serviços

O modelo do pacote seleciona os dois arquivos Compose na ordem correta. Na raiz do checkout, confira que `config --services` lista postgres, migrate, api e dashboard. Se aparecer apenas postgres, confira o diretório, o arquivo `.env` e as variáveis `COMPOSE_*` já exportadas pelo terminal antes de iniciar. A opção `--quiet` valida a configuração sem imprimir valores privados.

```bash
docker compose config --quiet
docker compose config --services
docker compose up --build --wait
docker compose ps --all
```

Após o `up`, `postgres`, `api` e `dashboard` devem estar saudáveis, e `migrate` deve ter encerrado com código `0`. Abra [o painel](http://127.0.0.1:8501) e confirme **API conectada e operacional** na página **Conexão com a API**. A documentação interativa fica em [Swagger UI](http://127.0.0.1:8000/docs). Se uma porta estiver ocupada, ajuste `JOBPILOT_DASHBOARD_PORT` ou `JOBPILOT_API_PORT` no `.env`, execute `up` novamente e use a nova porta no navegador.

O Compose aguarda o PostgreSQL, aplica as migrações e inicia a API e o painel. O painel usa a API da rede interna. O PostgreSQL da distribuição fica nessa rede e guarda o catálogo no volume nomeado `jobpilot-local_postgres_data`.

### Conferir a persistência e recuperar os dados

Para verificar o catálogo, siga o [exemplo de primeira vaga](uso.md#primeira-vaga-no-catálogo). Execute `restart` com os mesmos argumentos do pacote para reiniciar os serviços e confira a vaga novamente. Para recriar os contêineres preservando o banco, execute `down` e repita o `up` acima. A vaga deve continuar consultável.

```bash
docker compose restart
docker compose down
```

Siga o procedimento de backup para guardar uma cópia do banco fora do Docker e recuperar os dados em um volume vazio. [Backup e restauração](backup-restauracao.md)

### Diagnosticar a inicialização

Se a inicialização falhar, consulte os logs com os mesmos argumentos do Compose. O serviço `migrate` termina após aplicar o esquema.

```bash
docker compose logs postgres migrate api dashboard
```

Confira a variável indicada no diagnóstico. Se a falha ocorrer na conexão da migração com o PostgreSQL, verifique `JOBPILOT_POSTGRES_PASSWORD`. Em um volume já inicializado, a senha em `.env` precisa corresponder à senha do banco. Depois de corrigir a configuração, repita o comando `up`. Se corrigiu a senha, acrescente `--force-recreate` para remontar o segredo nos contêineres. O volume do PostgreSQL é preservado.

Se algum serviço continuar `unhealthy`, registre qual serviço falhou, a revisão e as versões de Docker e Compose. Remova segredos e dados pessoais antes de compartilhar trechos de log. Na primeira instalação independente, PostgreSQL e API falharam nas sondas em tentativas diferentes. [Relato do ambiente observado](tasks/FASE-07/F7-T09-a.md)

### Atualizar, parar e desinstalar

1. Anote o SHA atual com `git rev-parse HEAD`, o nome do projeto e os IDs de registros conhecidos. Faça o [backup do banco e da configuração](backup-restauracao.md). Confirme a cópia fora dos contêineres.
2. Execute `docker compose down` para parar e remover os contêineres preservando o volume. Use `git fetch origin` e `git switch --detach SHA_DA_NOVA_REVISAO`, substituindo o marcador pelo SHA que pretende instalar. Confira o resultado com `git rev-parse HEAD`.
3. Mantenha o mesmo projeto, senha e volume. Confira os serviços e repita `docker compose up --build --wait`. Verifique saúde, saída da migração, a vaga no painel e os IDs na API. Se precisar voltar a um esquema anterior, restaure o backup em projeto vazio com a revisão correspondente.
4. Para desinstalar preservando os dados, execute `docker compose down`. Guarde o volume, o backup e o `.env` privado. A exclusão definitiva de um volume é irreversível e exige conferir separadamente o nome e o backup restaurável.

A distribuição atual depende do clone e da construção local. Imagens publicadas em registry, instalador e atualização automática são possibilidades futuras.
