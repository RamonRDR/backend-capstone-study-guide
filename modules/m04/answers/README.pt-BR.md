# M04: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## A primeira fatia completa

1. O teste do código repetido precisa só de mais um caso na lista. O outro é novo:

```python
def test_a_new_warehouse(shop):
    body = {"code": "EAST", "name": "East"}
    response = shop.post("/warehouses", json=body)
    assert (response.status_code, response.json()) == (201, body)


@pytest.mark.parametrize(("path", "body"), [
    ("/products", {"sku": "LAMP-E27", "name": "Again"}), ("/warehouses", {"code": "NORTH", "name": "Again"})])
```

Em `app/catalog.py`, importe também `Warehouse`:

```python
def add_warehouse(engine: Engine, code: str, name: str) -> dict:
    with transaction(engine) as session:
        new = insert(Warehouse).values(code=code, name=name).on_conflict_do_nothing(index_elements=["code"])
        if session.scalar(new.returning(Warehouse.id)) is None:
            raise AlreadyExists(f"There is already a warehouse {code}.")
    return {"code": code, "name": name}
```

E em `app/routes.py`:

```python
@router.post("/warehouses", status_code=201, response_model=schemas.Warehouse)
def add_warehouse(body: schemas.Warehouse, database: Database) -> dict:
    return catalog.add_warehouse(database, **body.model_dump())
```

```text
39 passed in 3.84s
```

As duas funções são quase iguais. Deixe assim. Uma função para as duas precisaria da tabela e da coluna como parâmetros e seria mais difícil de ler do que doze linhas repetidas.

2. Não. Todos os testes passam com a versão dessa pessoa, porque cada teste envia uma requisição por vez. Com uma pausa entre os dois passos e duas requisições iguais juntas, aqui uma recebeu 201 e a outra terminou em um `IntegrityError`, que um cliente vê como 500. As duas buscas não acharam nada, e a restrição parou o segundo `INSERT`. Os dados continuam certos, mas a resposta é uma quebra no lugar de um 409 útil. Com `ON CONFLICT`, as mesmas duas requisições receberam 201 e 409.

3. Por exemplo: "`POST /products` e `POST /warehouses`: 201, 409, 422, desde o 0.3. Entraram depois do primeiro plano, porque o R1 pedia e nenhuma história começava com um produto novo." Um bom registro tem o sucesso, as duas recusas e o motivo, para ninguém achar que o plano sempre teve as duas.

[Voltar para a aula](../first-complete-slice/README.pt-BR.md)

## Regras de negócio em um só lugar

1 e 2. As funções do marco:

```python
def check_transfer(origin: str, destination: str, quantity: int) -> None:
    check_units(quantity)
    if origin == destination:
        raise InvalidRequest("destination", "The destination must be another warehouse.")


def check_open(state: str) -> None:
    """A reservation leaves the state "open" once, and never comes back."""
    if state != OPEN:
        raise ReservationClosed(f"The reservation was already {state}.", state=state)
```

Um teste possível para a transferência. "Mover 26" precisa do saldo, e "um depósito que não existe" precisa da tabela, então os dois não estão aqui:

```python
@pytest.mark.parametrize(("destination", "quantity", "field"), [("NORTH", 10, "destination"), ("SOUTH", 0, "quantity")])
def test_a_transfer_that_never_makes_sense(destination, quantity, field):
    rules.check_transfer("NORTH", "SOUTH", 1)
    with pytest.raises(rules.InvalidRequest) as refusal:
        rules.check_transfer("NORTH", destination, quantity)
    assert refusal.value.extra["errors"][0]["field"] == field
```

A segunda linha dele envia uma transferência correta. Sem ela, uma função que recusa tudo poderia passar.

3. Com `>=`, falham os dois casos que tiram exatamente o que está disponível: 25 de 25, e 5 de 25 com 20 separadas. Com `available = balance`, só um caso falha: 10 de 25 com 20 separadas. A Marina veria o primeiro defeito como "não consigo vender a última lâmpada", e o segundo como um cliente cujas lâmpadas reservadas sumiram.

4. O tamanho é forma: `schemas.py`, e a coluna da tabela repete o limite. A reserva aberta é uma regra, que recebe o estado como valor. A existência de um depósito é uma busca: quem faz é `catalog.py`, que só pega emprestada a recusa `NotFound` de `rules.py`.

[Voltar para a aula](../business-rules-in-one-place/README.pt-BR.md)

## Registrar movimentações

