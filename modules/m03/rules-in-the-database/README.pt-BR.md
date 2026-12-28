# Regras no banco

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escolher que regras o banco deve recusar mesmo quando o código as esquece

## Pré-requisitos

[Do domínio às tabelas](../from-domain-to-tables/README.pt-BR.md), com o PostgreSQL funcionando e `app/models.py` no lugar.

## Conceitos

O seu código vai conferir se uma retirada cabe no saldo. Mas os dados têm outras portas: um script que alguém executa uma vez, um segundo serviço, um defeito na sua próxima versão. Uma regra que existe só no código protege uma porta. Uma regra na tabela, chamada de restrição, protege todas.

| Restrição | O que ela recusa aqui |
|---|---|
| `NOT NULL` | Um produto sem nome |
| `UNIQUE` | Dois produtos com o mesmo `sku` |
| `FOREIGN KEY` | Um saldo em um depósito que não existe |
| `CHECK` | Um saldo abaixo de zero ou um motivo que ninguém conhece |

Essas regras olham para uma linha ou para uma chave. "O saldo é a soma do histórico" olha para muitas linhas de duas tabelas, e "só um gerente corrige" precisa saber quem está pedindo. Regras assim ficam no código, com testes.

O banco não substitui a verificação do código. Ele recusa tarde e com um texto técnico, enquanto o código consegue dizer quantas unidades restam. Uma restrição também tem um custo: mudar a regra depois é mudar uma tabela. Coloque ali só o que nunca pode ser falso.

## Exemplos

Traga a ferramenta pequena do marco, que executa SQL sem o `psql`:

```bash
cp -r ../backend-capstone-study-guide/stockhouse/0.2/tools tools
python tools/sql.py "CREATE SCHEMA lab"
```

Um esquema é um espaço separado para tabelas dentro do mesmo banco. O `lab` é seu para quebrar. Abra um segundo terminal na mesma pasta, com o ambiente ativo e o endereço definido, e acrescente o esquema ao endereço, uma vez só. No Bash:

```bash
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dlab"
```

No PowerShell:

```powershell
$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dlab"
```

Este guia chama esse terminal de terminal do lab. Nele, crie as tabelas a partir dos modelos e tente quebrá-las:

```bash
python -c "from app.database import build_engine; from app.models import Base; from app.settings import load_settings; Base.metadata.create_all(build_engine(load_settings().database_url))"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('lamp e27', 'LED lamp E27'); INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, -5)"
```

O PostgreSQL aceita tudo, até menos cinco lâmpadas. Agora acrescente as regras a `app/models.py`. Importe `CheckConstraint` e `MetaData` de `sqlalchemy` e mude estas partes:

```python
class Base(DeclarativeBase):
    # Every constraint gets a name that a later migration and an error message can use.
    metadata = MetaData(naming_convention={
        "pk": "%(table_name)s_pk",
        "uq": "%(table_name)s_%(column_0_name)s_unique",
        "fk": "%(table_name)s_%(column_0_name)s_fk",
        "ck": "%(table_name)s_%(constraint_name)s",
    })

# In Product, below __tablename__:
    __table_args__ = (CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="sku_format"),)

# In Balance:
    __table_args__ = (CheckConstraint("quantity >= 0", name="never_negative"),)

# In Movement:
    __table_args__ = (
        CheckConstraint("change <> 0", name="change_something"),
        CheckConstraint("reason IN ('purchase', 'sale', 'correction')", name="known_reason"),
    )
```

No terminal do lab, recomece o esquema, repita o comando longo `python -c` acima e insira dados corretos, seguidos de dados errados:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
# repeat the python -c command here
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27'); INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, -5)"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again')"
python tools/sql.py "INSERT INTO products (sku) VALUES ('CABLE-10')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 99, 5)"
```

## Resultados esperados

As duas linhas corretas entram, e cada linha errada é recusada pela própria regra. Executado no Linux com PostgreSQL 17 em Docker:

```text
error: new row for relation "balances" violates check constraint "balances_never_negative"
DETAIL:  Failing row contains (1, 1, -5).
error: duplicate key value violates unique constraint "products_sku_unique"
DETAIL:  Key (sku)=(LAMP-E27) already exists.
error: null value in column "name" of relation "products" violates not-null constraint
DETAIL:  Failing row contains (4, CABLE-10, null).
error: insert or update on table "balances" violates foreign key constraint "balances_warehouse_id_fk"
DETAIL:  Key (warehouse_id)=(99) is not present in table "warehouses".
```

O nome da restrição é a parte útil. Um programa reconhece `products_sku_unique`, e uma migração consegue removê-la. O número 4 da terceira mensagem pode ser outro para você: uma linha recusada também gasta um `id`, então buracos na numeração são normais.

## Erros comuns

"relation does not exist": você está no terminal sem o `lab` ou pulou o comando `python -c`. Acrescentar uma regra aos modelos e esperar que a tabela mude: `create_all` cria só o que falta e nunca muda uma tabela que existe. Ler o texto do erro no código: ele muda com o idioma do servidor, e o nome não.

## Segurança

`DROP SCHEMA lab CASCADE` apaga o esquema `lab` com tudo o que está nele, e nada fora dele. Leia o nome antes de apertar Enter. A linha `DETAIL` mostra dados da linha, então esse texto de erro nunca pode chegar a um cliente da API.

## Atividade guiada

1. No terminal do lab, preveja quais destes quatro o banco recusa e por qual restrição. Depois execute.

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 0, 'correction')"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 5, 'gift')"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('CABLE-10', '')"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -5, 'purchase')"
```

2. Para cada um que foi aceito, decida: criar uma restrição, deixar para o código ou perguntar à Marina?
3. Onde fica cada regra, no banco ou no código? "Uma retirada leva no máximo o que está disponível", "uma transferência muda os dois lados ou nenhum", "o código de um depósito nunca se repete".

Compare com a [resposta](../answers/README.pt-BR.md#regras-no-banco) e deixe o esquema `lab` como está para a próxima aula.

## Resumo

Coloque na tabela as regras que nunca podem ser falsas e que uma linha ou uma chave consegue responder. Dê um nome a cada uma. O resto é do código.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Do domínio às tabelas](../from-domain-to-tables/README.pt-BR.md) · [Próxima: Saldo e histórico](../balance-and-history/README.pt-BR.md)
