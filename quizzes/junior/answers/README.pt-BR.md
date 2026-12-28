# Quiz Junior: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Questão 1

**Resposta:** C. O caminhão saiu sem a lista na sexta.

Um fato é algo que aconteceu e que alguém poderia mostrar a você: um caminhão, em um dia, sem a lista. A impressora é a solução que Marina imaginou, então é um desejo, e uma lista no celular talvez também sirva. "Costuma" transforma um caso em um hábito que ninguém mencionou, então é uma boa pergunta para Marina. O dever do serviço de imprimir é uma conclusão sua, a dois passos do que foi dito.

**Aulas:** [O cliente e o pedido](../../../modules/m00/the-client-and-the-request/README.pt-BR.md), [Fazer as perguntas certas](../../../modules/m01/asking-the-right-questions/README.pt-BR.md)

## Questão 2

**Resposta:** `3`

As duas junções dão 6 linhas, uma para cada produto em cada depósito, e `count(*)` conta todas. `count(b.quantity)` conta só as linhas em que essa coluna tem um valor. Os três pares sem linha em `balances` trazem `NULL` e ficam de fora. O 0 das lâmpadas no Sul é um valor como qualquer outro, então conta: "zero unidades" e "nenhuma linha" são dois fatos diferentes.

**Aulas:** [Consultas para perguntas reais](../../../modules/m03/queries-for-real-questions/README.pt-BR.md)

## Questão 3

**Resposta:** A. `POST /counts`, que responde 201 com a nova contagem

Cada contagem é uma coisa nova que permanece, então o cliente pede ao servidor que crie uma e recebe 201. Um `PUT` em um só endereço substitui o que está lá, e a contagem do mês passado desapareceria. Um `GET` não deve mudar nada: um navegador ou uma ferramenta pode repetir a requisição sem perguntar a ninguém. O nome com o verbo dentro repete o que o método já diz, e "ok" não conta ao cliente qual contagem foi criada.

**Aulas:** [Recursos e operações](../../../modules/m02/resources-and-operations/README.pt-BR.md)

## Questão 4

**Resposta:** Falso

A linha entra. A comparação de `NULL` com 0 não é verdadeira nem falsa: é desconhecida, e um `CHECK` só recusa o que é falso. Por isso `quantity` no Stockhouse tem duas proteções. `NOT NULL` recusa o número que falta, e o `CHECK` recusa o número negativo. Nenhuma faz o trabalho da outra.

**Aulas:** [Regras no banco](../../../modules/m03/rules-in-the-database/README.pt-BR.md)

## Questão 5

**Resposta:** D. O comando recebe uma resposta de HTTP, quando só precisa saber o que está faltando.

A função sabe que falta um produto. O número 404 é o jeito de o HTTP dizer isso, e um comando não tem HTTP. Com `NotFound` de `app/rules.py`, cada um que chama decide como dizer: `app/errors.py` transforma em 404, e o comando mostra uma frase. A importação funcionaria fora de um servidor, qualquer exceção desfaz a transação, e o tempo de mais uma camada não se percebe.

**Aulas:** [Camadas e dependências](../../../modules/m02/layers-and-dependencies/README.pt-BR.md), [Regras de negócio em um só lugar](../../../modules/m04/business-rules-in-one-place/README.pt-BR.md)

## Questão 6

**Resposta:** `4`

Cada volta do laço abre a sua própria transação. A primeira termina bem, então `PLUG-3` fica. Na segunda, a linha já tinha sido inserida, e a exceção atravessa `transaction` antes da confirmação, então só essa linha desaparece. A resposta 3 precisaria de uma só transação em volta do laço inteiro. A resposta 5 significaria que capturar a exceção do lado de fora também salva o que ela desfez.

**Aulas:** [Registrar movimentações](../../../modules/m04/recording-movements/README.pt-BR.md), [Transferências e transações](../../../modules/m04/transfers-and-transactions/README.pt-BR.md)

## Questão 7

