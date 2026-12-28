# M00: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## O que é um capstone

1. Prova, se o pedido original e a sua lista estiverem no repositório. Peça para ver um ponto que ficou de fora e o motivo.
2. Não prova. Um serviço em um notebook, com dados inventados, não diz nada sobre esse número. Peça uma medição, com a máquina, os dados e as requisições usadas, ou tire a frase.
3. Prova em parte, no máximo. Commits pequenos, notas claras e respostas a uma revisão mostram bons hábitos. Não mostram meses de trabalho com outras pessoas.
4. Prova em parte, até alguém tentar. Peça a outra pessoa que siga as instruções em uma máquina que nunca teve o projeto e anote onde ela parou.

A sua frase é boa quando cita algo que outra pessoa consegue conferir, como "sei encontrar e corrigir um defeito que um usuário descreve".

[Voltar para a aula](../what-is-a-capstone/README.pt-BR.md)

## Conferir se você está pronto

1. Duas linhas. `CABLE` soma 0, então o `HAVING` tira essa linha. Para revisar: [HAVING](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m03/having/README.pt-BR.md).

```text
LAMP    6
SWITCH  7
```

2. Começa com 4. O servidor funciona e entendeu o pedido; o pedido não cabe no estoque atual. O guia usa 409. Um status que começa com 5 diria ao cliente que o serviço quebrou e que tentar de novo pode ajudar. Para revisar: [erros do cliente](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m02/client-errors/README.pt-BR.md).

3. A mudança que você já fez vai junto para a branch nova. Para revisar: [criar e trocar de branch](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/branches/01-create-and-switch/README.pt-BR.md).

```bash
git switch -c fix-balance
git add stock.py
git commit -m "fix: refuse a change that leaves the balance below zero"
```

4. O status 422, porque `abc` não é um número inteiro. A função nem é executada. Para revisar: [primeira aplicação](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m00/first-application/README.pt-BR.md).

5. A regra que pula uma mudança que deixaria o total abaixo de zero. Sem o `if`, o teste continua passando. Para revisar: [valores de limite](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m02/boundary-values/README.pt-BR.md).

```python
def test_balance_skips_a_change_that_would_go_below_zero():
    assert balance([10, -4, -8]) == 6
    assert balance([10, -10]) == 0
```

Com quatro ou cinco respostas certas, siga em frente. Com duas ou três, revise esses assuntos e siga. Com nenhuma ou uma, estude antes os guias anteriores, porque aqui os assuntos aparecem juntos.

[Voltar para a aula](../readiness-check/README.pt-BR.md)

## O cliente e o pedido

Uma tabela possível:

| Frase | Fato | Desejo | Dúvida |
|---|---|---|---|
| 4 | Produtos mudam de depósito, e por horas não estão em nenhuma planilha | Saber onde tudo está a qualquer momento | Você quer ver "a caminho", ou basta sair de um lado e entrar no outro? |
| 5 | Produtos são separados para clientes | Nenhum dito | Por quanto tempo ficam separados, e quem pode liberar? |
| 6 | Hoje os números são corrigidos à mão | Limitar quem corrige e saber quem corrigiu | Quem são "algumas pessoas"? Um vendedor pode ver as correções? |
| 7 | Nenhum | Um aplicativo com gráficos, "seria legal" | O que você quer decidir quando olhar os gráficos? |
| 8 | Nenhum | Confiar no sistema e ter logo | O que acontece na loja se ele parar por uma hora? Que data importa, e por quê? |

As duas marcadas aqui são as das frases 5 e 4. A resposta sobre produtos separados decide se a quantidade disponível é diferente da quantidade na prateleira. A resposta sobre caixas a caminho decide se uma transferência é um passo ou dois. As duas mudam as tabelas e as regras. Já os gráficos podem esperar sem mudar mais nada.

[Voltar para a aula](../the-client-and-the-request/README.pt-BR.md)

## O projeto Stockhouse

1. `app/database.py`. Se o jeito de conectar mudar, só esse arquivo muda.
2. Da variável de ambiente `STOCKHOUSE_DATABASE_URL`, lida em `app/settings.py`. Sem ela, o serviço se recusa a iniciar e o erro cita a variável. Ele nunca mostra o valor, porque o valor contém uma senha.
3. Nenhuma. O marco 0.1 só prova que o serviço inicia, chega ao banco e informa o próprio estado. Isso é útil para a equipe, mas Marina ainda não consegue fazer nada com ele. Diga isso com honestidade quando mostrar.

[Voltar para a aula](../the-stockhouse-project/README.pt-BR.md)

## Preparar o ambiente

1. Um teste falha, o que espera um serviço pronto. Os outros oito passam: o serviço inicia, está no ar e diz que não está pronto.

```text
FAILED tests/test_service.py::test_ready_when_the_database_answers
1 failed, 8 passed in 0.17s
```

2. Os três testes que precisam do endereço real param com um erro, antes de começar. Os outros seis não usam a variável:

```text
RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
6 passed, 3 errors in 0.15s
```

A segunda é mais fácil, porque a mensagem cita o que corrigir. Na primeira, o teste só mostra 503 no lugar de 200. O serviço não tem como saber se a porta está errada ou se o servidor está parado, então você precisa conferir o endereço e o servidor. Por isso é bom recusar uma configuração ruim logo no início, sempre que o serviço conseguir reconhecê-la.

[Voltar para a aula](../preparing-the-environment/README.pt-BR.md)

## Executar o primeiro marco

1. Com o banco rodando, o verificador não encontra nada errado. Com ele parado, encontra o problema:

```text
problem: GET /ready: expected 503, got 200
Milestone 0.1, database stopped: 1 problem(s).
```

2. O teste abaixo falha, porque espera 503 e recebe 200. Ele monta o serviço com um endereço onde nada escuta, então o seu banco continua rodando:

```text
FAILED tests/test_service.py::test_alive_but_not_ready_without_the_database
1 failed, 8 passed in 0.17s
```

3. A pergunta custa uma consulta muito curta e é a razão de existir do `/ready`. Uma resposta que nunca muda não informa nada. Se o custo um dia virasse problema, daria para guardar a resposta por alguns segundos, depois de medir.

[Voltar para a aula](../running-the-first-milestone/README.pt-BR.md)

## Seu ritmo de trabalho

1. Os dez testes passam. A mensagem piorou e ninguém percebeu: os testes só conferem que ela cita a variável. A parte que ajuda quem lê a corrigir o problema não tem teste.

2. O menor teste é uma linha a mais no teste que já confere a mensagem. `PREFIX` também entra no import do começo do arquivo:

```python
from app.settings import DATABASE_URL, PREFIX, Settings, load_settings
```

```python
        load_settings(environment)
    assert PREFIX in str(error.value)
    assert "secret" not in str(error.value)
```

Enquanto as palavras faltam, quatro casos falham. Com a mensagem de volta, tudo passa:

```text
4 failed, 6 passed in 0.19s
10 passed in 0.17s
```

Uma boa mensagem para o commit é "test: check that the error shows the expected start". Não precisa de nota, porque não houve escolha para explicar.

3. Quatro ciclos, nesta ordem: corrigir a verificação de saúde, porque alguém está esperando; renomear a variável, sozinha, para a revisão ser fácil; criar a tabela de produtos; atualizar o README no mesmo ciclo da mudança que ele descreve, ou sozinho se já estava errado. A tabela precisa de uma nota, porque as chaves e as colunas são escolhas caras de mudar depois.

[Voltar para a aula](../working-rhythm/README.pt-BR.md)
