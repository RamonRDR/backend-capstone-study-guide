# Tudo com um comando

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Subir a API e o banco a partir de uma cópia limpa com um comando

## Pré-requisitos

[Uma imagem para o Stockhouse](../an-image-for-stockhouse/README.pt-BR.md), com tudo em commits e o serviço do `uvicorn` parado, porque a porta 8000 é necessária. Sem o Docker, leia as saídas e responda aos itens 1 a 3 da atividade no papel.

## Conceitos

Para iniciar o Stockhouse hoje, uma pessoa inicia o PostgreSQL, espera, define o endereço, migra e inicia o serviço, nessa ordem. Quem esquece a migração vê 503. Quem não espera vê um erro de conexão. Instruções com uma ordem dentro são um programa que as pessoas executam à mão.

O `compose.yaml` escreve essa ordem. Ele tem três serviços, e cada um espera um **fato**, não um tempo:

| Serviço | Espera | Depois |
|---|---|---|
| `database` | Nada | Continua no ar e diz quando responde |
| `migrate` | `service_healthy`: o banco responde | Executa uma vez e termina |
| `api` | `service_completed_successfully`: a migração terminou com 0 | Continua no ar e fica saudável quando `/ready` responde 200 |

`migrate` e `api` usam a mesma imagem com comandos diferentes. Os dois rodam com arquivos que não conseguem mudar (`read_only`) e sem os poderes extras do Linux (`cap_drop`), porque o serviço não precisa de nenhum dos dois. O custo é mais um arquivo para manter certo. Em troca, ele é testado cada vez que alguém inicia o projeto.

## Exemplos

O novo `compose.yaml` entra no lugar daquele do M00. O nome do projeto e o volume são os mesmos, então os seus dados continuam:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/compose.yaml .
docker compose up --build --detach --wait
docker compose ps --all --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}"
docker compose run --rm api python -m app.seed
```

Depois pergunte, como um cliente faz. No PowerShell, escreva `curl.exe`:

```bash
curl http://127.0.0.1:8000/ready
docker compose exec api id -u
```

## Resultados esperados

Executado no Linux com Docker e encurtado. O início completo levou 6 s aqui, com os pacotes já em uma camada:

```text
SERVICE    STATUS                     PORTS
api        Up 2 seconds (healthy)     127.0.0.1:8000->8000/tcp
database   Up 9 seconds (healthy)     127.0.0.1:5433->5432/tcp
migrate    Exited (0) 3 seconds ago

0 movements added.
{"status":"ready"}
10001
```

`Exited (0)` é o resultado bom para o `migrate`: ele fez o trabalho e saiu. Com um banco novo, o seed diz `7 movements added.` De agora em diante, para trabalhar fora do container, inicie só o banco com `docker compose up --detach --wait database`.

## Erros comuns

"Port is already allocated": o `uvicorn` ainda está no ar, ou defina `STOCKHOUSE_PORT` com outro número. Mudar o código e iniciar sem `--build`: a imagem antiga roda, e a mudança "não funciona". Ler `Exited (0)` como falha. Esquecer o `--wait`: o comando volta antes de o serviço estar pronto, e o próximo falha.

## Segurança

Todas as portas só estão abertas para `127.0.0.1`. Sem esse endereço na frente, a porta ficaria aberta para a sua rede, com uma senha pública atrás. `docker compose down` mantém os dados. `docker compose down --volumes` apaga o banco do projeto daquela pasta.

## Atividade guiada

Faça o commit. Depois crie uma segunda cópia, que você pode quebrar sem mexer nos seus dados:

```bash
git clone . ../stockhouse-clean
cd ../stockhouse-clean
```

O Compose lê um arquivo `.env` da pasta. Crie-o ali, com outro nome, outra imagem e outras portas:

```text
COMPOSE_PROJECT_NAME=stockhouse-clean
STOCKHOUSE_VERSION=clean
STOCKHOUSE_PORT=8001
STOCKHOUSE_DB_PORT=5434
```

Inicie com o mesmo comando. Depois preveja e tente. Entre os itens, execute `docker compose down --volumes` e `git restore compose.yaml`.

1. `docker compose exec api touch /srv/stockhouse/x` e depois o mesmo com `/tmp/x`. O que você faria se um dia o serviço precisasse escrever um arquivo?
2. No endereço, troque `@database:5432` por `@127.0.0.1:5432`, "porque o banco está na minha máquina". Qual serviço falha primeiro, e o que acontece com `api`?
3. Em `migrate`, troque `service_healthy` por `service_started`. Inicie a partir de um banco vazio três vezes. Você aceitaria essa mudança se ela funcionar?

No fim, execute `docker compose down --volumes` ali, volte para `my-stockhouse` e apague a pasta `stockhouse-clean`. Compare com a [resposta](../answers/README.pt-BR.md#tudo-com-um-comando).

## Resumo

Um comando inicia tudo porque a ordem está escrita como fatos: o banco responde, a migração deu certo, o serviço está pronto. Um passo que falha para os que vêm depois.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Uma imagem para o Stockhouse](../an-image-for-stockhouse/README.pt-BR.md) · [Próxima: Configuração por ambiente](../configuration-per-environment/README.pt-BR.md)
