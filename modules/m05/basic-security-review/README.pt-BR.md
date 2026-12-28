# Revisão básica de segurança

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Revisar o serviço com uma lista curta e ordenar os achados por risco

## Pré-requisitos

[Registrar quem fez](../who-did-it/README.pt-BR.md), com Ana ativa de novo, tudo em commits e o serviço no ar.

## Conceitos

Você fechou os buracos que conhecia. Uma revisão procura os outros, e os que você deixou de propósito. Ela não torna o serviço "seguro". Ela diz o que está protegido, o que não está e o que precisa acontecer antes que cada item aberto vire um problema.

Ninguém lê uma lista de cem itens. Faça duas perguntas para cada coisa de valor: o que alguém ganharia, e o que impede hoje? "Hoje" importa. "Vamos pôr HTTPS" não impede ninguém.

Depois ordene por risco, que é a chance junto com a perda, como no plano do M01. A chance depende de onde o serviço está. Na sua máquina, ninguém tenta adivinhar senhas. Na rede da loja, alguém pode tentar. Então um item aberto precisa mais de um momento do que de uma data: "antes que alguém de fora da loja alcance o serviço".

## Exemplos

Um item do começo ao fim. O que alguém ganharia ao adivinhar a senha de marina? O direito de corrigir qualquer número. O que impede hoje? Cada palpite custa tempo. Quanto? Meça, no seu próprio serviço. Salve isto como `guesses.py`:

```python
"""Wrong logins against your own service, and how long a small request waits meanwhile."""
import time
from concurrent.futures import ThreadPoolExecutor

from call import log_in, send

token = log_in("ana")


def guess(_):
    return send("POST", "/login", {"username": "ana", "password": "wrong"})[0]


def wait():
    start = time.perf_counter()
    send("GET", "/products?limit=1", token=token)
    return round((time.perf_counter() - start) * 1000)


print("alone:", wait(), "ms")
with ThreadPoolExecutor(60) as pool:
    start = time.perf_counter()
    answers = pool.map(guess, range(60))
    time.sleep(0.5)
    print("during the guesses:", wait(), "ms")
    print("statuses:", set(answers), "guesses per second:", round(60 / (time.perf_counter() - start)))
```

Execute com `python guesses.py`.

## Resultados esperados

No Linux, com PostgreSQL 17 em Docker e 4 núcleos que outros programas também usavam. Os seus números serão outros:

```text
alone: 19 ms
during the guesses: 1910 ms
statuses: {401} guesses per second: 18
```

Dezoito palpites por segundo é lento para quem tenta todas as palavras, mas dá cerca de um milhão e meio em um dia, e nada os conta. O segundo número é pior: 60 logins ao mesmo tempo fizeram uma requisição pequena da Ana esperar cem vezes mais. Depois de duas execuções do script, a memória do serviço tinha ido de 81 MB a um pico de 940 MB. O que protege a senha também dá um jeito de parar a loja, sem saber senha nenhuma.

O item na revisão fica assim: "Palpites sem limite. Hoje: cada palpite é lento, e nada os conta. Resolver antes que alguém de fora da loja alcance o serviço".

## Erros comuns

Escrever só o que está bom: uma revisão sem itens abertos não foi terminada. Marcar tudo como urgente: aí nada é. Confiar que ninguém conhece o endereço: `/docs` mostra todas as operações, e a proteção precisa funcionar mesmo assim. Resolver o item interessante antes do perigoso.

## Segurança

Meça só serviços que são seus e pare quando tiver o número. Se o repositório é público, uma fraqueza aberta de um serviço em uso real não entra nele. Aqui o serviço roda só na sua máquina com dados inventados, então a página pode ser completa.

## Atividade guiada

1. Escreva `docs/security.md` com duas tabelas. "Protegido" tem o risco, o que o impede e o teste que prova. "Aberto" tem o risco, o que acontece hoje e antes de que precisa ser resolvido. Olhe pelo menos estes: uma requisição sem login, alguém que vende e esconde uma perda, uma cópia roubada do banco, um token roubado, o tráfego entre o cliente e o serviço, as pessoas de exemplo, `/docs` e a coluna `quantity` depois de muitas compras grandes.
2. Ordene os abertos por risco. Depois imagine que amanhã o serviço vai para um computador da loja, na rede dela. A ordem muda?
3. Feche o marco. Apague `guesses.py`. Mude a versão em `app/__init__.py` para `0.4.0` e a primeira linha de `app/main.py` para dizer o que o serviço faz agora. Reinicie e execute:

```bash
python -m app.seed
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.4
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.4/app app
```

O verificador faz login como marina e ana e registra a cada vez um produto chamado `CHECK-` mais um código aleatório. Compare com a [resposta](../answers/README.pt-BR.md#revisão-básica-de-segurança).

## Resumo

O que alguém ganharia, e o que impede hoje? Escreva as duas respostas, ordene por risco e dê a cada item aberto o momento antes do qual ele precisa fechar. O seu Stockhouse está agora no marco 0.4.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Registrar quem fez](../who-did-it/README.pt-BR.md)
