# M08: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Logs que respondem perguntas

1. Um bom conjunto de decisões:

| Campo | Decisão | Motivo |
|---|---|---|
| Corpo | Não | No login, o corpo tem a senha |
| `reference` | Não | Deveria ser o número de um pedido, mas um dia alguém digita o nome de um cliente |
| `sku` | Possível | Não identifica ninguém. O Stockhouse deixa de fora até uma pergunta real precisar dele |
| Nome de usuário | Não | O `id` basta para encontrar a pessoa, e só para quem pode ler a tabela |
| `type` | Possível | Quem o escreve é o serviço, não o cliente, e ele separa as recusas que têm o mesmo 409 |

Os dois "possíveis" são escolhas. A sua resposta é boa se faz duas perguntas: o cliente consegue colocar qualquer coisa nesse campo, e que pergunta ele responderia?

2. Você consegue dizer: eram 08:17:59 UTC, foi a conta de Ana, `POST /movements` foi recusado com 409, e o serviço estava funcionando. Não consegue dizer qual produto nem quantas unidades, nem qual das recusas com 409 foi. O banco também não sabe, porque uma venda recusada não deixa linha. Só a resposta que Ana viu tinha isso. Em uma venda aceita, a hora e o usuário encontram a linha em `movements`, com o produto e a quantidade.

3. A busca encontra duas requisições diferentes com um só número, então o número não identifica nada. O cliente também poderia escrever um e-mail ali, e ele entraria no log. `test_the_number_is_ours_and_never_repeats` falha. Nesta execução (encurtado):

```text
{"time": "2026-12-28T08:18:28.880+00:00", ... "request": "9f2c41d07be35a18", "method": "GET", "route": "/products", "status": 401, "ms": 5}
{"time": "2026-12-28T08:18:28.888+00:00", ... "request": "9f2c41d07be35a18", "method": "GET", "status": 404, "ms": 1}
```

A segunda linha não tem `route`, porque o endereço não existe, e o log não copia o que alguém inventou.

4. O juiz diz `caught`. Um bom registro cita a alternativa que você recusou, como manter o log do uvicorn, e admite o custo: algumas perguntas não têm resposta no log. O do guia, em inglês, é o [0010](../../../stockhouse/1.0/docs/decisions/0010-one-line-for-each-request.md).

[Voltar para a aula](../logs-that-answer-questions/README.pt-BR.md)

## Diagnosticar uma falha

1. A camada é a migração. O login responde 500, o que parece um defeito no código, e o log concorda:

```json
{"time": "2026-12-28T08:18:44.426+00:00", "level": "error", "event": "defect", "request": "cf8d847148250313", "error": "ProgrammingError", "where": "routes.py:63 > access.py:51"}
```

Mas quem segue a ordem nunca abre `access.py`. A segunda pergunta já respondeu:

```text
503 {"status":"database not migrated"} 092a846b98122931
```

Primeira coisa a fazer: conferir se o endereço aponta para o banco que você pensa. Depois ver por que a migração não rodou, antes de executá-la. Um banco vazio no lugar do verdadeiro tem o mesmo sintoma, e migrá-lo só esconderia o erro.

2. A camada é a regra. Tudo está saudável, e o log tem uma linha com 409 e o nível `info`: para o serviço, nada está errado. A evidência está na resposta, que se contradiz:

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"65 units of CABLE-10 are available in NORTH.","available":65} 63f6368ebea7be18
```

Primeira coisa a fazer: comparar com `docs/acceptance.md`. "Norte tem 25 lâmpadas, retirar 25: aceito". A recusa está errada, então é um defeito, e `test_the_last_unit_can_be_sold` também falha. Nenhum log encontra esse tipo de falha. Uma pessoa encontra.

3. A camada é a requisição: ready responde 200, e uma operação responde 500 para um produto. O número da resposta encontra a linha, com os seus próprios números de linha:

```json
{"time": "2026-12-28T08:19:06.354+00:00", "level": "error", "event": "defect", "request": "d3419d7cd1c0ad26", "error": "IndexError", "where": "routes.py:98 > catalog.py:88 > catalog.py:45"}
```

Primeira coisa a fazer: perguntar o que os interruptores têm de diferente das lâmpadas. Eles não têm movimentações, então a lista está vazia e não tem último item. A linha 45 é o lugar, e "uma lista vazia" é a causa. Agora, e só agora, abra o código e escreva o teste.

As suas notas são boas se outra pessoa conseguiria chegar à mesma camada com elas, e se nenhuma linha começa com "eu acho".

[Voltar para a aula](../diagnosing-a-failure/README.pt-BR.md)

## De uma issue à correção

1. Não é um defeito novo. O fim do teste antigo usava um nome com 41 letras para fazer o PostgreSQL recusar, e conferia que o erro não mostra o hash da senha. Agora o comando recusa o nome antes de o banco vê-lo. A proteção do hash ainda é necessária, então o teste vai direto ao banco. Importe `transaction` de `app.database` e mude o fim:

```python
    with pytest.raises(DataError) as error, transaction(engine) as session:  # the name is too long for the column
        session.add(User(username="a" * 41, role="seller", password=access.hash_password("a long enough one")))
    assert "$" not in str(error.value)  # it separates the salt from the hash