1. Quatro dos seis exemplos têm teste:

| Exemplo | Teste |
|---|---|
| Retirar 10 | `test_a_sale_leaves_one_line_in_the_history` |
| Retirar 25 | `test_the_last_unit_can_be_sold` |
| Retirar 26 | `test_a_refused_sale_changes_nothing` |
| 10, com 20 separadas | Nenhum: ainda não dá para separar nada |
| 0 ou -5 | `test_a_quantity_that_makes_no_sense` |
| 20 vendedores e 5 lâmpadas | Nenhum: nada faz o segundo vendedor esperar |

A última linha é um defeito conhecido da versão de hoje. Anote: ele é o motivo da aula [Pedidos simultâneos](../simultaneous-requests/README.pt-BR.md).

2. As respostas são 201 com saldo 8, 201 com saldo 7, 422, 404 e 409 com 0 disponíveis. Os saldos:

```text
product_id  warehouse_id  quantity
1           1             15
1           2             0
2           1             65
3           2             7
(4 rows)
```

A última venda já tinha inserido um saldo 0 para o interruptor no Norte, dentro da transação dela. A recusa desfez isso também, então não há linha para ele.

3. O cliente recebe `500 Internal Server Error`. O Norte continua com 15 lâmpadas, `disagreements.sql` não devolve nenhuma linha, e o histórico não cresceu. A atualização do saldo aconteceu, e a transação a jogou fora. A resposta é texto simples, e não o formato do M02, porque ninguém planejou esse erro. O M05 acrescenta um tratamento para esses casos.

4. O serviço calcula o novo saldo e responde 0, que é o que o teste lê. A tabela ainda diz 25. A fixture acha a diferença entre a tabela e o histórico dela:

```text
ERROR tests/test_stock.py::test_the_last_unit_can_be_sold - assert [(1, 1, 25...
2 failed, 9 passed, 3 errors in 1.91s
```

Uma resposta certa sobre dados errados é um jeito comum de um defeito se esconder. Depois de uma mudança, olhe o estado, e não só a resposta.

[Voltar para a aula](../recording-movements/README.pt-BR.md)

## Transferências e transações

1. Os dois lados de uma transferência sempre somam zero, então a consulta soma o que deveria se anular:

```sql
-- Do the two sides of every transfer add up to zero? A correct database returns no line.
SELECT product_id, sum(change) AS missing
FROM movements
WHERE reason = 'transfer'
GROUP BY product_id
HAVING sum(change) <> 0;
```

```text
product_id  missing
1           -10
(1 rows)
```

Depois do conserto e de uma transferência para o Sul, ela devolve `(0 rows)`. A consulta tem um limite: uma metade que perde 10 e outra que ganha 10 se anulariam. É um bom alarme, e não uma prova. O que evita o problema é a transação.

2. Quem recusa é o schema, com 422 e a mensagem `Input should be 'purchase', 'sale' or 'correction'`. A tabela precisa aceitar `transfer`, porque o serviço grava esse valor. Só a borda da API sabe que ele veio de um cliente.

3. Por exemplo, no domínio: "motivo: `purchase`, `sale`, `correction` ou `transfer`. Um cliente nunca envia `transfer`". E a escolha pequena: "Uma transferência tem um motivo próprio. Outra opção: uma venda e uma compra. Motivo: o relatório do que foi vendido contaria caixas que nunca saíram da loja." O seu texto é bom se cita a opção, diz qual número ficaria errado e não deixa questão aberta para trás.

[Voltar para a aula](../transfers-and-transactions/README.pt-BR.md)

## Reservas

1. Só a primeira linha da tabela é aceita:

| Estado agora | Liberar | Entregar |
|---|---|---|
| `open` | 200, `released` | 200, `delivered` |
| `released` | 409, estado `released` | 409, estado `released` |
| `delivered` | 409, estado `delivered` | 409, estado `delivered` |

Por exemplo, liberar uma reserva que já foi entregue:

```text
409 {"type":"/problems/reservation-closed","title":"The reservation is closed","status":409,"detail":"The reservation was already delivered.","state":"delivered"}
```

2. Responde 409, unidades insuficientes. A reserva ainda está aberta quando a venda pergunta, então as 20 unidades dela estão separadas contra ela mesma, e só 5 estão disponíveis. Três testes falham:

```text
3 failed, 22 passed in 5.00s
```

Com uma reserva de 5, a ordem errada passaria. A ordem dentro de uma transação importa para as regras, mesmo que ninguém de fora veja o meio.

