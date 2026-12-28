# Desafios

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cada desafio começa em uma pasta nova, com um Stockhouse completo que tem o problema. Execute os comandos na pasta do guia, com o ambiente e as duas variáveis do seu Stockhouse. Mude os arquivos, execute o verificador e só então abra a solução. Os seus nomes e o seu texto podem ser diferentes. Passar no verificador não prova que o trabalho é perfeito.

## 1. O mesmo código duas vezes

**Junior** · **Dificuldade:** fundamental · 20 minutos

Marina digitou um depósito novo com o código `NORTH`, que já existe, e a tela disse que o serviço falhou. Uma pessoa da equipe tinha acabado de mudar `add_warehouse`, porque "o código não deveria ser conferido de dois jeitos". Conserte a função.

- Um código que já existe é recusado com 409 e o tipo `/problems/already-exists`.
- A recusa não muda nada: o depósito que já estava lá fica com o nome dele.
- Dois depósitos podem ter o mesmo nome, porque só o código nunca se repete.

```bash
python practice/exercise.py start m11/the-same-code-twice ../the-same-code-twice
```

**Arquivos que mudam:** `app/catalog.py`

```bash
python practice/exercise.py check m11/the-same-code-twice ../the-same-code-twice
```

**Aulas:** [Regras no banco](../modules/m03/rules-in-the-database/README.pt-BR.md), [A primeira fatia completa](../modules/m04/first-complete-slice/README.pt-BR.md), [Um só formato de erro](../modules/m02/one-error-format/README.pt-BR.md)

## 2. O que parou de vender

**Junior** · **Dificuldade:** fundamental · 25 minutos

Marina quer fazer uma pequena promoção com o que está parado: "quais produtos estão nas prateleiras e não foram vendidos desde 25 de novembro?". Uma pessoa da equipe escreveu a consulta, e Marina parou na primeira linha: ali aparecem 50 lâmpadas, e ela contou 25. Conserte a consulta. Ela devolve três colunas: `sku`, `quantity` e `last_sale`.

- `quantity` é a soma das unidades em todos os depósitos. Um produto sem unidades não aparece.
- Um produto aparece quando a última venda dele é anterior a `2026-11-25T00:00:00Z`, ou quando nunca foi vendido.
- `last_sale` é o dia da última venda em UTC, como um texto do tipo `2026-11-20`, ou `NULL` quando não existe.
- Só o motivo `sale` é uma venda.
- Os produtos que nunca foram vendidos vêm primeiro. Depois vem a venda mais antiga, e o `sku` decide um empate.

```bash
python practice/exercise.py start m11/what-stopped-selling ../what-stopped-selling
```

**Arquivos que mudam:** `queries/what-stopped-selling.sql`

```bash
python practice/exercise.py check m11/what-stopped-selling ../what-stopped-selling
```

**Aulas:** [Consultas para perguntas reais](../modules/m03/queries-for-real-questions/README.pt-BR.md), [Saldo e histórico](../modules/m03/balance-and-history/README.pt-BR.md)

## 3. A prateleira com limite

**Junior** · **Dificuldade:** intermediária · 25 minutos

A revisão de segurança da 1.0 deixou um item aberto: depois de muitas compras grandes, um saldo não cabe mais na coluna, e o serviço responde 500. A equipe decidiu que um saldo guarda até 2000000000 unidades. Uma pessoa da equipe começou o trabalho, com uma recusa nova chamada `TooManyUnits`, e o limite ainda não segura ninguém. Termine.

- Tudo o que deixaria um saldo acima do limite é recusado: uma compra, uma correção ou o destino de uma transferência.
- A recusa tem o status 409, o tipo `/problems/too-many-units` e um campo `limit` com o número 2000000000.
- Uma operação recusada não muda nada, em nenhum dos lados de uma transferência.
- O último lugar pode ser usado, e um depósito cheio ainda pode vender.

```bash
python practice/exercise.py start m11/the-shelf-with-a-limit ../the-shelf-with-a-limit
```

