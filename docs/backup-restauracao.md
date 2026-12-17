# Backup e restauração da distribuição local

Execute os comandos em PowerShell ou Bash, na raiz do JobPilot AI, com Docker Compose e o `.env` configurado. Os exemplos usam `jobpilot-local` para a instalação de origem. Se você escolheu outro nome, use-o nos comandos de origem. [Instalação local](../README.md#distribuição-local-com-docker-compose)

## O que preservar

- Guarde um backup do PostgreSQL. Ele inclui o catálogo de vagas, perfis, candidaturas, histórico, versões de currículo e os demais registros da aplicação.
- Guarde uma cópia privada do `.env` e anote a versão do JobPilot AI utilizada. O `.env` contém a configuração do pacote e pode conter senhas e chaves.
- Guarde os arquivos que você usa fora do JobPilot AI, como CSVs originais, currículos de origem e currículos exportados. Preserve-os separadamente do banco.

O volume `jobpilot-local_postgres_data` mantém o banco após reiniciar os serviços ou recriar os contêineres. Para encerrar a instalação preservando o volume, use `down` com os argumentos do pacote. A opção `--volumes` remove o volume e seus dados. [Referência do Docker Compose](https://docs.docker.com/reference/cli/docker/compose/down/)

## Gerar o backup

Crie um diretório privado fora do checkout. O exemplo usa `../jobpilot-backups` e um arquivo novo para cada backup. Use armazenamento criptografado, limite o acesso e mantenha outra cópia protegida para recuperar os dados se perder a máquina. Trate o arquivo do banco e o `.env` como dados sensíveis e guarde-os fora do Git.

Com o PostgreSQL da origem saudável, execute um comando por vez. Prossiga apenas após o anterior terminar com sucesso. Use a data e a hora da execução no lugar de `AAAA-MM-DD-HHMMSS`, com o mesmo valor nos três comandos. Confirme que o nome ainda está livre no diretório de backup do host.

```bash
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml exec -T postgres sh -ec 'umask 077; set -C; pg_dump -U jobpilot -d jobpilot -Fc > /tmp/jobpilot-AAAA-MM-DD-HHMMSS.dump'
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml cp postgres:/tmp/jobpilot-AAAA-MM-DD-HHMMSS.dump ../jobpilot-backups/jobpilot-AAAA-MM-DD-HHMMSS.dump
docker compose -p jobpilot-local -f docker-compose.yml -f docker-compose.local.yml exec -T postgres rm /tmp/jobpilot-AAAA-MM-DD-HHMMSS.dump
```

Confirme que o arquivo chegou ao diretório escolhido. Se a geração ou a cópia falhar, descarte apenas o arquivo incompleto que esta execução criou e tente novamente com outro nome. O `pg_dump` gera uma cópia consistente do banco, e `compose cp` transfere o arquivo binário diretamente para o host. [PostgreSQL `pg_dump`](https://www.postgresql.org/docs/16/app-pgdump.html) · [Docker Compose `cp`](https://docs.docker.com/reference/cli/docker/compose/cp/)

Guarde a cópia privada do `.env` e, junto ao backup, anote em local protegido a data e alguns dados esperados. Registre, por exemplo, uma vaga e uma candidatura conhecidas com o último estado do histórico. Isso permite conferir a recuperação se a origem ficar indisponível.

## Restaurar em um volume vazio

Use a mesma versão do JobPilot AI do backup e um arquivo de origem confiável. Copie o `.env` preservado para `../jobpilot-backups/recuperacao.env` e configure ali a senha do novo banco. Os comandos de recuperação selecionam esse arquivo com `--env-file`. Se a origem continuar rodando na mesma máquina, escolha portas livres para `JOBPILOT_API_PORT` e `JOBPILOT_DASHBOARD_PORT` no arquivo de recuperação. [Interpolação do Docker Compose](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/)

Use um projeto Compose novo. As consultas do exemplo devem voltar vazias. Se encontrar contêineres do projeto ou o volume `jobpilot-restore_postgres_data`, escolha um nome livre e troque `jobpilot-restore` nas consultas e em todos os comandos de recuperação.

```bash
docker ps --all --filter label=com.docker.compose.project=jobpilot-restore --format '{{.Names}}'
docker volume ls --quiet --filter name=jobpilot-restore_postgres_data
```

Suba somente o PostgreSQL antes da restauração. Deixe a API e a migração para depois, pois o dump já contém o esquema e a revisão do Alembic. Só prossiga para a cópia e a restauração se a consulta terminar com sucesso e retornar `0` tabelas. Use no `cp` o nome real do arquivo guardado.

```bash
docker compose --env-file ../jobpilot-backups/recuperacao.env -p jobpilot-restore -f docker-compose.yml -f docker-compose.local.yml up -d --wait postgres
docker compose --env-file ../jobpilot-backups/recuperacao.env -p jobpilot-restore -f docker-compose.yml -f docker-compose.local.yml exec -T postgres psql -U jobpilot -d jobpilot -Atc 'SELECT count(*) FROM information_schema.tables WHERE table_schema = current_schema()'
docker compose --env-file ../jobpilot-backups/recuperacao.env -p jobpilot-restore -f docker-compose.yml -f docker-compose.local.yml cp ../jobpilot-backups/jobpilot-AAAA-MM-DD-HHMMSS.dump postgres:/tmp/jobpilot-restore.dump
docker compose --env-file ../jobpilot-backups/recuperacao.env -p jobpilot-restore -f docker-compose.yml -f docker-compose.local.yml exec -T postgres sh -ec 'limpar() { rm -f /tmp/jobpilot-restore.dump; }; trap limpar EXIT; chmod 600 /tmp/jobpilot-restore.dump; pg_restore -U jobpilot -d jobpilot --single-transaction --no-owner --no-privileges /tmp/jobpilot-restore.dump'
```

O `pg_restore` aplica o arquivo em uma transação e encerra a operação se houver erro. O comando remove a cópia temporária do contêiner ao sair. Se a restauração falhar, confira o erro e o arquivo do host antes de repetir. [PostgreSQL `pg_restore`](https://www.postgresql.org/docs/16/app-pgrestore.html)

```bash
docker compose --env-file ../jobpilot-backups/recuperacao.env -p jobpilot-restore -f docker-compose.yml -f docker-compose.local.yml up --build --wait
```

Confira a conexão do painel com a API. Abra os registros anotados no backup e confirme os dados associados, como o histórico da candidatura ou as versões de currículo que espera recuperar. Continue usando `--env-file` e `-p jobpilot-restore` nos comandos da instalação recuperada.