```

```text
204 passed in 14.93s
```

O seu número é maior se você guardou testes próprios. Apagar as linhas antigas também deixaria a suíte verde, com uma proteção a menos.

2. Aqui, renomear:

```text
id  username  active  suggestion  movements  taken
3   Bruno     True    bruno       0          False
(1 rows)
```

```bash
python tools/sql.py "UPDATE users SET username = 'bruno' WHERE username = 'Bruno'"
python call.py nobody POST /login username=bruno password=practice-only
```

Existe uma linha, o nome `bruno` está livre, e a senha continua funcionando, porque o hash dela não depende do nome. Desativar também seria correto, mas Bruno precisaria de outra conta. Uma migração para todas é a pior escolha: com um `bruno` e um `Bruno`, ela para na regra de unicidade, ou alguém precisa decidir qual das duas pessoas fica com o nome. Uma linha merece uma pessoa que olhe. Avise Bruno do nome novo e apague `names.sql`.

3. O juiz o encontra com o seu teste novo:

```text
caught  a name that can never log in is accepted
        FAILED tests/test_access.py::test_a_name_that_could_never_log_in_is_refused[Bruno]
1 of 1 defects caught.
```

4. Um exemplo. O número 12 é inventado:

```markdown
# fix: refuse a name that could never log in

Fixes #12.

**What happened.** `python -m app.users add Bruno seller` said "Done.", and Bruno could not log in.

**Cause.** The login accepts only small letters. The command accepted anything. The rule existed in one of the two places.

**Change.** The rule is now `rules.USERNAME`, and both use it. The command says which letters it accepts.

**Proof.** `test_a_name_that_could_never_log_in_is_refused` failed for five names before the change. Suite: 204 passed.

**Before delivering.** People added with a wrong name stay in the database. The query below lists them. Rename each one by hand and tell the person. (The query goes here.)

