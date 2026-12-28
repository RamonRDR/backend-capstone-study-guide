# Quiz Junior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escreva suas respostas antes de abrir a página de respostas. Compare de forma exata: uma letra, verdadeiro ou falso, ou o texto.

## Questão 1

Marina manda uma nova mensagem: "Na sexta o caminhão saiu sem a lista de caixas, então precisamos de uma impressora no Norte." Você separa a mensagem antes de planejar qualquer coisa. Qual frase é um fato?

- **A.** O depósito Norte precisa de uma impressora.
- **B.** O caminhão costuma sair sem a lista.
- **C.** O caminhão saiu sem a lista na sexta.
- **D.** O serviço deve imprimir uma lista para cada caminhão.

## Questão 2

Os dados de exemplo têm 3 produtos e 2 depósitos. A tabela `balances` tem três linhas: 25 lâmpadas no Norte, 0 lâmpadas no Sul e 65 cabos no Norte. Que número aparece na coluna `stored`?

```sql
SELECT count(*) AS lines, count(b.quantity) AS stored
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id;
```

## Questão 3

Uma vez por mês, alguém conta as prateleiras de um depósito. Marina quer guardar cada contagem, com a data e a pessoa, e comparar todas depois. Qual operação registra uma nova contagem?

- **A.** `POST /counts`, que responde 201 com a nova contagem
- **B.** `PUT /warehouses/NORTH/count`, que responde 200 com a contagem
- **C.** `GET /counts/new`, que responde 200 com a nova contagem
- **D.** `POST /updateWarehouseCount`, que responde 200 com "ok"

## Questão 4

Estes dois comandos rodam no PostgreSQL. Verdadeiro ou falso: o segundo é recusado, porque `NULL` não é um número maior ou igual a zero.

```sql
CREATE TEMP TABLE shelf (units integer CHECK (units >= 0));
INSERT INTO shelf VALUES (NULL);
```

- Verdadeiro
- Falso

## Questão 5

Para ganhar tempo, um colega lança `HTTPException(404)` do FastAPI dentro de uma função de `app/catalog.py`. As rotas respondem como antes. Amanhã, um comando do terminal vai chamar a mesma função. Qual é o problema?

- **A.** O comando não consegue importar o arquivo, porque o FastAPI só funciona dentro de um servidor.
- **B.** A transação não é desfeita, porque a exceção pertence a outra biblioteca.
- **C.** A resposta fica mais lenta, porque a exceção atravessa mais uma camada do serviço.
- **D.** O comando recebe uma resposta de HTTP, quando só precisa saber o que está faltando.

## Questão 6

A tabela `products` tem 3 linhas. Em `app/database.py`, `transaction` abre uma transação, confirma no fim e desfaz tudo quando uma exceção a atravessa. Quantas linhas a tabela tem depois deste código?

```python
for sku in ("PLUG-3", "FUSE-5"):
    try:
        with transaction(engine) as session:
            session.execute(insert(Product).values(sku=sku, name="New"))
            if sku == "FUSE-5":
                raise Refusal("Not this one.")
    except Refusal:
        pass
```

## Questão 7

Cada depósito tem seu horário de funcionamento, que pode mudar de um dia da semana para outro. Um depósito abre uma vez por dia. A tabela tem `warehouse_id`, `weekday`, `opens_at` e `closes_at`. Qual chave primária faz o banco recusar dois horários diferentes para o mesmo dia?

- **A.** Só `warehouse_id`
- **B.** O par `warehouse_id` e `weekday`
- **C.** Uma nova coluna `id`, criada pelo banco
- **D.** As três colunas `warehouse_id`, `weekday` e `opens_at`

## Questão 8

Muitos logins estão sendo recusados, e a equipe quer uma linha no log para cada um. Quais campos a linha pode ter sem o risco de guardar um segredo?

- **A.** A hora, a rota e o texto enviado em `username`
- **B.** A hora, a rota, o status e o número da requisição
- **C.** A hora, a rota e as 4 primeiras letras da senha
- **D.** A hora, a rota e o corpo inteiro, no nível `debug`

## Questão 9

Um caminhão leva de 1 a 40 caixas. Dois erros são fáceis de cometer no código: escrever `< 40` no lugar de `<= 40`, ou digitar 41 como limite. Qual par de quantidades em um teste percebe os dois erros?

- **A.** 1, aceito, e 100, recusado
- **B.** 39, aceito, e 40, aceito
- **C.** 41, recusado, e 42, recusado
- **D.** 40, aceito, e 41, recusado

## Questão 10

A pessoa que vende e tem o `id` 2 diz: "Tentei entregar uma reserva e a tela disse que o serviço falhou." Estas são as linhas do log, encurtadas. Que número de requisição leva à falha dessa pessoa?

```json
{"level": "info", "event": "request", "request": "c41a90be77d3520f", "route": "/reservations/{id}/deliver", "status": 409, "user": 2}
{"level": "error", "event": "defect", "request": "08d6f21b9ae4c375", "error": "KeyError"}
{"level": "error", "event": "request", "request": "08d6f21b9ae4c375", "route": "/reservations/{id}/deliver", "status": 500, "user": 3}
{"level": "error", "event": "defect", "request": "5e0b7c93d1f2486a", "error": "KeyError"}
{"level": "error", "event": "request", "request": "5e0b7c93d1f2486a", "route": "/reservations/{id}/deliver", "status": 500, "user": 2}
{"level": "info", "event": "request", "request": "b7f35c08e2196ad4", "route": "/movements", "status": 201, "user": 2}
```

## Questão 11

A imagem do Stockhouse inicia e responde. Alguém roda os testes dentro dela com `docker compose run --rm api python -m pytest` e lê `No module named pytest`. O que isso significa?

- **A.** A imagem está certa: ela tem só o que o serviço precisa para rodar.
- **B.** A imagem está velha: é preciso construir de novo com `--no-cache`.
- **C.** O usuário está errado: sem root, o Python não enxerga os pacotes.
- **D.** A lista está errada: falta `pytest` em `runtime.txt`.

## Questão 12

Marina quer ver o que está separado. Você escreve o requisito da próxima versão. Qual frase uma pessoa que não conhece você consegue conferir com sim ou não?

- **A.** "A lista de reservas abertas é simples e mostra o que importa para quem vende."
- **B.** "A lista de reservas abertas usa um índice, então abre o mais rápido possível."
- **C.** "Quem vende vê as reservas abertas de um produto, com a referência de cada uma."
- **D.** "Quem vende administra as reservas de um produto de forma completa e prática."

---

[Guia](../../docs/localized/README.pt-BR.md) · [Respostas](../../quizzes/junior/answers/README.pt-BR.md)