**Arquivos que mudam:** `app/errors.py`, `app/rules.py`

```bash
python practice/exercise.py check m11/the-shelf-with-a-limit ../the-shelf-with-a-limit
```

**Aulas:** [Regras de negócio em um só lugar](../modules/m04/business-rules-in-one-place/README.pt-BR.md), [Um só formato de erro](../modules/m02/one-error-format/README.pt-BR.md), [Limitar o que entra](../modules/m05/limiting-input/README.pt-BR.md)

## 4. Testes que não percebem nada

**Junior** · **Dificuldade:** intermediária · 30 minutos

Uma pessoa orgulhosa de uma suíte verde escreveu quatro testes sobre transferências. Todos passam. Eles também passam quando o serviço perde uma lâmpada no caminho. Conserte os testes, e não mude o serviço, que está certo.

Os seus testes precisam passar com o serviço como ele está, e pelo menos um deles precisa falhar quando uma destas promessas é quebrada:

- O que sai de um depósito é exatamente o que entra no outro.
- `origin_balance` e `destination_balance` dizem o saldo do depósito certo.
- O histórico recebe duas linhas com o motivo `transfer`, uma para cada depósito.
- Uma transferência de um depósito para ele mesmo é recusada com 422.

O verificador planta um defeito por vez em uma cópia, executa o seu arquivo e diz quais defeitos os seus testes não percebem.

```bash
python practice/exercise.py start m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Arquivos que mudam:** `tests/test_transfers.py`

```bash
python practice/exercise.py check m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Aulas:** [Avaliar a suíte](../modules/m06/judging-the-suite/README.pt-BR.md), [Um plano de testes por risco](../modules/m06/a-test-plan-by-risk/README.pt-BR.md), [Transferências e transações](../modules/m04/transfers-and-transactions/README.pt-BR.md)

## 5. O histórico de um depósito

**Mid-level** · **Dificuldade:** intermediária · 30 minutos

`GET /products/{sku}/movements` recebeu um parâmetro opcional, `warehouse`. Funciona na máquina de quem o escreveu. Na loja, a tela do Norte abre vazia, embora o Norte tenha vendido lâmpadas na semana passada, e um botão "próxima página" espera embaixo da página vazia. Conserte a lista.

- Com `warehouse`, cada página traz só movimentações daquele depósito, da mais nova para a mais antiga. Cada página vem cheia até a última, e `next` é `null` na última.
- Um cliente que segue `next` com o mesmo `warehouse` lê cada movimentação uma vez.
- Um depósito que existe e não tem movimentação dá uma lista vazia. Um código que não existe é um 404.
- Um código com formato errado, como `north`, é um 422, como nas outras operações.
- Sem o parâmetro, nada muda.
- `contract.json` promete o parâmetro novo. Quando o código estiver pronto, salve a promessa com `python tools/contract.py save`.

```bash
python practice/exercise.py start m11/the-history-of-one-warehouse ../the-history-of-one-warehouse
```

**Arquivos que mudam:** `app/catalog.py`, `app/routes.py`, `contract.json`

```bash
python practice/exercise.py check m11/the-history-of-one-warehouse ../the-history-of-one-warehouse
```

**Aulas:** [Listas e relatórios](../modules/m04/lists-and-reports/README.pt-BR.md), [Contrato e compatibilidade](../modules/m02/contract-and-compatibility/README.pt-BR.md), [Testar o contrato](../modules/m06/testing-the-contract/README.pt-BR.md)

## 6. A senha esquecida

**Mid-level** · **Dificuldade:** intermediária · 30 minutos

Ana esqueceu a senha, e na 1.0 uma conta assim não pode ser recuperada. O comando `python -m app.users password ana` agora existe: ele lê a senha nova como o `add` faz e chama `change_password(engine, username, password)`. Funcionou na primeira tentativa, e alguém quer entregar hoje. Revise a função como se alguém tivesse roubado a senha antiga de Ana, e conserte.

