# Simulado de entrevista Senior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificuldade:** avançada · 60 minutos

Use um relógio e responda em voz alta. Não abra as respostas antes do fim. Dê um ponto para cada linha da rubrica que você cobriu.

## Contexto

A empresa constrói pequenos serviços para clientes que não têm equipe técnica. Você lideraria o backend de dois deles, com uma pessoa Junior e uma Mid-level. Quem entrevista se importa com a sua ordem: o que você olha primeiro, o que deixa de fora e como explica a alguém que não programa. Diga suas suposições em voz alta.

## Etapa 1: Desenhe um pequeno serviço a partir de um pedido

**18 minutos**

"A Clave Norte é uma escola de música fictícia. Quem dirige escreve: 'Temos oito salas e trinta professores. Eles reservam salas em um calendário compartilhado, e duas vezes neste mês dois professores chegaram à mesma sala no mesmo horário. Às vezes alguém não vem e a sala fica vazia. Queremos algo simples, e talvez os alunos pudessem ver um dia.' Me leve dessa mensagem até um desenho que uma equipe possa começar. Pergunte o que precisar, e eu respondo."

## Etapa 2: Uma entrega que deu errado depois de uma migração

**15 minutos**

"A versão 1.1 traz uma nova regra: um pedido só pode ter uma reserva aberta. A migração rodou primeiro e funcionou, e depois as cópias do serviço foram trocadas uma por vez. Às 10:05, com uma cópia da 1.1 e duas da 1.0 em uso, as pessoas que vendem começam a reclamar. `GET /ready` responde `ready` em todas. Você tem a migração e uma falha de uma cópia da 1.0. Uma pessoa conta: 'o cliente quer lâmpadas e cabos, e só as lâmpadas entram.' O que aconteceu, o que você faz nos próximos dez minutos, e o que faz amanhã? Na versão 1.1, o `INSERT` cita esse índice no `ON CONFLICT`."

```text
# migrations/versions/0005_one_reservation_for_each_order.py
op.create_index("reservations_one_open_by_order", "reservations", ["reference"],
                unique=True, postgresql_where=sa.text("state = 'open'"))

# the log of a copy of 1.0
{"level": "error", "event": "defect", "error": "IntegrityError", "where": "routes.py:114 > stock.py:100 > stock.py:22 > stock.py:94"}
{"level": "error", "event": "request", "method": "POST", "route": "/reservations", "status": 500, "ms": 16, "user": 2}
```

## Etapa 3: A lista lenta

**9 minutos**

"Um cliente diz que a lista de produtos leva quatro segundos aos sábados. Nos outros dias é rápida. Uma pessoa da equipe propõe um cache, e outra propõe um servidor maior. Você tem uma tarde. O que você faz?"

## Etapa 4: Uma mudança grande e uma data próxima

**8 minutos**

"A pessoa Junior da sua equipe abre uma mudança com 1.400 linhas, na quarta-feira. Ela precisa ser entregue na sexta. Em dez minutos você encontra duas coisas: a regra principal não tem teste de duas requisições juntas, e metade das linhas renomeia arquivos. A pessoa se esforçou muito e está nervosa. O que você faz e diz?"

## Etapa 5: Abrir o serviço para fora

**10 minutos**

"Marina liga: 'A partir de segunda, a equipe de vendas vai usar o Stockhouse em casa, nos próprios celulares.' Hoje é quinta, e o serviço responde só dentro da loja, por HTTP. O que precisa ser verdade antes de segunda, o que pode esperar, e o que você diz a ela se nem tudo couber?"

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Respostas](../../../interviews/mocks/senior/answers/README.pt-BR.md)