**Not here.** The login does not turn "Bruno" into "bruno". That would change the contract, and nobody asked for it.
```

E para Marina: "Bruno já consegue entrar, com `bruno` em letras minúsculas e a mesma senha. O comando aceitava um nome que o login recusa; de agora em diante ele avisa na hora, e ninguém estava sendo bloqueado."

Um bom texto pode ser entendido sem abrir o código, tem uma prova que alguém consegue repetir, diz o que a mudança não faz e não esquece as linhas antigas. No GitHub, a palavra [Fixes](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) com o número fecha a issue quando o pull request entra na branch padrão.

[Voltar para a aula](../from-issue-to-fix/README.pt-BR.md)

## Documentação para a próxima pessoa

1. Essa cópia tem as tabelas e nenhuma linha. A contagem diz 0. O histórico das lâmpadas está vazio. E a perigosa:

```text
product_id  warehouse_id  balance  history
(0 rows)
```

"Nenhuma divergência" também é a resposta de um banco vazio, onde nada pode divergir. Uma verificação que passa sem nada dentro precisa de uma segunda, que conte. Por isso a página pede a contagem e manda comparar com o original.

2. Algumas linhas de uma boa tabela de sintomas:

| O que você vê | Onde olhar | Causa comum |
|---|---|---|
| O serviço não inicia | A última linha da saída dele | Falta uma configuração, e a mensagem diz qual |
| 503, `database unavailable` | O campo `reason` no log | O banco parou, ou a senha está errada |
| 503, `database not migrated` | O endereço e depois a saída da migração | O banco errado, ou uma migração que falhou |
| 500 | A linha `defect` com o mesmo número | Um defeito: abra uma issue com o número |

As páginas completas do guia, em inglês, são o [README](../../../stockhouse/1.0/README.md) e a [página de operação](../../../stockhouse/1.0/docs/operation.md). A segunda foi escrita para o ensaio da loja, com containers. Se você executa sem Docker, os seus comandos são outros, e isso está certo: a página descreve o seu serviço.

3. Um exemplo inventado das anotações:

| Onde a pessoa parou | O que foi corrigido |
|---|---|
| Recebeu 401 em `GET /products` e não sabia que precisava de login | O README agora diz, com o usuário e onde colocar o token |
| Procurou "database" na página, e ela só dizia "PostgreSQL" | A tabela usa as palavras que aparecem na tela |

Um bom teste tem pelo menos um lugar em que a pessoa parou. Se não houve nenhum, veja se você ajudou. Anote quem tentou e quando. Se foi só você, diga: Q3 pede alguém que nunca viu o projeto e continua em aberto até lá.

[Voltar para a aula](../documentation-for-the-next-person/README.pt-BR.md)

## A demonstração

1. Um exemplo comentado, encurtado:

| Minuto | Marina aprende | Passo |
|---:|---|---|
| 0 | "Você vai saber o que ainda pode vender e por que o número é esse" | Só a frase |
| 1 a 3 | O número de cada lugar e a venda que o mudou | Saldos, venda de 10, histórico |
| 4 a 5 | As 12 lâmpadas não se repetem | 10 separadas, venda de 6 recusada com "5 disponíveis" |
| 6 | Só uma gerente corrige, com um nome no histórico | Ana recusada, Marina aceita |
| 7 a 8 | O que acontece quando para | A falha planejada e a volta |
| 9 | O que não existe: aplicativo, gráficos, uso em outro computador | Só palavras, e as perguntas |

Uma boa página tem uma ideia por linha, um motivo que vem da mensagem de Marina, a falha com a explicação e os limites antes das perguntas. A do guia, em inglês, é [demonstration.md](../../../stockhouse/1.0/docs/demonstration.md).

2. Ficam os saldos, a venda de 6 recusada, a falha com a volta e o que falta. Os três primeiros respondem ao prejuízo que começou o projeto e ao medo de depender dele. O último protege vocês dois. As correções e o histórico podem sair: ofereça-os nas perguntas.

3. Um exemplo de cada:

- "Pode parar, como você viu. Quando para, ele avisa e não perde nada, e vocês anotam no papel enquanto isso, como combinamos."
- "Hoje não: ele só responde nesta máquina, porque a conexão ainda não é criptografada. Isso vem antes de qualquer outro computador usar."
- "Voltamos à última cópia dos dados, e o que veio depois é digitado de novo a partir do papel. Hoje alguém precisa fazer essa cópia à mão, e torná-la automática está na lista da primeira semana."

4. Guarde a saída de um bom ensaio em um arquivo. Se o serviço não iniciar, dê a si mesmo um minuto, avise e continue com a saída guardada, dizendo que é do ensaio. Encontrar a causa fica para depois, com o número da requisição. O tempo real quase sempre é maior que o planejado, e a diferença diz o que cortar.

[Voltar para a aula](../the-demonstration/README.pt-BR.md)

## Revisão com rubrica

1. Uma boa resposta para cada comentário:

- **Redis: não vai mudar.** "Todo mundo" não é evidência. Tokens no PostgreSQL não precisam de outro servidor, e uma pessoa desativada os perde na mesma transação. O motivo está na decisão sobre os tokens. Uma medição que mostre uma consulta lenta reabriria o assunto.
- **Duas vendas ao mesmo tempo: mudou**, mas não os testes. O comentário está errado, porque `tests/test_simultaneous.py` existe. Também é útil, porque uma pessoa honesta não o encontrou. O README agora tem uma linha que leva a `docs/testing.md`.
- **O produto não está no log: as duas são defensáveis.** "Não vai mudar: ninguém precisou ainda, e o cliente recebe o motivo", ou "vai mudar, com o `type` da recusa", que não repete nada que o cliente escreveu. Dizer "está no banco" é errado: uma venda recusada não deixa linha.
- **A porta: mudou.** A tabela "Se não iniciar" agora tem o texto do erro e a variável `STOCKHOUSE_DB_PORT`. Levou pouco tempo, e custou dez minutos a quem revisou.

2. O que olhar precisa ser uma ação, não uma opinião. Por exemplo: "quebre uma regra: um teste falha por esse motivo?", "tente cada operação sem token", "pare o banco e encontre a causa só com `operation.md`", "falta alguma coisa que nenhuma página admite?". A tabela completa do guia, em inglês, está em [review.md](../../../stockhouse/1.0/docs/review.md).

3. Uma boa página pronta tem algo visto em cada linha, pelo menos um ponto abaixo de 2, nenhuma resposta que só agradece ou explica, um commit ou uma issue para cada mudança, pelo menos uma recusa com motivo se você discordou, e o nome ou o papel de quem preencheu, com a data.

[Voltar para a aula](../review-with-a-rubric/README.pt-BR.md)

## Fechar a versão 1.0.0

1. As três linhas do exemplo mostram a primeira parte. Um exemplo do que mudou do plano:

| Primeiro plano | O que aconteceu | Por quê |
|---|---|---|
| Produtos entram só com os dados de exemplo | `POST /products` e `POST /warehouses` | Ninguém tinha perguntado como o primeiro produto entra |
| Retirar do saldo | Retirar do que está disponível | Unidades separadas estavam sendo vendidas |

E do que falta:

| Falta | Quem sente | Por quê | Antes de quê |
|---|---|---|---|
| HTTPS | Todos, quando outra máquina se conectar | O serviço responde só nesta máquina | Antes de sair desta máquina |
| Um limite de logins errados | Quem tem uma senha fraca, e todos quando muitos chegam juntos | Ninguém de fora o alcança hoje | O mesmo momento |
| Uma cópia dos dados que roda sozinha | Marina, no dia de um disco quebrado | Hoje é feita à mão, e a restauração foi ensaiada | A primeira semana de uso real |
| Trocar uma senha esquecida | Quem a esquecer | A revisão encontrou | O primeiro dia com pessoas reais |
| O aplicativo e os gráficos | Os vendedores | Uma lista responde o que comprar | Depois do primeiro mês, com a lista em uso |

Um bom fechamento não tem requisito sem linha nem "sim" sem prova, tem pelo menos um "em parte" ou um item ausente que incomoda e pelo menos uma coisa que você faria de outro jeito, como escrever o teste simultâneo antes da primeira venda. O do guia, em inglês, é [closing.md](../../../stockhouse/1.0/docs/closing.md).

2. Um exemplo, com a sua própria data:

```markdown
## 1.0.0, 2026-12-28

