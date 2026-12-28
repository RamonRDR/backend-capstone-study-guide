# Conferir se você está pronto

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Conferir o seu ponto de partida com tarefas curtas e escolher o que revisar antes

## Pré-requisitos

[O que é um capstone](../what-is-a-capstone/README.pt-BR.md). Nada precisa ser instalado: leia e responda no papel.

## Conceitos

Este guia junta Python, SQL, HTTP, Git, FastAPI e testes automatizados. Ele não ensina tudo isso de novo desde o começo. Você não precisa dominar cada um. Precisa do suficiente para ler um exemplo curto e achar o que não lembra.

A pergunta "eu sei SQL?" não tem uma resposta útil. Uma tarefa curta tem: ou a sua resposta bate, ou não bate. Então meça com tarefas e revise só o que falhou. Revisar tudo antes é um jeito confortável de nunca começar.

## Exemplos

Esta é uma tarefa do mesmo tamanho das que estão na atividade. O que ela mostra?

```python
def balance(changes):
    total = 0
    for change in changes:
        if total + change < 0:
            continue
        total += change
    return total


print(balance([10, -4, -8, 5]))
```

## Resultados esperados

```text
11
```

Depois de 10 e -4, o total é 6. A mudança de -8 deixaria o total em -2, então ela é pulada, e 5 leva a 11. Se você escreveu 3, somou tudo e não viu o `continue`. Isso é um erro de leitura, não uma falta no seu Python. Os dois contam, mas só a falta pede uma revisão.

## Erros comuns

Olhar a resposta antes de escrever a sua: ler uma solução dá a sensação de saber. Tratar um erro como prova de que você não está pronto: ele só diz que aula abrir. Pular a lista porque você terminou um curso: ela leva poucos minutos e não custa nada.

## Segurança

As tarefas usam dados inventados e não executam nada. Quando você revisar com um exemplo de outro lugar, leia antes de executar, principalmente se ele apaga arquivos ou tabelas.

## Atividade guiada

Escreva cada resposta antes de abrir a solução.

1. SQL. A tabela `movements` tem as linhas abaixo. Que linhas a consulta devolve?

```text
sku     change
LAMP        10
LAMP        -4
CABLE        3
CABLE       -3
SWITCH       7
```

```sql
SELECT sku, SUM(change) AS quantity
FROM movements
GROUP BY sku
HAVING SUM(change) > 0
ORDER BY sku;
```

2. HTTP. Um cliente pede para retirar 50 unidades e só existem 12. O status deve começar com 2, 4 ou 5? Por quê?

3. Git. Você está na `main` e mudou o arquivo `stock.py`. Escreva os comandos que registram essa mudança em uma branch nova chamada `fix-balance`.

4. FastAPI. O que a requisição `GET /products/LAMP?limit=abc` recebe?

```python
@app.get("/products/{sku}")
def product(sku: str, limit: int = 10) -> dict[str, object]:
    return {"sku": sku, "limit": limit}
```

5. Testes. O único teste da função `balance`, do exemplo, está abaixo. Que regra da função pode quebrar sem nenhum teste falhar? Escreva o teste que falta.

```python
def test_balance_adds_the_changes():
    assert balance([10, -4]) == 6
```

Compare com a [resposta](../answers/README.pt-BR.md#conferir-se-você-está-pronto), que também diz o que revisar.

## Resumo

Meça com tarefas curtas em vez de uma sensação. Revise só o que falhou e comece: o próprio projeto vai mostrar o resto.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: O que é um capstone](../what-is-a-capstone/README.pt-BR.md) · [Próxima: O cliente e o pedido](../the-client-and-the-request/README.pt-BR.md)
