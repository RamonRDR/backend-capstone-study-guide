# Quem pode fazer o quê

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Montar uma tabela de papéis e operações e encontrar os casos que ninguém decidiu

## Pré-requisitos

[Listas e relatórios](../../m04/lists-and-reports/README.pt-BR.md), com o Stockhouse 0.3 no ar em `my-stockhouse`, os dados de exemplo carregados e o ambiente ativo em um segundo terminal.

## Conceitos

A Marina escreveu: "Só algumas pessoas deveriam poder corrigir os números, e quero saber quem corrigiu". O seu serviço não tem resposta para isso. Ele não sabe quem está chamando, então todo mundo pode fazer tudo.

A tentação é acrescentar um login agora e decidir o resto rota por rota. Aí cada rota ganha a opinião de quem a escreveu naquele dia. Antes vem uma tabela: uma linha para cada operação, uma coluna para cada tipo de pessoa e um sim ou não em cada célula.

Acrescente mais uma coluna, "Quem decidiu". Ela guarda quem tomou a decisão, ou a palavra "ninguém". Essa coluna faz o trabalho de verdade, porque separa uma decisão da cliente de um palpite seu.

Tenha poucos tipos de pessoa, porque cada papel novo traz mais perguntas e mais testes. A Lumen tem dois: `seller`, quem vende, e `manager`, quem gerencia.

## Exemplos

Este módulo envia muitas requisições, como pessoas diferentes. Crie uma ferramenta pequena, `call.py`, na raiz de `my-stockhouse`. Ela evita JSON na linha de comando, que cada terminal trata de um jeito. Ela substitui a `tools/call.py` do M04, que não conhece pessoas:

```python
"""Send one request to your own service, as nobody or as one of the sample people.

    python call.py nobody GET /products
    python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=1
"""
import json
import sys
import urllib.error
import urllib.request


def send(method, path, body=None, token=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request("http://127.0.0.1:8000" + path, data, method=method)
    request.add_header("Content-Type", "application/json")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def log_in(username):
    return json.loads(send("POST", "/login", {"username": username, "password": "practice-only"})[1])["token"]


if __name__ == "__main__":
    who, method, path, *fields = sys.argv[1:]
    pairs = (field.split("=", 1) for field in fields)
    body = {name: int(value) if value.lstrip("-").isdigit() else value for name, value in pairs}
    print(*send(method, path, body or None, None if who == "nobody" else log_in(who)))
```

O login ainda não existe, então por enquanto só `nobody` funciona. Corrija as lâmpadas sem dizer quem você é, leia o histórico e devolva o número. Depois peça ao contrato a lista de operações, para a sua tabela não esquecer nenhuma:

```bash
python call.py nobody POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-5
python call.py nobody GET "/products/LAMP-E27/movements?limit=1"
python call.py nobody POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=5
python -c "from app.main import create_app; [print(method.upper(), path) for path, methods in create_app().openapi()['paths'].items() for method in methods]"
```

## Resultados esperados

Executado no Linux com PostgreSQL 17 em Docker, a partir dos dados de exemplo. Os seus números mudam com o que você registrou no M04. As respostas dos dois primeiros comandos:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-5,"reason":"correction","balance":20}
200 {"items":[{"id":8,"warehouse":"NORTH","change":-5,"reason":"correction","created_at":"2026-12-28T02:21:10.580318Z"}],"next":8}
```

Cinco lâmpadas sumiram, e o histórico diz quando, mas não quem. O último comando mostra 13 operações, de `POST /products` a `GET /ready`. Elas são as linhas da sua tabela.

## Erros comuns

Escrever a tabela de memória: a operação que você esquece é a que fica aberta. Esconder um botão da tela e chamar isso de permissão: qualquer pessoa consegue enviar a requisição sem a tela. Preencher uma célula duvidosa com "sim, por enquanto": ninguém volta nela.

## Segurança

Quando você não souber, escreva "não" e pergunte. Quem é recusado por engano reclama no mesmo dia. Quem pode demais por engano não diz nada. Até o fim deste módulo, mantenha o serviço só na sua máquina.

## Atividade guiada

Crie `docs/roles.md` com esta tabela:

| Operação | Sem login | `seller` | `manager` | Quem decidiu |
|---|---|---|---|---|
| Registrar uma correção | Não | Não | Sim | Marina: "só gerentes" |

1. Acrescente as outras operações, mais o login e o logout, que chegam na próxima aula. Uma operação do contrato precisa de mais de uma linha. Qual, e por quê?
2. Preencha a última coluna usando só `request.md`, `docs/requirements.md` e `docs/acceptance.md`. Escreva "ninguém" onde não achar resposta.
3. Para cada "ninguém" que é assunto do negócio, escreva uma pergunta para a Marina que mostre um caso concreto. As técnicas, decida você.

Compare com a [resposta](../answers/README.pt-BR.md#quem-pode-fazer-o-quê), que tem as respostas da Marina. As próximas aulas seguem essas respostas.

## Resumo

Uma linha para cada operação, poucos papéis e quem decidiu cada célula. As células com "ninguém" são o resultado que você procurava.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Acrescentar login ao serviço](../adding-login/README.pt-BR.md)