- Depois da mudança, a senha nova abre e a antiga não.
- Todo token que essa pessoa já tinha deixa de funcionar. As outras pessoas não percebem nada.
- Uma senha com menos de 12 caracteres e um nome que não existe são recusados como o `add` recusa, com `SystemExit`, e nada muda.
- A senha de uma pessoa desativada pode mudar, e a pessoa continua desativada.

```bash
python practice/exercise.py start m11/the-forgotten-password ../the-forgotten-password
```

**Arquivos que mudam:** `app/users.py`

```bash
python practice/exercise.py check m11/the-forgotten-password ../the-forgotten-password
```

**Aulas:** [Acrescentar login ao serviço](../modules/m05/adding-login/README.pt-BR.md), [Segredos do serviço](../modules/m05/secrets-of-the-service/README.pt-BR.md), [Fechar a versão 1.0.0](../modules/m08/closing-version-one/README.pt-BR.md)

## 7. A segunda entrega

**Mid-level** · **Dificuldade:** intermediária · 35 minutos

Um caixa manda "entregar", a conexão cai, e o caixa manda "entregar" de novo. Na 1.0 a segunda resposta é 409, e quem vende acha que alguma coisa deu errado. A equipe quer que uma repetição dê a mesma resposta boa, para liberar e para entregar. Alguém mudou `close_reservation`, e agora a resposta é boa e o estoque não: as lâmpadas saem duas vezes. Conserte a função.

- A mesma ação em uma reserva que já está naquele estado responde 200, com o mesmo corpo da primeira vez.
- O estoque muda uma vez, o histórico recebe uma linha, e a reserva guarda a pessoa que realmente a fechou.
- A outra ação continua recusada com 409 e o `state`: o que foi liberado não pode ser entregue.
- Tudo isso também vale quando duas requisições chegam juntas.

Dois testes antigos da suíte, sobre uma reserva que fecha uma vez e sobre vinte entregas, ainda pedem 409 em uma repetição. Eles descrevem a decisão antiga, então é certo que falhem.

```bash
python practice/exercise.py start m11/the-second-delivery ../the-second-delivery
```

**Arquivos que mudam:** `app/stock.py`

```bash
python practice/exercise.py check m11/the-second-delivery ../the-second-delivery
```

**Aulas:** [Reservas](../modules/m04/reservations/README.pt-BR.md), [Repetição segura](../modules/m04/safe-retries/README.pt-BR.md), [Pedidos simultâneos](../modules/m04/simultaneous-requests/README.pt-BR.md), [Testar pedidos simultâneos](../modules/m06/testing-simultaneous-requests/README.pt-BR.md)

## 8. Contando a prateleira

**Mid-level** · **Dificuldade:** intermediária · 40 minutos

Uma vez por mês Marina conta as prateleiras. Ela olha a tela, vai até a prateleira, conta, volta e digita o que encontrou. No mês passado uma venda aconteceu enquanto ela contava, e a contagem apagou a venda. A função é `record_count(engine, person, sku, warehouse, counted, seen)`, em que `seen` é o saldo que estava na tela quando ela começou. Conserte a função, e crie a recusa `BalanceChanged` ao lado das outras. A rota vem depois, em outra issue.

- Quando o saldo ainda é `seen`, a diferença vira uma movimentação `correction`, com quem a fez. A função devolve `sku`, `warehouse`, `change` e `balance`.
- Quando o saldo não é mais `seen`, ela levanta `BalanceChanged`, cujo `extra` leva só `balance`, com o número de agora. Nada muda. Isso também vale para uma venda que termina enquanto a contagem espera por ela.
- Quando a contagem é igual ao saldo, `change` é 0 e nada é registrado.
- Uma prateleira que nunca teve o produto pode ser contada, com `seen` igual a 0.
- Como em qualquer correção, só um gerente pode fazer isso, e unidades reservadas não podem desaparecer: a recusa é `NotEnoughUnits`.
- Uma contagem negativa é um `InvalidRequest` sobre o campo `counted`.

