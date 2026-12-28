# Preparar o ambiente

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Instalar os pacotes travados e iniciar o PostgreSQL com o Docker ou sem ele

## Pré-requisitos

[O projeto Stockhouse](../the-stockhouse-project/README.pt-BR.md), [Python 3.12](https://www.python.org/downloads/) ou mais recente, e [Docker](https://docs.docker.com/get-started/get-docker/) ou [PostgreSQL 17](https://www.postgresql.org/download/). Você só precisa de um dos dois últimos.

## Conceitos

O serviço tem três partes para preparar: os pacotes, um servidor de banco de dados e o endereço que liga os dois.

- **Pacotes:** `requirements/dev.in` tem os poucos que escolhemos. `requirements/dev.txt` é gerado a partir dele e trava cada pacote com a versão exata e um hash do conteúdo. Com `--require-hashes`, o pip recusa um arquivo diferente do que testamos.
- **Servidor:** o PostgreSQL é um programa que fica rodando e espera conexões. Isso é diferente do SQLite, que é só um arquivo. Um servidor pode estar parado, ocupado ou fora de alcance, e o seu serviço precisa conviver com isso.
- **Endereço:** usuário, senha, máquina, porta e nome do banco, em uma variável de ambiente. O código é o mesmo em toda máquina, e só o endereço muda.

## Exemplos

Primeiro, traga a lista de pacotes e o arquivo do banco para a sua pasta e entre nela. Estes comandos funcionam no Bash e no PowerShell. Se `python` não existir na sua máquina Linux ou macOS, use `python3` para criar o ambiente:

```bash
cp -r backend-capstone-study-guide/stockhouse/requirements my-stockhouse/
cp backend-capstone-study-guide/stockhouse/compose.yaml my-stockhouse/
cd my-stockhouse
python -m venv .venv
```

Ative o ambiente. No Bash:

```bash
source .venv/bin/activate
```

No PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instale os pacotes:

```bash
python -m pip install --require-hashes -r requirements/dev.txt
```

Com o Docker, um comando inicia o PostgreSQL e espera até ele responder:

```bash
docker compose up --detach --wait
docker compose ps
```

Sem o Docker, abra o `psql` como administrador do seu PostgreSQL e crie o mesmo usuário e o mesmo banco. No Linux o comando costuma ser `sudo -u postgres psql`. No Windows, abra "SQL Shell (psql)" pelo menu Iniciar:

```sql
CREATE ROLE stockhouse LOGIN PASSWORD 'practice-only';
CREATE DATABASE stockhouse OWNER stockhouse;
```

Depois defina o endereço. Aqui o Docker usa a porta 5433, para não colidir com um PostgreSQL que você já tenha. No Bash:

```bash
export STOCKHOUSE_DATABASE_URL="postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse"
```

No PowerShell:

```powershell
$env:STOCKHOUSE_DATABASE_URL = "postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse"
```

Sem o Docker, escreva 5432 no lugar de 5433. Essa é a porta comum de um PostgreSQL instalado.

## Resultados esperados

Os testes do marco usam as três partes juntas, então são a melhor conferência do ambiente:

```bash
python -m pytest -q
```

O tempo muda a cada execução:

```text
.........                                                                [100%]
9 passed in 0.20s
```

Isto foi executado no Linux com o PostgreSQL 17 no Docker. O projeto executa os mesmos testes no Windows, com o PostgreSQL instalado direto, a cada mudança.

## Erros comuns

"STOCKHOUSE_DATABASE_URL must be set": a variável só existe no terminal em que você a escreveu, então defina de novo em cada terminal novo. "No module named pytest": o ambiente não está ativo. O PowerShell se recusa a executar `Activate.ps1`: permita só nesta janela com `Set-ExecutionPolicy -Scope Process RemoteSigned`. "Port is already allocated": outra coisa usa a 5433. Defina `STOCKHOUSE_DB_PORT` com outro número antes do `docker compose up` e use o mesmo número no endereço.

## Segurança

A senha `practice-only` é pública. Isso é aceitável porque o container só escuta em `127.0.0.1` e guarda dados inventados. Nunca use essa senha em outra coisa. `docker compose stop` guarda os dados. `docker compose down --volumes` apaga o banco de prática do Stockhouse, com tudo o que há nele.

## Atividade guiada

Com os nove testes passando, quebre uma parte de cada vez. Antes de cada execução, escreva o que você espera: quantos testes falham e que mensagem vai aparecer. Depois volte tudo ao normal.

1. Mude a porta do endereço para 1, onde nada escuta, e execute os testes.
2. Remova a variável e execute os testes. No Bash, use `unset STOCKHOUSE_DATABASE_URL`. No PowerShell, use `Remove-Item Env:STOCKHOUSE_DATABASE_URL`.

Qual das duas situações é mais fácil de entender pela mensagem, e por quê? Compare com a [resposta](../answers/README.pt-BR.md#preparar-o-ambiente).

## Resumo

Pacotes travados, um PostgreSQL rodando e um endereço são tudo de que o Stockhouse precisa. Os testes usam os três juntos, então comece por eles quando algo parecer errado.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: O projeto Stockhouse](../the-stockhouse-project/README.pt-BR.md) · [Próxima: Executar o primeiro marco](../running-the-first-milestone/README.pt-BR.md)
