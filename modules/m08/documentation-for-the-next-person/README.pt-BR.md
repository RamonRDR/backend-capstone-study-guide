# Documentação para a próxima pessoa

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escrever um README e uma página de operação que permitem a outra pessoa executar o serviço

## Pré-requisitos

[De uma issue à correção](../from-issue-to-fix/README.pt-BR.md), com tudo em commits e o README que você corrigiu no M07. Acrescente a linha `*.dump` ao `.gitignore`: ela deixa fora do Git as cópias do banco desta aula.

## Conceitos

No M07 o seu README passou em uma máquina limpa, com você na frente dela. A próxima pessoa tem menos do que isso: um problema, pouco tempo e ninguém para perguntar. Duas páginas servem a dois momentos:

| Página | Quem lê | Ordem |
|---|---|---|
| `README.md` | Alguém que chega e quer ver funcionando | O que é, iniciar, se não iniciar, mudar, onde procurar |
| `docs/operation.md` | Alguém que cuida dele, muitas vezes com uma falha na frente | Por sintoma, não por componente |

"Por sintoma" quer dizer que a pessoa procura o que está vendo, "503, database unavailable", porque ainda não sabe que o assunto se chama "configuração da conexão".

Uma página tem um custo: envelhece em silêncio. Então escreva só comandos que você executou e coloque um link para o resto, em vez de repetir.

## Exemplos

A seção que ninguém testa é a cópia dos dados. Construa essa seção fazendo. Com Docker, copie o banco e restaure em **outro**, chamado `rehearsal`:

```bash
docker compose exec database pg_dump --username stockhouse --format custom --file /tmp/stockhouse.dump stockhouse
docker compose cp database:/tmp/stockhouse.dump stockhouse.dump
docker compose cp stockhouse.dump database:/tmp/restore.dump
docker compose exec database createdb --username stockhouse rehearsal
docker compose exec database pg_restore --username stockhouse --dbname rehearsal --exit-on-error /tmp/restore.dump
```

Sem Docker, crie o outro banco como administrador, com `CREATE DATABASE rehearsal OWNER stockhouse;`. Depois use os programas que vieram com o seu PostgreSQL:

```bash
pg_dump --dbname postgresql://stockhouse:practice-only@127.0.0.1:5432/stockhouse --format custom --file stockhouse.dump
pg_restore --dbname postgresql://stockhouse:practice-only@127.0.0.1:5432/rehearsal --exit-on-error stockhouse.dump
```

Em um terceiro terminal, troque o final de `STOCKHOUSE_DATABASE_URL` de `/stockhouse` para `/rehearsal` e pergunte à cópia:

```bash
python tools/sql.py "SELECT count(*) FROM movements"
python tools/sql.py queries/disagreements.sql
python tools/sql.py queries/what-happened.sql
```

## Resultados esperados

No Linux com PostgreSQL 17 no Docker, só com os dados de exemplo no original. O seu tem mais linhas:

```text
count
7
(1 rows)
product_id  warehouse_id  balance  history
(0 rows)
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
(3 rows)
```

Compare a contagem com a mesma consulta no original. Agora você tem uma frase para a página que poucos serviços conseguem escrever: "esta cópia foi restaurada neste dia, com este número de movimentações". O `pg_dump` faz uma [cópia consistente](https://www.postgresql.org/docs/17/app-pgdump.html) com o serviço no ar, então ninguém precisa parar de vender.

## Erros comuns

"aborting because of server version mismatch": o seu `pg_dump` é mais antigo que o servidor. Use o do PostgreSQL 17. "database rehearsal already exists": o último ensaio não foi removido. Escrever "configure o banco corretamente": quem lê não sabe o que é "corretamente", então escreva o comando e o que deve aparecer. Contar a história do projeto antes do primeiro comando.

## Segurança

A cópia tem os nomes das pessoas e os hashes das senhas, então proteja-a como o banco e deixe-a fora do Git. Restaure só em um banco criado para isso, nunca por cima do que está em uso, e leia o nome duas vezes antes do `dropdb`. Com uma senha real, não a escreva no comando, porque o terminal guarda.

## Atividade guiada

1. Uma pessoa da equipe fez a cópia com uma opção a mais, `--schema-only`. O arquivo tem 15 KB, e o `pg_restore` termina sem erro. Preveja o que cada uma das três perguntas acima responde nessa cópia. Qual é perigosa? Confira em um banco chamado `rehearsal2` e remova os dois bancos no final, com `docker compose exec database dropdb --username stockhouse rehearsal2`, ou com `DROP DATABASE rehearsal2;` sem Docker.
2. Escreva `docs/operation.md` com estas partes: está funcionando, como ler o log, o que fazer por sintoma, copiar e restaurar, acrescentar uma pessoa, uma pessoa sai, voltar uma versão. Para os sintomas, use as suas notas de [Diagnosticar uma falha](../diagnosing-a-failure/README.pt-BR.md). Depois confira se o seu README responde às cinco perguntas dele e se cada link abre.
3. Teste as duas com alguém que não conhece o projeto. Dê três tarefas: iniciar o serviço e achar a quantidade de lâmpadas, com um relógio (Q3 permite 15 minutos); descobrir por que ele parou, depois que você o inicia com a porta 1 no endereço; fazer uma cópia e provar que ela pode ser restaurada. Não fale. Anote cada lugar em que a pessoa para e corrija a página, não a pessoa. Sem ninguém por perto, faça isso amanhã, em uma pasta nova e um terminal novo, copiando só o que as páginas dizem.

Compare com a [resposta](../answers/README.pt-BR.md#documentação-para-a-próxima-pessoa).

## Resumo

O README é para quem chega, e a página de operação é para quem tem um problema. Escreva só comandos que você executou, restaure uma cópia antes de confiar nela e deixe outra pessoa encontrar o que falta.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: De uma issue à correção](../from-issue-to-fix/README.pt-BR.md) · [Próxima: A demonstração](../the-demonstration/README.pt-BR.md)