**Resposta:** B. O par `warehouse_id` e `weekday`

Uma linha é "um depósito em um dia da semana", então o par é o que a torna diferente de todas as outras. Só com `warehouse_id`, o Norte teria uma única linha para a semana inteira. Um `id` é sempre novo, então duas segundas-feiras do Norte entrariam com dois números. Com `opens_at` na chave, 8:00 e 9:00 na mesma segunda são duas chaves diferentes, que é exatamente o erro a evitar.

**Aulas:** [Do domínio às tabelas](../../../modules/m03/from-domain-to-tables/README.pt-BR.md)

## Questão 8

**Resposta:** B. A hora, a rota, o status e o número da requisição

A hora, a rota, o status e o número são escritos pelo serviço, então ninguém consegue colocar um segredo neles, e bastam para contar as recusas. O campo `username` parece inofensivo, mas com pressa as pessoas digitam a senha no campo errado. Quatro letras tornam uma senha muito mais fácil de adivinhar. O nível `debug` só decide quando a linha é escrita: no dia em que alguém o ligar, entram todas as senhas.

**Aulas:** [Segredos do serviço](../../../modules/m05/secrets-of-the-service/README.pt-BR.md), [Logs que respondem perguntas](../../../modules/m08/logs-that-answer-questions/README.pt-BR.md)

## Questão 9

**Resposta:** D. 40, aceito, e 41, recusado

O último valor aceito e o primeiro recusado ficam dos dois lados do limite. Com `< 40`, o 40 é recusado e o teste falha. Com o limite 41, o 41 é aceito e o teste falha. O par 39 e 40 nunca olha para as recusas, e 41 e 42 nunca olham para o que deve ser aceito, então cada um deixa passar um erro. Com 1 e 100, os dois erros passam, porque os dois números estão longe do limite.

**Aulas:** [Testar as regras](../../../modules/m06/testing-the-rules/README.pt-BR.md), [Critérios de aceite](../../../modules/m01/acceptance-criteria/README.pt-BR.md)

## Questão 10

**Resposta:** `5e0b7c93d1f2486a`

Três fatos da reclamação precisam se encontrar em uma linha: a pessoa 2, a rota da entrega e uma falha do serviço, que é um status que começa com 5. A primeira linha tem a pessoa e a rota certas, mas 409 é uma recusa: o serviço funcionou e disse não. O outro 500 é da pessoa 3. Com o número na mão, a linha `defect` com o mesmo número diz qual foi o erro.

**Aulas:** [Logs que respondem perguntas](../../../modules/m08/logs-that-answer-questions/README.pt-BR.md)

## Questão 11

**Resposta:** A. A imagem está certa: ela tem só o que o serviço precisa para rodar.

A imagem instala `runtime.txt`, e as ferramentas dos testes ficam em `dev.txt`. A pasta `tests` também não é copiada. Nada está quebrado: os testes rodam fora da imagem, com os pacotes de `dev.txt`. Construir de novo dá o mesmo conteúdo. O usuário sem root lê os pacotes do serviço sem problema, já que o próprio serviço roda. E incluir `pytest` em `runtime.txt` mandaria para a loja uma ferramenta que ninguém usa lá e que alguém precisa atualizar.

**Aulas:** [Uma imagem para o Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.pt-BR.md)

## Questão 12

**Resposta:** C. "Quem vende vê as reservas abertas de um produto, com a referência de cada uma."

Para provar que ele não foi cumprido, você mostraria uma reserva aberta do produto que falta na lista, ou uma linha sem a referência. Para "simples", "o que importa", "completa" e "prática", cada pessoa que lê tem uma resposta diferente, então a discussão só espera o dia da entrega. O índice é parte de uma solução, e "o mais rápido possível" não tem um número que possa falhar.

**Aulas:** [Escrever requisitos](../../../modules/m01/requirements/README.pt-BR.md), [Issues e marcos](../../../modules/m01/issues-and-milestones/README.pt-BR.md)

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../quizzes/junior/README.pt-BR.md)
