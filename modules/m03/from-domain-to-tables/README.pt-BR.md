# Do domínio às tabelas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Transformar produtos, depósitos e movimentações em tabelas com chaves claras

## Pré-requisitos

[Revisar o desenho](../../m02/reviewing-the-design/README.pt-BR.md), com os nomes do seu domínio escritos em `docs/domain.md`.

## Conceitos

Você já tem os nomes: produto, depósito, saldo e movimentação. Agora cada um vira uma tabela. A pergunta que decide quase todo o desenho não é "que colunas?", e sim "o que torna uma linha diferente de todas as outras?". A resposta é a chave.

| Tabela | Uma linha é | Chave |
|---|---|---|
| `products` | Um tipo de coisa que a Lumen vende | `id`, e `sku` também é único |
| `warehouses` | Um lugar com contagem própria | `id`, e `code` também é único |
| `balances` | Um produto em um depósito, agora | O par `product_id` e `warehouse_id` |
| `movements` | Uma mudança de um saldo | `id` |

Por que um produto precisa de `id` se o `sku` nunca se repete? São pessoas que escolhem o `sku`, e o que pessoas escolhem pode ser digitado errado. As outras tabelas guardam o `id`, que não significa nada e nunca precisa de correção. O custo é mais uma coluna e mais um join. A API vai mostrar só o `sku`.

A chave de `balances` é o par, porque o mesmo produto não pode ter dois saldos no mesmo lugar. Com as movimentações é o contrário: o mesmo produto pode ser vendido duas vezes no mesmo depósito, até no mesmo segundo. Nada na linha serve de chave, e por isso ela recebe um `id`.

## Exemplos

Crie `app/models.py` em `my-stockhouse`. Este arquivo descreve as tabelas para o código. Ele não cria as tabelas:

```python
"""The tables of Stockhouse. The migrations create them; this file only describes them to the code."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Identity, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    sku: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(200))


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(200))


class Balance(Base):
    """How many units of one product are in one warehouse now."""
    __tablename__ = "balances"

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), primary_key=True)
    quantity: Mapped[int]


class Movement(Base):
    """One change of a balance. A row is never edited or deleted: a mistake gets a correction."""
    __tablename__ = "movements"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"))
    change: Mapped[int]
    reason: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
```

O arquivo novo também é uma camada nova. Em `tests/test_layers.py`, acrescente a linha dele em `FORBIDDEN` e proíba `app.models` em `settings.py`, se ainda não fez isso:

```python
    "models.py": {"fastapi", "app.main", "app.database", "app.settings"},
```

Depois, pergunte ao SQLAlchemy que SQL a descrição representa. Ele só mostra o texto e não toca em nenhum banco:

```bash
python -c "from sqlalchemy.dialects import postgresql; from sqlalchemy.schema import CreateTable; from app.models import Base; [print(CreateTable(table).compile(dialect=postgresql.dialect())) for table in Base.metadata.sorted_tables]"
python -m pytest -q
```

## Resultados esperados

Quatro tabelas, em uma ordem em que cada uma vem depois das que ela precisa. Esta é a parte de `balances`, encurtada:

```text
CREATE TABLE balances (
	product_id INTEGER NOT NULL, 
	warehouse_id INTEGER NOT NULL, 
	quantity INTEGER NOT NULL, 
	PRIMARY KEY (product_id, warehouse_id), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(warehouse_id) REFERENCES warehouses (id)
)
```

Toda coluna tem `NOT NULL`, porque o tipo é `Mapped[int]` e não `Mapped[int | None]`. Os testes terminam com `14 passed`, um a mais que antes: a camada nova. O seu número pode ser outro se você escreveu mais testes. Isto foi executado no Linux com Python 3.13.

## Erros comuns

Uma coluna para cada depósito, como `north` e `south`: a Marina disse que pode abrir um terceiro, e aí mudam a tabela e todas as consultas. Uma coluna `warehouse` dentro de `products`: um produto está em dois lugares ao mesmo tempo. Uma data sem fuso horário: dois computadores podem ler dois momentos diferentes.

## Segurança

Guarde só o que responde a um requisito. Seria fácil acrescentar o nome do cliente à movimentação, mas ninguém pediu. Dado que você não guarda não vaza.

## Atividade guiada

Decida cada caso e escreva uma frase com o motivo:

1. Um terceiro depósito, o Leste, é aberto. O que muda nas tabelas?
2. Alguém digitou `LAMP-E72` no lugar de `LAMP-E27`, e o produto já tem 300 movimentações. Quantas linhas precisam de correção no seu desenho? E se `sku` fosse a chave guardada em `movements`?
3. Uma pessoa da equipe dá a `balances` um `id` próprio como chave primária e não muda mais nada. Que dado errado passa a ser possível?
4. Outra pessoa quer o par `product_id` e `created_at` como chave de `movements`. O que dá errado?

Compare com a [resposta](../answers/README.pt-BR.md#do-domínio-às-tabelas). Para praticar mais, veja [dos requisitos às entidades](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m08/requirements-to-entities/README.pt-BR.md).

## Resumo

Diga o que é uma linha, e a chave aparece. Dê um `id` ao que as pessoas nomeiam e mantenha o nome único. Use o par quando é o par que não pode se repetir.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Regras no banco](../rules-in-the-database/README.pt-BR.md)