- The first version that is delivered to Lumen Supplies. From here on, a breaking change goes to a new address, `/v2`.
- Every answer has a number in `X-Request-ID`. Send it when you report a problem.
- **Fixed:** a person added with a capital letter could never log in. The command now refuses the name and says which letters it accepts.
- For whoever runs the service: each request is one line of JSON in the log, and `docs/operation.md` says how to read it.
```

A constante nova em `rules.py` e os testes novos ficam de fora: importam a quem muda o código, e o Git conta essa história. Em `docs/delivery.md`, voltar da 1.0 para a 0.6 é possível, porque nenhuma tabela mudou.

3. No Linux com PostgreSQL 17 no Docker, o juiz levou 80 segundos com quatro núcleos. O fim de cada comando:

```text
1.0.0
204 passed in 15.80s
16 of 16 defects caught.
Milestone 1.0, database running: 0 problem(s).
```

Os seus números são maiores se você guardou os seus testes e o seu defeito do M06. A comparação cita só o que você mudou de propósito, além das pastas `__pycache__`. Se o verificador diz que falta `X-Request-ID`, ele encontrou uma cópia antiga do serviço.

4. Um exemplo: "O meu projeto prova que sei levar um pedido pouco claro até um serviço entregue. Qualquer pessoa pode conferir: siga o README, execute `python tools/judge.py` e leia em `docs/closing.md` o que falta. Ele não prova que suporta muitos usuários nem como trabalho em equipe, porque testei em uma máquina só e escrevi sem mais ninguém."

Uma boa resposta cita uma prova que uma pessoa desconhecida consegue executar e um limite. Se a sua primeira frase pedia mais do que o projeto mostra, mude a frase e mantenha o projeto. Aqui termina o caminho do pedido à entrega. O que vem depois, outro cliente ou outra versão, começa de novo com uma mensagem pouco clara.

[Voltar para a aula](../closing-version-one/README.pt-BR.md)