3. Responde 409, com 5 disponíveis. A escolha é de propósito. Se a correção passasse, 20 unidades estariam prometidas e 19 existiriam, e o serviço teria decidido em silêncio que algum cliente fica sem. Uma pessoa precisa decidir quem espera: liberar uma reserva, corrigir e separar de novo o que ainda cabe. O preço é que o sistema fica com um saldo errado até alguém fazer isso.

A escolha pequena: "Uma correção também respeita as unidades separadas. Outra opção: aceitar e deixar a quantidade disponível ficar abaixo de zero. Motivo: alguém precisa decidir qual cliente espera." A escolha contrária também é defensável, se o seu texto disser quem descobre, e como, que uma promessa não pode ser cumprida.

4. A recusa agora leva `state`, então muitas vezes o cliente não precisa de uma segunda requisição. E `GET /reservations/{id}` existe. O conselho antigo não tinha endereço, porque o plano do M02 não tinha uma operação que lê uma reserva. Uma boa correção acrescenta a operação com 200, 404 e 422 e muda o conselho para "olhe `state`: ela já foi liberada ou entregue".

[Voltar para a aula](../reservations/README.pt-BR.md)

## Pedidos simultâneos

1. As duas execuções vendem 5 unidades e deixam 0. Sem opções:

```text
units before:          5
sellers at once:       20
sales accepted:        5
sold without stock:    0
balance in the table:  0
```

A execução com 5 vendedores era a mais perigosa no M01, porque aceitava o número certo de vendas e deixava 4 na tabela. Agora deixa 0. O preço é tempo: 20 vendedores levaram 1,4 s aqui, contra 0,5 s da versão errada.

Sem a transação, 20 vendas são aceitas de novo. Com autocommit, cada comando é uma transação própria, então o bloqueio termina junto com o `SELECT`, antes de o vendedor decidir. Um bloqueio vale tanto quanto a transação que o segura.

2. Uma transferência bloqueia o Norte e quer o Sul, enquanto a outra bloqueia o Sul e quer o Norte. Cada uma espera pela outra para sempre: um deadlock. O PostgreSQL percebe depois de cerca de um segundo, que é o padrão dele, e interrompe uma das duas. O log do servidor diz `deadlock detected`, e `transaction` transforma o erro em 503, "nada mudou, tente mais tarde". As quatro execuções aqui levaram de 6 a 8 segundos.

O estoque continuou certo, mas requisições honestas foram recusadas. A palavra é `sorted`: agora toda transferência bloqueia as linhas na ordem dos códigos, então ninguém segura a segunda linha enquanto espera pela primeira:

```python
        # Always in the order of the codes: two transfers in opposite directions never wait for each other.
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in sorted(changes)}
```

```text
1 passed, 26 deselected in 0.69s
```

3. Um exemplo, encurtado: "O experimento da primeira semana vendeu 20 unidades quando havia 5. Podíamos confiar no `CHECK` da tabela, usar um só `UPDATE` com a condição dentro, usar `SERIALIZABLE` ou bloquear a linha antes de ler. Escolhemos o bloqueio: a regra fica no Python, onde é testada sozinha. Requisições para o mesmo produto no mesmo depósito esperam umas pelas outras, então a transação precisa ser curta. Se um produto ficar tão disputado que a fila incomode, olhar de novo o `UPDATE` único." A página completa está em `stockhouse/0.3/docs/decisions`.

Uma boa página também diz o que ninguém vai perceber: uma função nova que esquece o bloqueio. Só um teste com requisições simultâneas acha isso, e o M06 faz esse teste não depender da sorte.

[Voltar para a aula](../simultaneous-requests/README.pt-BR.md)

## Repetição segura

1. O cliente não sabe de nada, e a venda aconteceu: o Norte tem 60 cabos. A repetição não muda nada e traz a resposta perdida. O `id` pode ser outro para você:

```text
no answer: did it work or not?
200 {"sku":"CABLE-10","balances":[{"warehouse":"NORTH","quantity":60,"available":60},{"warehouse":"SOUTH","quantity":0,"available":0}]}
201 {"id":9,"sku":"CABLE-10","warehouse":"NORTH","change":-5,"reason":"sale","balance":60}
```

O `balance` guardado é o daquele momento. Se outras vendas vieram no meio, ele está velho, e ainda responde à pergunta "a minha venda funcionou?".

