# Simulado de entrevista Mid-level

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificuldade:** intermediária · 45 minutos

Use um relógio e responda em voz alta. Não abra as respostas antes do fim. Dê um ponto para cada linha da rubrica que você cobriu.

## Contexto

A equipe de quatro pessoas mantém um serviço de estoque como o Stockhouse, em uso por várias lojas. Ela procura alguém que leve uma funcionalidade da conversa com o cliente até a entrega, com pouca ajuda. Você pode assumir que conhece o código do Stockhouse 1.0. Quem entrevista interrompe e pergunta "por quê?" com frequência.

## Etapa 1: Uma decisão e o seu preço

**6 minutos**

"Escolha uma decisão técnica do seu projeto de que alguém poderia discordar. Quais opções você tinha, por que escolheu essa, e o que faria você mudar?"

## Etapa 2: Uma funcionalidade no meio da entrega

**9 minutos**

"Faltam duas semanas para uma data prometida. Você está no meio das transferências entre lojas. O cliente liga: 'Também preciso ver quanto cada pessoa vendeu no mês. É pequeno, não é? Preciso no mesmo dia.' Faça essa conversa, e depois me diga o que você faz."

## Etapa 3: Revise uma mudança

**12 minutos**

"Marina disse: 'Ana digitou uma venda de 10 no lugar de 1, e tivemos que ligar para vocês. Deixem a pessoa desfazer.' Um colega envia esta rota para o Stockhouse 1.0, com um teste que vende 10 lâmpadas, desfaz a venda e encontra 25 de novo. Leia por três minutos. Depois me dê a sua revisão, com o ponto mais grave primeiro."

```diff
+@private.post("/movements/{id}/undo")
+def undo(number: Number, database: Database) -> dict:
+    with transaction(database) as session:
+        found = session.get(Movement, number)
+        session.execute(update(Balance)
+                        .filter_by(product_id=found.product_id, warehouse_id=found.warehouse_id)
+                        .values(quantity=Balance.quantity - found.change))
+        session.execute(delete(Movement).where(Movement.id == number))
+    return {"undone": number}
```

## Etapa 4: Prove com um teste

**8 minutos**

"O colega corrigiu tudo. Agora desfazer acrescenta uma movimentação oposta, com uma coluna única `undoes`. Como você prova que duas requisições para desfazer a mesma venda, chegando juntas, devolvem as unidades uma vez só? O teste precisa dar o mesmo resultado mil vezes."

## Etapa 5: Uma reclamação com um número

**10 minutos**

"Uma pessoa que vende manda uma foto da tela: 'O serviço falhou', requisição `116fbee15c12c906`. Estas são as linhas do log com esse número. A mesma pessoa reserva outros produtos sem problema. Como você vai daqui até o reparo? Me diga os passos em ordem, e o que você responde a ela hoje."

```json
{"level": "error", "event": "defect", "request": "116fbee15c12c906", "error": "IntegrityError", "where": "routes.py:114 > stock.py:100 > stock.py:22 > stock.py:94"}
{"level": "error", "event": "request", "request": "116fbee15c12c906", "method": "POST", "route": "/reservations", "status": 500, "ms": 16, "user": 2}
```

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Respostas](../../../interviews/mocks/mid/answers/README.pt-BR.md)
