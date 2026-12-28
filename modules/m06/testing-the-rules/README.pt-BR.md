# Testar as regras

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Testar as regras de negócio sem servidor nem banco

## Pré-requisitos

[Um plano de testes por risco](../a-test-plan-by-risk/README.pt-BR.md), com tudo em commits. O PostgreSQL só é necessário uma vez, para executar a suíte inteira.

## Conceitos

As regras do estoque recebem números e respondem com um número ou uma recusa. Por isso o M04 as testou com uma tabela de casos, sem servidor nem banco. Uma tabela tem uma fraqueza: só contém as situações que alguém imaginou.

Neste nível existe outro caminho. Os números que importam são pequenos, e cada chamada leva menos de um milionésimo de segundo, então um teste pode tentar **todos** os casos pequenos. Ele precisa de uma frase que seja verdadeira para todos, e a frase não pode copiar o código. O código diz "o que sai precisa estar disponível". O teste diz o mesmo fato pelo outro lado: "o que fica precisa cobrir as unidades separadas".

O preço é a leitura. Uma tabela de exemplos pode ser mostrada à Marina, e um laço não. Então o laço encontra, e a tabela explica.

## Exemplos

Alguém quer "simplificar" a regra. Em `balance_after`, em `app/rules.py`, faça esta mudança errada de propósito:

```python
    available = balance - reserved or balance
```

Execute a suíte inteira. Depois crie `tests/test_lab.py`, um arquivo só para esta aula:

```python
from app import rules


def test_every_small_case():
    """What stays must cover the units set aside. Nothing else is refused."""
    for balance in range(31):
        for reserved in range(balance + 1):
            for change in range(-35, 36):
                fits = balance + change >= reserved
                try:
                    after = rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH")
                except rules.NotEnoughUnits as refusal:
                    assert not fits and refusal.extra == {"available": balance - reserved}
                else:
                    assert fits and after == balance + change
```

```bash
python -m pytest -q tests/test_rules.py tests/test_lab.py -l
```

## Resultados esperados

A suíte de 150 testes aceita o defeito. O laço não aceita, e `-l` mostra os valores que o quebraram. Executado no Linux com PostgreSQL 17 em Docker, encurtado:

```text
balance    = 1
change     = -35
reserved   = 1
FAILED tests/test_lab.py::test_every_small_case - AssertionError: assert (not...
1 failed, 19 passed in 0.05s
```

Com a regra correta, o laço tenta 35.216 casos em 0,02 s. Pela API, uma venda levou cerca de 0,05 s aqui, então os mesmos casos precisariam de quase meia hora, por cálculo e sem contar o preparo.

## Erros comuns

Copiar a fórmula do código para o teste: os dois erram juntos, e o teste passa. Números aleatórios sem anotar quais: o teste falha hoje, passa amanhã, e ninguém sabe qual era o caso. Um mock do banco para testar uma regra: se a regra precisa dele, ela está no lugar errado. Conferir só que algo foi recusado: a recusa também leva um número, e quem vende o lê.

## Segurança

Você está quebrando o código real de propósito. Faça um commit antes de cada experimento, uma mudança por vez, e termine com `git status`: `app/rules.py` não pode aparecer na lista.

## Atividade guiada

1. Explique o defeito nas palavras da Marina: o que agora pode ser vendido? Por que nenhum caso de `test_rules.py` o viu?
2. Acrescente uma linha aos casos de `test_the_refusal_says_how_many_are_available`, com números que a Marina entenderia, e veja falhar. Depois conserte a regra e veja passar. Mantenha esse caso.
3. Tente estas duas mudanças, uma por vez, e antes de cada execução preveja quantos testes percebem. Na recusa, troque `available=available` por `available=balance`. No `if`, apague `change < 0 and`. Uma delas ninguém percebe. Falta um teste?
4. Decida se `test_lab.py` fica no projeto e escreva o motivo.

Compare com a [resposta](../answers/README.pt-BR.md#testar-as-regras).

## Resumo

Uma regra que só depende dos argumentos pode ser testada com todos os casos pequenos. Enuncie o fato de um jeito diferente do código e transforme cada surpresa em um exemplo que uma pessoa consegue ler.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Um plano de testes por risco](../a-test-plan-by-risk/README.pt-BR.md) · [Próxima: Testar com o PostgreSQL](../testing-with-postgresql/README.pt-BR.md)
