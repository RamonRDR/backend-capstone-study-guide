# Pedidos simultâneos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Reproduzir uma venda além do estoque e impedi-la com um bloqueio dentro da transação

## Pré-requisitos

[Reservas](../reservations/README.pt-BR.md), com as suas mudanças desfeitas e todos os testes passando.

## Conceitos

No M01, um [experimento errado de propósito](../../../practice/m01/risks-and-unknowns/oversell.py) vendeu 20 unidades quando havia 5. O seu serviço tem o mesmo intervalo: `read_balance` lê, a regra decide, e só então o saldo é gravado. Entre a leitura e a gravação, outra requisição pode ler o mesmo número. A transação não fecha esse intervalo. Ela faz as gravações de uma requisição andarem juntas e não impede que duas requisições leiam o mesmo saldo.

`SELECT ... FOR UPDATE` fecha. Ele lê a linha e a bloqueia até a transação terminar. Quem pede a mesma linha com `FOR UPDATE` espera e então recebe o número que o primeiro deixou. Leituras simples não esperam.

As outras opções tinham o próprio preço:

- Um só `UPDATE` com a condição dentro é curto, mas a condição também teria de somar as reservas, e a regra sairia do Python para o SQL.
- O nível `SERIALIZABLE` deixa o PostgreSQL achar o conflito e recusar um lado, mas aí toda operação precisa de código para tentar de novo.

O custo do bloqueio é a espera. Vendas do mesmo produto no mesmo depósito formam uma fila, então nada demorado pode acontecer enquanto a linha está bloqueada.

## Exemplos

Acrescente o teste do Q1 ao fim de `tests/test_stock.py` e execute algumas vezes:

```python
def together(count, work):
    with ThreadPoolExecutor(count) as pool:
        return list(pool.map(work, range(count)))


def test_twenty_sellers_and_five_units(shop):
    sell(shop, 20)
    codes = together(20, lambda _: sell(shop, 1).status_code)
    assert (codes.count(201), codes.count(409)) == (5, 15)
    assert units(shop)[0] == (0, 0)
```

```bash
python -m pytest -q tests/test_stock.py -k twenty
```

O número muda com a sorte de cada execução. Para ver o defeito sempre, aumente o intervalo. Troque a última linha de `read_balance` por estas, só por enquanto:

```python
    found = session.scalars(select(Balance.quantity).filter_by(**here)).one()
    __import__("time").sleep(0.1)  # temporary: everyone reads before anyone writes
    return found
```

Execute o teste de novo. Depois mantenha a pausa e acrescente o bloqueio, `.with_for_update()`, logo antes de `.one()`. Execute mais uma vez. No fim, tire a pausa e dê à função um nome que diga à próxima pessoa o que ela faz. Quem a chama, `change_balance` e `reserve`, também precisa do nome novo:

```python
def locked_balance(session: Session, product: int, warehouse: int) -> int:
    """Read the balance and keep its row until the end of the transaction. Whoever comes later waits."""
    here = {"product_id": product, "warehouse_id": warehouse}
    session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
    return session.scalars(select(Balance.quantity).filter_by(**here).with_for_update()).one()
```

## Resultados esperados

Medido aqui, no Linux com PostgreSQL 17 em Docker:

| Versão | Vendas aceitas, com 5 unidades | Tempo do teste |
|---|---|---:|
| Sem bloqueio, 8 execuções | De 15 a 20 | 0,6 s |
| Sem bloqueio, com a pausa, 4 execuções | 20 todas as vezes | 0,7 s |
| Com bloqueio e com a pausa, 3 execuções | 5 todas as vezes | 2,5 s |
| Com bloqueio, sem a pausa, 3 execuções | 5 todas as vezes | 0,6 s |

A terceira linha mostra a fila: com uma pausa de 0,1 s dentro do bloqueio, vinte vendedores precisam de dois segundos. Sem o bloqueio, a fixture também reclamou em cada execução, com linhas como `(1, 1, 3, -15)`: o saldo diz 3, e o histórico diz -15. Nenhum `CHECK` ajudou, porque cada vendedor gravou um número que não era negativo.

## Erros comuns

Um bloqueio em Python, como `threading.Lock`: uma segunda cópia do serviço não o vê. Ler primeiro e bloquear depois: o número velho já está na sua mão, então leia com o bloqueio. Esquecê-lo em uma operação: o bloqueio protege só de quem também pede por ele, e por isso `reserve` usa a mesma função.

## Segurança

Tire a pausa antes do commit: `git diff` não pode mostrar nenhum `sleep`. Uma pausa com uma linha bloqueada faz esperar todos os vendedores daquele produto. Pelo mesmo motivo, nunca espere por uma pessoa ou por outro serviço dentro de uma transação.

## Atividade guiada

1. O M01 prometeu um experimento consertado: [oversell_fixed.py](../../../practice/m04/simultaneous-requests/oversell_fixed.py). Esta é toda a diferença no vendedor:

```diff
-    seen = connection.execute("SELECT quantity FROM oversell_experiment").fetchone()[0]
-    time.sleep(pause)  # the seller talks to the customer
-    if seen < 1:
-        return False
-    connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
-    return True
+    with connection.transaction():
+        seen = connection.execute("SELECT quantity FROM oversell_experiment FOR UPDATE").fetchone()[0]
+        time.sleep(pause)  # the seller talks to the customer
+        if seen < 1:
+            return False
+        connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
+        return True
```

Preveja as cinco linhas dele, sem opções e com `--sellers 5`. Depois preveja o que acontece se o `FOR UPDATE` ficar e a linha `with connection.transaction():` sair. Essas conexões usam autocommit.

```bash
python ../backend-capstone-study-guide/practice/m04/simultaneous-requests/oversell_fixed.py
python ../backend-capstone-study-guide/practice/m04/simultaneous-requests/oversell_fixed.py --sellers 5
```

2. Uma transferência bloqueia duas linhas. Acrescente este teste e execute com `-k opposite`. Explique as respostas 503 e a lentidão e conserte `transfer` com uma palavra:

```python
def test_opposite_transfers_do_not_block_each_other(shop):
    assert move(shop, 12).status_code == 201
    codes = together(20, lambda number: move(shop, 1, *(("NORTH", "SOUTH") if number % 2 else ("SOUTH", "NORTH"))).status_code)
    assert codes == [201] * 20 and units(shop) == [(13, 13), (12, 12)]
```

3. Escreva `docs/decisions/0004-lock-the-balance-before-reading-it.md` com as opções, o preço e o que faria você olhar de novo. Acrescente à lista.

Compare com a [resposta](../answers/README.pt-BR.md#pedidos-simultâneos). Para saber mais sobre bloqueios, veja [bloqueios e concorrência](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m07/locking-concurrency/README.pt-BR.md).

## Resumo

Bloqueie a linha, leia, decida e grave, tudo em uma transação curta. Quem muda o que está disponível pede o mesmo bloqueio, e dois bloqueios são sempre pegos na mesma ordem.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Reservas](../reservations/README.pt-BR.md) · [Próxima: Repetição segura](../safe-retries/README.pt-BR.md)