```bash
python practice/exercise.py start m11/counting-the-shelf ../counting-the-shelf
```

**Arquivos que mudam:** `app/rules.py`, `app/stock.py`

```bash
python practice/exercise.py check m11/counting-the-shelf ../counting-the-shelf
```

**Aulas:** [Pedidos simultâneos](../modules/m04/simultaneous-requests/README.pt-BR.md), [Regras de negócio em um só lugar](../modules/m04/business-rules-in-one-place/README.pt-BR.md), [Saldo e histórico](../modules/m03/balance-and-history/README.pt-BR.md), [Permissão em cada operação](../modules/m05/permission-on-each-operation/README.pt-BR.md)

## 9. Um pedido com muitas linhas

**Senior** · **Dificuldade:** avançada · 40 minutos

Um cliente compra lâmpadas, cabos e interruptores em um pedido só. Hoje a função `sell_order(engine, person, warehouse, lines, key=None)` vende linha por linha, e um pedido parou no meio: as lâmpadas saíram, e os cabos foram recusados. Cada linha é um dicionário com `sku` e `quantity`. Escreva a função de novo, usando o que o módulo já tem. A rota vem depois.

- Todas as linhas são vendidas, ou nenhuma. A recusa de uma linha é a recusa do pedido, com as mesmas exceções de uma venda.
- Linhas com o mesmo produto são uma venda, com uma movimentação para a soma.
- A resposta tem `warehouse` e `lines`. Cada item tem `sku`, `quantity` e `balance`, e os itens vêm na ordem do `sku`.
- `key` funciona como nas outras operações. Os mesmos produtos e quantidades em outra ordem de linhas são a mesma requisição.
- Um pedido sem linhas é um `InvalidRequest` sobre o campo `lines`, e cada linha precisa de pelo menos 1 unidade.
- As linhas do banco são travadas na ordem do `sku`, seja qual for a ordem da requisição, para que dois pedidos nunca esperem um pelo outro.

```bash
python practice/exercise.py start m11/an-order-with-many-lines ../an-order-with-many-lines
```

**Arquivos que mudam:** `app/stock.py`

```bash
python practice/exercise.py check m11/an-order-with-many-lines ../an-order-with-many-lines
```

**Aulas:** [Transferências e transações](../modules/m04/transfers-and-transactions/README.pt-BR.md), [Repetição segura](../modules/m04/safe-retries/README.pt-BR.md), [Pedidos simultâneos](../modules/m04/simultaneous-requests/README.pt-BR.md)

## 10. Produtos sem nome

**Senior** · **Dificuldade:** avançada · 40 minutos

Alguns produtos imprimem uma etiqueta sem nome: o nome está vazio ou tem só espaços. A equipe quer que o banco os recuse daqui em diante, com uma restrição chamada `products_name_has_text`. A migração 0005 está escrita, e passa em um banco vazio. Em uma cópia do real, ela perdeu produtos e mudou nomes que estavam certos. Conserte a migração, e feche a porta por onde esses nomes entram.

- Nenhum produto desaparece, com ou sem histórico.
- Um produto cujo nome está vazio ou tem só espaços recebe o próprio `sku` como nome.
- Todos os outros nomes ficam exatamente como alguém os escreveu, também com espaços nas pontas.
- Depois da migração, o banco recusa um nome vazio e um nome feito só de espaços.
- Voltar para a 0004 tira a regra e não muda nenhum nome.
- `POST /products` responde 422 para um nome assim e aponta o campo `name`. Um produto com um nome normal entra como antes.

```bash
python practice/exercise.py start m11/products-without-a-name ../products-without-a-name
```

**Arquivos que mudam:** `app/schemas.py`, `migrations/versions/0005_products_have_a_name.py`

```bash
python practice/exercise.py check m11/products-without-a-name ../products-without-a-name
```

