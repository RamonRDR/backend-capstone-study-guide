# Dados iniciais

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Carregar dados fictícios que podem ser carregados de novo sem duplicar

## Pré-requisitos

[A primeira migração](../first-migration/README.pt-BR.md), com o primeiro terminal na migração 0001.

## Conceitos

Não dá para mostrar tabelas vazias à Marina, e ninguém consegue conferir uma consulta com elas. Você precisa de dados iniciais: poucos, inventados e com números que dá para somar à mão. Três históricos bastam, se incluírem uma venda, uma correção, um saldo que chegou a zero e um produto que nunca entrou.

O carregamento vai ser executado mais de uma vez: em outra máquina, depois de uma dúvida, por engano. A segunda execução não pode acrescentar nada. Para produtos e depósitos é fácil, porque o `sku` e o `code` são únicos: `ON CONFLICT DO NOTHING` pula uma linha que já existe.

Uma movimentação não tem uma chave assim. Duas vendas iguais são duas vendas reais, então o banco não reconhece uma repetida. Outra coisa precisa decidir, e aqui é a linha do saldo: a chave dela é o par, então ela só pode ser inserida uma vez. Se a inserção do saldo funcionou, o histórico é novo, e as movimentações entram. Se o saldo já estava lá, o histórico também estava, e o carregamento pula.

Isso funciona porque o saldo e as movimentações entram em uma transação só. O custo é que o carregamento nunca atualiza nada: um nome novo no arquivo não chega a um produto que já está no banco.

## Exemplos

Copie `app/seed.py` do marco. Os dicionários do começo são só dados. Leia a função `seed`, cuja segunda metade é esta:

```python
    for (sku, code), history in HISTORY.items():
        place = {"product_id": products[sku], "warehouse_id": warehouses[code]}
        balance = insert(Balance).values(**place, quantity=sum(change for change, _, _ in history))
        # The row of the balance decides: when it already exists, its history does too.
        if session.scalar(balance.on_conflict_do_nothing().returning(Balance.product_id)) is None:
            continue
        for change, reason, moment in history:
            session.add(Movement(**place, change=change, reason=reason, created_at=datetime.fromisoformat(moment)))
            added += 1
        session.flush()
    return added
```

`RETURNING` responde com a linha que foi inserida. Quando nada foi inserido, não há resposta, e `session.scalar` devolve `None`. O saldo é a soma do próprio histórico, então os dois não podem começar em discordância.

Copie também os testes. O novo `conftest.py` cria um esquema chamado `stockhouse_tests`, aplica nele as migrações e o apaga no final, então os testes nunca tocam nos seus dados:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/app/seed.py app/seed.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/conftest.py tests/conftest.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_database.py tests/test_database.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_service.py tests/test_service.py
python -m app.seed
python -m app.seed
python tools/sql.py "SELECT * FROM balances ORDER BY product_id, warehouse_id"
python tools/sql.py queries/disagreements.sql
python -m pytest -q
```

## Resultados esperados

Executado no Linux com PostgreSQL 17 em Docker. O tempo dos testes muda a cada execução:

```text
7 movements added.
0 movements added.
product_id  warehouse_id  quantity
1           1             25
1           2             0
2           1             65
(3 rows)
product_id  warehouse_id  balance  history
(0 rows)
..........................                                               [100%]
26 passed in 1.70s
```

Confira um à mão: as lâmpadas no Norte são 40, menos 12, menos 3, o que dá 25. O novo `tests/test_database.py` também tenta quebrar cada regra das tabelas e espera o nome da restrição. Isso cobre o que `alembic check` não vê.

## Erros comuns

Perguntar primeiro "existe alguma movimentação?" e depois carregar: duas execuções ao mesmo tempo leem "não". Apagar tudo no começo do carregamento, para sempre funcionar: uma execução no banco errado apaga trabalho real. Dados aleatórios: ninguém sabe a resposta certa de uma consulta. Colocar os dados iniciais em uma migração: eles chegariam também ao banco real.

## Segurança

Nunca copie uma planilha real "só para os testes". Os nomes e preços passam a viver no repositório para sempre. Aqui tudo é inventado, inclusive as datas.

## Atividade guiada

Use o terminal do lab, com o esquema em `upgrade head`. Se não tiver certeza do estado dele, apague e crie de novo como na aula anterior. Escreva cada previsão antes.

1. Execute `python -m app.seed`. Depois venda 5 lâmpadas do Norte e mude um nome, com os comandos abaixo. O que um segundo `python -m app.seed` vai mudar?

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT product_id, warehouse_id, -5, 'sale' FROM balances WHERE quantity = 25; UPDATE balances SET quantity = 20 WHERE quantity = 25"
python tools/sql.py "UPDATE products SET name = 'Lamp' WHERE sku = 'LAMP-E27'"
```

2. Agora troque o `continue` de `seed` por `pass` e execute mais uma vez. Quantas linhas `disagreements.sql` vai devolver? O histórico tem três lugares, então olhe com atenção o que está faltando.
3. Execute os testes com o defeito. Qual deles o encontra? Ponha o `continue` de volta.

Compare com a [resposta](../answers/README.pt-BR.md#dados-iniciais).

## Resumo

Dados iniciais são poucos, inventados e conferidos à mão. Eles carregam de novo sem duplicar porque uma chave decide e, onde as linhas não têm chave, o saldo decide por elas.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: A primeira migração](../first-migration/README.pt-BR.md) · [Próxima: Consultas para perguntas reais](../queries-for-real-questions/README.pt-BR.md)