2. Outro cliente: uma chave nova, porque é outra venda. Depois de 503: a mesma chave, porque o cliente pode não saber o que aconteceu. Depois de 409: a mesma chave funciona, porque a recusa não a usou, e a requisição é decidida de novo com o estoque de agora. Depois de 422: o corpo mudou, então é outra requisição. A chave antiga não foi usada e funcionaria, mas a regra simples é uma chave para cada corpo.

3. A chave existe, a venda não, e não há resposta guardada. Toda repetição acha a chave e acredita que o trabalho foi feito, então a venda se perde e ninguém sabe. Na ordem contrária, a venda existe sem a chave, e a repetição vende duas vezes. Uma só transação é a única ordem sem um momento ruim.

4. Este é o fim de `transfer`, depois de `changes`. `reserve` muda do mesmo jeito, e as duas rotas recebem `key: Key = None`:

```python
    def work() -> dict:
        # Always in the order of the codes: two transfers in opposite directions never wait for each other.
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in sorted(changes)}
        return {"sku": sku, "quantity": quantity, "origin": origin, "destination": destination,
                "origin_balance": balances[origin], "destination_balance": balances[destination]}

    with transaction(engine) as session:
        return once(session, key, {"transfer": [sku, origin, destination, quantity]}, work)
```

Compare com o marco, ou copie os dois arquivos dele se você se perdeu. Só espaços e comentários devem ser diferentes:

```bash
git diff --no-index ../backend-capstone-study-guide/stockhouse/0.3/app/stock.py app/stock.py
git diff --no-index ../backend-capstone-study-guide/stockhouse/0.3/app/routes.py app/routes.py
```

Liberar e entregar são protegidos pelo estado: a segunda requisição não acha a reserva aberta e recebe 409 com o `state`. Assim o cliente sabe que já foi feito. A página da decisão é boa se diz por que o serviço não adivinha, por que o cabeçalho é opcional, por que a chave e a mudança ficam em uma transação e quem limpa a tabela. No marco, chaves antigas são apagadas à mão.

[Voltar para a aula](../safe-retries/README.pt-BR.md)

## Listas e relatórios

1. Três requisições com 2, que trazem 2, 2 e 1. Uma requisição com 5, e uma com 6. Com 5, a sexta linha não existe, então `next` é `null`, e o cliente para. Sem a linha extra, um serviço que vê uma página cheia só pode adivinhar: se responder "talvez haja mais", o cliente com 5 faz uma segunda requisição, vazia. Com 2 e com 6, a última página não está cheia, então nada muda.

2. A função `page` nunca vê uma linha extra, então `next` é sempre `null`. O cliente acredita que a primeira página é tudo e perde o resto sem nenhum erro:

```text
FAILED tests/test_catalog.py::test_pages_give_each_item_once[1] - AssertionEr...
FAILED tests/test_catalog.py::test_pages_give_each_item_once[2] - AssertionEr...
FAILED tests/test_catalog.py::test_pages_give_each_item_once[3] - assert [-20...
FAILED tests/test_catalog.py::test_a_sale_between_two_pages_repeats_nothing
4 failed, 14 passed in 3.23s
```

Com os limites 5 e 6 o teste passa, porque a lista inteira cabe em uma página. Um teste de páginas precisa de um limite menor do que a lista.

3. Um exemplo: "Os interruptores acabaram, e só 5 cabos estão livres, porque 60 estão prometidos para um pedido, então olhe primeiro esses dois. A lista não sabe a velocidade com que cada produto vende nem quantos você quer manter, então nos diga um mínimo se quiser um aviso." Uma boa mensagem usa `available`, e não só `quantity`, diz o que fazer e não promete o que o serviço não tem como saber.

4. O final de cada comando, executado no Linux com PostgreSQL 17 em Docker:

```text
111 passed in 14.22s
Milestone 0.3, database running: 0 problem(s).
```

O número de testes depende dos que você escreveu. O último comando cita só arquivos que você mudou de propósito, como `settings.py`, com os espaços em volta do endereço, do M00, e talvez pastas `__pycache__`. O verificador vendeu 10 unidades com 30 requisições simultâneas, então o Q1 agora também está provado por fora. Para remover os dados dele, use `start-again.sql` e o seed.

Os seus documentos são bons se cada exemplo da página de aceite tem um teste, se o contrato cita as treze operações e se a lista de questões abertas está vazia.

[Voltar para a aula](../lists-and-reports/README.pt-BR.md)
