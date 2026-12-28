# Transações e concorrência

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

O que mantém o estoque certo quando várias requisições chegam juntas.

## session.begin()

Abre uma transação: tudo o que está dentro acontece, ou nada acontece. Uma exceção desfaz tudo.

**Sintaxe**

```python
with Session(engine) as session, session.begin():
    ...
```

**Exemplo**

```python
# app/database.py gives this block a name, and app/stock.py uses it
with transaction(engine) as session:
    return once(session, key, request, work)
```

**Cuidado:** Dois blocos são duas transações. Se cada lado de uma transferência tiver a sua, uma recusa pode deixar as unidades fora dos dois depósitos.

**Aprenda:** [Transferências e transações](../../modules/m04/transfers-and-transactions/README.pt-BR.md) · [Documentação](https://docs.sqlalchemy.org/en/21/orm/session_basics.html#framing-out-a-begin-commit-rollback-block)

## Lost update

Dá nome ao defeito de ler, decidir no código e depois gravar sem bloqueio. Duas requisições decidem com o mesmo número antigo.

**Sintaxe**

```text
A reads 5        B reads 5
A writes 4       B writes 4
Two units left the shelf, and the balance lost only one
```

**Exemplo**

```text
python ../backend-capstone-study-guide/practice/m01/risks-and-unknowns/oversell.py
(20 sellers and 5 units, shortened)
sales accepted:        20
sold without stock:    15
```

**Cuidado:** `CHECK (quantity >= 0)` não impede isso, porque cada valor gravado é válido. Bloqueie a linha antes de ler.

**Aprenda:** [Riscos e incertezas](../../modules/m01/risks-and-unknowns/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/transaction-iso.html#XACT-READ-COMMITTED)

## FOR UPDATE

Lê uma linha e a mantém bloqueada até o fim da transação. Quem chega depois espera e então vê o novo valor.

**Sintaxe**

```sql
SELECT column FROM table_name WHERE key = VALUE FOR UPDATE
```

**Exemplo**

```python
# app/stock.py, the last lines of locked_balance
session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
return session.scalars(select(Balance.quantity).filter_by(**here).with_for_update()).one()
```

**Cuidado:** Uma linha que não existe não pode ser bloqueada. Por isso a função primeiro cria um saldo 0.

**Aprenda:** [Pedidos simultâneos](../../modules/m04/simultaneous-requests/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-ROWS)

## ON CONFLICT DO NOTHING

Insere uma linha só se ela ainda não existe. O banco decide, mesmo quando duas requisições chegam juntas ou quando os dados iniciais são carregados duas vezes.

**Sintaxe**

```sql
INSERT INTO table_name (...) VALUES (...) ON CONFLICT (column) DO NOTHING RETURNING id
```

**Exemplo**

```python
# app/catalog.py
new = insert(Product).values(sku=sku, name=name).on_conflict_do_nothing(index_elements=["sku"])
if session.scalar(new.returning(Product.id)) is None:
    raise AlreadyExists(f"There is already a product {sku}.")
```

**Cuidado:** Quando nada foi inserido, `RETURNING` não devolve linha nenhuma, nem a antiga. O código precisa tratar esse caso.

**Aprenda:** [Dados iniciais](../../modules/m03/seed-data/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/sql-insert.html#SQL-ON-CONFLICT)

## Fixed lock order

Evita que duas requisições esperem uma pela outra: todas bloqueiam as linhas na mesma ordem.

**Sintaxe**

```python
for key in sorted(keys):
    lock(key)
```

**Exemplo**

```python
# app/stock.py: North and then South, whatever the direction of the transfer
balances = {code: change_balance(session, person, sku, code, changes[code], rules.TRANSFER)[1]
            for code in sorted(changes)}
```

**Cuidado:** A ordem da requisição, com a origem primeiro, não é uma ordem fixa. Duas transferências opostas bloqueariam em ordens opostas.

**Aprenda:** [Pedidos simultâneos](../../modules/m04/simultaneous-requests/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-DEADLOCKS)

## deadlock detected

O texto do erro quando duas transações esperam uma pela outra. O PostgreSQL cancela uma delas, e a outra continua.

**Sintaxe**

```text
A locks row 1        B locks row 2
A waits for row 2    B waits for row 1
```

**Exemplo**

```text
DeadlockDetected: deadlock detected
DETAIL:  Process 696 waits for ShareLock on transaction 2546; blocked by process 695.
Process 695 waits for ShareLock on transaction 2547; blocked by process 696.
```

**Cuidado:** No Stockhouse, a requisição cancelada receberia 503. Tentar de novo esconde a causa: corrija a ordem dos bloqueios.

**Aprenda:** [Testar pedidos simultâneos](../../modules/m06/testing-simultaneous-requests/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-DEADLOCKS)

## pg_advisory_xact_lock

Bloqueia um nome, e não uma linha. Duas cópias que iniciam as migrações juntas as executam uma depois da outra.

**Sintaxe**

```sql
SELECT pg_advisory_xact_lock(NUMBER)
```

**Exemplo**

```python
# migrations/env.py
context.execute("SELECT pg_advisory_xact_lock(hashtext('stockhouse ' || current_schema()))")
context.run_migrations()
```

**Cuidado:** Ele protege só quem pede o mesmo nome. SQL digitado à mão passa sem esperar.

**Aprenda:** [Quando migrar](../../modules/m07/when-to-migrate/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/functions-admin.html#FUNCTIONS-ADVISORY-LOCKS)

## pg_blocking_pids

Diz qual conexão outra está esperando. Use quando uma requisição parece parada ou em um teste.

**Sintaxe**

```sql
SELECT pg_blocking_pids(PID)
```

**Exemplo**

```text
SELECT pid, pg_blocking_pids(pid) AS waits_for FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0

pid  waits_for
87   [86]
(1 rows)
```

**Cuidado:** Nenhuma linha significa que ninguém espera agora. Um momento depois a resposta pode mudar, então pergunte de novo enquanto o problema durar.

**Aprenda:** [Testar pedidos simultâneos](../../modules/m06/testing-simultaneous-requests/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/functions-info.html#FUNCTIONS-INFO-SESSION)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Passos de migração](../migration-steps/README.pt-BR.md) · [Próxima: Verificações de acesso e segurança](../access-and-security-checks/README.pt-BR.md)