**Aulas:** [Testar migrações](../modules/m06/testing-migrations/README.pt-BR.md), [Regras no banco](../modules/m03/rules-in-the-database/README.pt-BR.md), [Quando migrar](../modules/m07/when-to-migrate/README.pt-BR.md), [Limitar o que entra](../modules/m05/limiting-input/README.pt-BR.md)

## 11. Esperar com um limite

**Senior** · **Dificuldade:** avançada · 45 minutos

Alguém abriu uma transação à mão, travou um saldo e foi almoçar. Toda venda daquele produto ficou esperando, cada uma com uma conexão, até nada mais responder. A equipe quer um limite para o tempo que uma requisição espera por uma trava, na configuração `STOCKHOUSE_LOCK_SECONDS`. O código existe, e não sobrevive a um dia normal: o limite some depois da primeira requisição recusada, um valor estranho é aceito, e uma migração desistiu enquanto esperava a vez dela. Conserte as configurações e `build_engine(url, lock_seconds=None)`.

- `Settings` tem o campo `lock_seconds`. O valor é um número inteiro de 1 a 60, e é 5 quando a variável falta.
- Qualquer outro valor, também um texto vazio, para o serviço na partida com um `RuntimeError` que cita a variável.
- Uma requisição que espera mais do que o limite responde 503, com o tipo `/problems/unavailable`, e não muda nada.
- O limite vale em toda transação, também depois de uma que foi desfeita.
- O endereço pode já ter `options`, como o dos testes tem. Elas continuam funcionando.
- `build_engine(url)`, que as migrações usam, não tem limite próprio.

```bash
python practice/exercise.py start m11/waiting-with-a-limit ../waiting-with-a-limit
```

**Arquivos que mudam:** `app/database.py`, `app/settings.py`

```bash
python practice/exercise.py check m11/waiting-with-a-limit ../waiting-with-a-limit
```

**Aulas:** [Configuração por ambiente](../modules/m07/configuration-per-environment/README.pt-BR.md), [Pedidos simultâneos](../modules/m04/simultaneous-requests/README.pt-BR.md), [Quando migrar](../modules/m07/when-to-migrate/README.pt-BR.md), [Diagnosticar uma falha](../modules/m08/diagnosing-a-failure/README.pt-BR.md)

## 12. Causas no log

**Senior** · **Dificuldade:** avançada · 40 minutos

Depois de uma manhã ruim, o log tem milhares de linhas, e Marina pergunta quantas pessoas foram paradas e por quê. `causes(lines)` recebe as linhas do log e devolve um dicionário para cada causa. Funciona com uma requisição por vez. Com o arquivo da manhã real ela para, e quando não para, culpa a causa errada. Conserte.

- Uma falha é uma linha `request` com status de 500 em diante. Uma recusa não é uma falha.
- A causa vem da linha com o mesmo número em `request`: para `defect`, o texto `KeyError at routes.py:98` junta `error` e `where`; para `database unavailable`, é o `reason`. Quando não existe uma linha assim, a causa é `status 503`, com o status real.
- Cada dicionário tem `cause`, `requests`, `people` (quantos valores diferentes de `user`), `routes` (em ordem, cada uma uma vez), `first` e `last` (o `time` mais antigo e o mais novo dessas requisições).
- A causa com mais requisições vem primeiro, e o `first` mais antigo decide um empate.
- O arquivo junta a saída de várias cópias, então as requisições estão misturadas e as linhas podem estar em qualquer ordem. Linhas que o serviço não escreveu são ignoradas.

```bash
python practice/exercise.py start m11/causes-in-the-log ../causes-in-the-log
```

**Arquivos que mudam:** `tools/causes.py`

```bash
python practice/exercise.py check m11/causes-in-the-log ../causes-in-the-log
```

**Aulas:** [Logs que respondem perguntas](../modules/m08/logs-that-answer-questions/README.pt-BR.md), [Diagnosticar uma falha](../modules/m08/diagnosing-a-failure/README.pt-BR.md)

---

[Guia](../docs/localized/README.pt-BR.md) · [Respostas](../challenges/answers/README.pt-BR.md)
