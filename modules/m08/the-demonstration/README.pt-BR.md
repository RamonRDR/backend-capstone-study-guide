# A demonstração

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mostrar o serviço em dez minutos, com uma falha planejada e a explicação dela

## Pré-requisitos

[Documentação para a próxima pessoa](../documentation-for-the-next-person/README.pt-BR.md), com o serviço no ar com o endereço certo. A demonstração usa o banco de prática e começa por esvaziá-lo.

## Conceitos

Marina não quer ver o seu código. Quer saber se as 12 lâmpadas podem acontecer de novo. Uma demonstração que visita todas as rotas responde a uma pergunta que ninguém fez. Então comece pelas frases dela e escolha as poucas ações que respondem a elas.

- **Dez minutos**, com uma ideia em cada um. O que não couber fica para as perguntas.
- **Uma falha planejada.** Marina pediu um sistema que "nunca falhe", e vocês combinaram outra coisa: ele para sem perder nada e volta. Mostrar isso é mais honesto do que prometer.
- **Um plano B** para a falha que você não planejou.

O custo é o ensaio. Sem ele, você descobre na frente de todos que um comando tinha um erro.

## Exemplos

Digitar sob pressão dá errado, então os comandos vão para um arquivo. Primeiro, deixe `send` repetir uma requisição com uma chave. Em `call.py`, acrescente o último argumento e as duas linhas abaixo da de `Authorization`:

```python
def send(method, path, body=None, token=None, key=None):

    # below the lines of the token
    if key:
        request.add_header("Idempotency-Key", key)
```

Depois crie `demonstrate.py`, ao lado dele:

```python
"""The demonstration of Stockhouse, one step for each Enter. Say the sentence before you press it."""
import uuid

from call import log_in, send

NORTH = {"sku": "LAMP-E27", "warehouse": "NORTH"}
SALE, CORRECTION = NORTH | {"reason": "sale"}, NORTH | {"reason": "correction", "quantity": -1}
HISTORY = "/products/LAMP-E27/movements?limit=3"
ana, marina, key = log_in("ana"), log_in("marina"), uuid.uuid4().hex
STEPS = [
    ("How many lamps are in each place?", ana, "/products/LAMP-E27/balances", None),
    ("Ana sells 10", ana, "/movements", SALE | {"quantity": 10}),
    ("Why is the number 15?", marina, HISTORY, None),
    ("Ana sets 10 aside", ana, "/reservations", NORTH | {"quantity": 10, "reference": "ORDER-7"}),
    ("Ana tries to sell 6", ana, "/movements", SALE | {"quantity": 6}),
    ("Ana tries to correct", ana, "/movements", CORRECTION),
    ("Marina corrects", marina, "/movements", CORRECTION),
    ("STOP THE DATABASE. Ana sells 1", ana, "/movements", SALE | {"quantity": 1}, key),
    ("START THE DATABASE. The same sale", ana, "/movements", SALE | {"quantity": 1}, key),
    ("And the same sale once more", ana, "/movements", SALE | {"quantity": 1}, key),
    ("Every number has an explanation", marina, HISTORY, None),
]
for sentence, token, path, body, *repeated in STEPS:
    input(f"\n{sentence} ")
    print(*send("POST" if body else "GET", path, body, token, *repeated))
```

Comece pelos números conhecidos e ensaie. O primeiro comando esvazia o banco de prática:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python demonstrate.py
```

No passo "STOP THE DATABASE", execute a primeira linha em outro terminal, e a segunda no passo seguinte:

```bash
docker compose stop database
docker compose up --detach --wait database
```

Sem Docker, pare o seu PostgreSQL só se nada mais o usa. Se algo usa, inicie uma segunda cópia do serviço com a porta 1 no endereço e `--port 8001`, mostre o `/ready` dela e diga em voz alta que a volta não foi mostrada.

## Resultados esperados

A parte da falha, no Linux com PostgreSQL 17 no Docker. Ninguém mexeu no serviço:

```text
STOP THE DATABASE. Ana sells 1
503 {"type":"/problems/unavailable","title":"The service cannot work now","status":503,"detail":"Nothing was changed. Try again later."} ca7cb5838cd37bea

START THE DATABASE. The same sale
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":13} e729c6e28bc13498

And the same sale once more
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":13} 5edee03fc9460a1f
```

O que você diz: "O serviço avisou Ana de que nada tinha mudado. Quando o banco voltou, ela apertou o botão de novo e a venda entrou. Apertou mais uma vez, por engano, e continua havendo só uma venda". As duas últimas respostas têm a mesma movimentação, 10, e números de requisição diferentes.

## Erros comuns

Usar os dados do último ensaio: Norte começa com 13 lâmpadas, e todas as frases ficam erradas. Uma chave fixa no arquivo: o segundo ensaio recebe a resposta guardada do primeiro. Perguntar "alguma dúvida?" no minuto 14. Consertar algo ao vivo: o público olha as suas costas por cinco minutos. Esconder o que falta até alguém perguntar.

## Segurança

O que está na tela pode ser fotografado. Mostre só dados inventados, feche as outras janelas e nunca abra o arquivo com as configurações. `start-again.sql` apaga todas as movimentações: execute só no banco de prática e olhe o endereço antes.

## Atividade guiada

1. Escreva `docs/demonstration.md`: para cada minuto, o que a pessoa aprende e que passo mostra isso. Comece com uma frase para Marina sem nenhuma palavra técnica. Inclua o que não existe e quando vocês vão olhar de novo.
2. No dia, Marina só tem cinco minutos. Que passos saem, e quais nunca saem?
3. Responda em no máximo duas frases cada uma, sem promessa que você não possa cumprir: "Então agora nunca falha?", "Posso ver isso no celular?" e "E se o computador quebrar hoje à noite?"
4. Decida o que você faz se o serviço não iniciar no dia. Depois faça a demonstração para alguém, ou grave a si mesmo, com um relógio. Anote o tempo real de cada parte.

Compare com a [resposta](../answers/README.pt-BR.md#a-demonstração).

## Resumo

Responda às perguntas do cliente, uma por minuto. Ensaie a partir dos dados conhecidos, mostre uma falha que você controla, diga o que falta e tenha um plano para a falha que você não controla.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Documentação para a próxima pessoa](../documentation-for-the-next-person/README.pt-BR.md) · [Próxima: Revisão com rubrica](../review-with-a-rubric/README.pt-BR.md)
