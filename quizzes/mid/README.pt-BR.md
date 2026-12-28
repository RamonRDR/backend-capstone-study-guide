# Quiz Mid-level

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escreva suas respostas antes de abrir a página de respostas. Compare de forma exata: uma letra, verdadeiro ou falso, ou o texto.

## Questão 1

Os dados de exemplo têm 7 movimentações, todas registradas antes de o serviço saber quem as fez, então o `user_id` delas é `NULL`. A tabela `users` tem marina e ana. Alguém quer saber quantas movimentações não foram feitas por marina. Que número esta consulta mostra?

```sql
SELECT count(*)
FROM movements AS m
LEFT JOIN users AS u ON u.id = m.user_id
WHERE u.username <> 'marina';
```

## Questão 2

Alguém reorganizou a função que vende unidades, e agora ela começa com estas linhas. A função `reserve` ainda trava o saldo antes de escrever uma reserva. Tudo roda em uma transação com o nível padrão do PostgreSQL. O que pode dar errado?

```python
reserved = reserved_units(session, product, warehouse)
balance = locked_balance(session, product, warehouse)
after = rules.balance_after(balance, reserved, change, sku, code)
```

- **A.** Nada: as duas leituras estão na mesma transação, então veem o mesmo momento dos dados.
- **B.** Duas vendas de um produto se bloqueiam para sempre, porque a trava agora vem em segundo lugar.
- **C.** Duas vendas simultâneas leem o mesmo saldo, porque a primeira linha roda sem trava.
- **D.** Uma venda leva unidades que alguém separou enquanto ela esperava pela trava do saldo.

## Questão 3

Este é o `upgrade` de uma nova migração do Stockhouse, que roda com o `migrations/env.py` dele. A última linha falha, porque a coluna não existe. Verdadeiro ou falso: depois da falha, o PostgreSQL não tem nem a tabela `shelves` nem o número desta migração.

```python
def upgrade() -> None:
    op.execute("CREATE TABLE shelves (code text PRIMARY KEY)")
    op.execute("INSERT INTO shelves SELECT code FROM warehouses")
    op.execute("UPDATE shelves SET code = no_such_column")
```

- Verdadeiro
- Falso

## Questão 4

Ana vende 5 cabos com a chave `till-2-0107`, e dá certo. Mais tarde, marina entra no mesmo caixa, que por engano envia o mesmo corpo com a mesma chave. No Stockhouse, a requisição guardada inclui o `id` da pessoa. O que marina recebe?

- **A.** 201 com a resposta guardada de ana, porque a chave e o corpo são iguais.
- **B.** 422, porque a chave pertence a uma requisição que outra pessoa fez.
- **C.** 201 com uma nova venda, porque cada pessoa tem um conjunto próprio de chaves.
- **D.** 409, porque o estoque já mudou depois da primeira venda.

## Questão 5

Marina muda uma regra: quem vende só pode liberar as reservas que fez, e quem gerencia pode liberar qualquer uma. Toda rota privada já sabe quem está chamando. Onde entra a nova conferência?

- **A.** Na declaração da rota, com uma dependência que olha para o papel.
- **B.** No corpo da requisição, que agora também envia o nome de quem reservou.
- **C.** Em uma regra que recebe a pessoa e o autor lido junto com a reserva.
- **D.** No aplicativo de quem vende, que esconde o botão nas outras reservas.

## Questão 6

Um programa da loja foi escrito no mês passado conforme o contrato da 1.0, e ninguém vai mudá-lo. Ele ignora campos e cabeçalhos que não conhece. Qual mudança pode quebrá-lo?

- **A.** Na resposta de uma venda, `balance` pode ser `null` durante uma contagem.
- **B.** Em uma nova reserva, `reference` aceita 60 caracteres e não 40.
- **C.** Na lista de produtos, `limit` aceita valores até 200 e não 100.
- **D.** Em toda resposta, um novo cabeçalho diz quanto tempo o serviço levou.

## Questão 7

Dois branches passaram no pipeline, cada um com uma nova migração: uma é `0005`, a outra é `0006`, e as duas têm `down_revision = "0004"`. As duas entraram em `main`, e agora `alembic upgrade head` diz que há várias pontas (heads). Nenhum banco rodou nenhuma delas. Qual é o melhor reparo?

- **A.** Rodar `alembic downgrade 0004` e entregar só uma delas nesta versão.
- **B.** Rodar o pipeline de novo, porque a ordem dos dois merges decidiu o resultado.
- **C.** Escrever `alembic upgrade 0006` na entrega, porque é o maior número.
- **D.** Fazer `0006` vir depois de `0005`, e testar as duas juntas com dados antigos.

## Questão 8

A tabela `movements` tem 200.000 linhas de 1.000 produtos, e o índice `movements_by_product` em `product_id` e `id`, nessa ordem. Para qual condição esse índice evita ler a maior parte da tabela?

- **A.** `WHERE created_at >= '2026-05-01T00:00:00Z'`
- **B.** `WHERE product_id = 7 AND id < 90000 ORDER BY id DESC LIMIT 51`
- **C.** `WHERE product_id + 0 = 7 ORDER BY created_at`
- **D.** `WHERE warehouse_id = 2 ORDER BY created_at DESC LIMIT 51`

## Questão 9

O Sul tem um saldo de 25 interruptores, já sem os que foram entregues. As reservas desse produto lá estão abaixo. Uma pessoa que gerencia envia uma correção de -12, e o serviço recusa. Que número está no campo `available` da recusa?

```text
reference  quantity  state
ORDER-21         10  open
ORDER-22          4  released
ORDER-23          5  delivered
ORDER-24          6  open
```

## Questão 10

Um token para de funcionar uma hora depois do login. O PostgreSQL compara `expires_at` com o próprio relógio. Qual teste prova essa regra com rapidez e dá o mesmo resultado em toda execução?

- **A.** Mudar a vida de um token para 1 segundo, esperar 1 segundo e esperar 401.
- **B.** Fazer login e conferir se `expires_in` na resposta é exatamente 3600.
- **C.** Fazer login, mover o `expires_at` da linha para o passado e esperar 401.
- **D.** Trocar o relógio do Python por um falso, adiantado em uma hora.

## Questão 11

Desde que um novo relatório mensal começou a rodar, as vendas recebem 503 de vez em quando. `GET /health` responde 200, e o log tem esta linha. O que você faz primeiro?

```json
{"level": "warning", "event": "database unavailable", "reason": "connection failed: ... FATAL:  sorry, too many clients already"}
```

- **A.** Olhar em `pg_stat_activity` quem segura as conexões e desde quando.
- **B.** Reiniciar o PostgreSQL, porque isso fecha todas as conexões de uma vez.
- **C.** Aumentar `max_connections`, porque a mensagem diz que o limite está baixo.
- **D.** Conferir a senha e a porta no endereço, porque ninguém consegue conectar.

## Questão 12

No primeiro dia, três pessoas vão digitar a contagem de 4.000 produtos em um fim de semana. A equipe não tem certeza de que cabe. Qual experimento responde a esse risco com menos trabalho?

- **A.** Carregar 4.000 linhas inventadas com um script e medir quanto tempo leva.
- **B.** Construir a tela que importa um arquivo, e ver se a equipe gosta dela.
- **C.** Pedir a uma pessoa que conte e digite 50 produtos reais, com um relógio.
- **D.** Pedir uma estimativa às três pessoas, e somar metade por segurança.

---

[Guia](../../docs/localized/README.pt-BR.md) · [Respostas](../../quizzes/mid/answers/README.pt-BR.md)
