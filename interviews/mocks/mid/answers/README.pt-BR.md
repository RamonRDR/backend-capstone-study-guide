# Simulado de entrevista Mid-level: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Uma decisão e o seu preço

"Eu guardo cada saldo em uma tabela, ao lado do histórico que o explica. É o mesmo fato em dois lugares, então muita gente discordaria.

As opções eram só o número, só o histórico, ou os dois. Só o número é simples, mas a gerente queria saber por que um número é o que é. Só o histórico não consegue se contradizer, mas cada venda somaria uma lista que sempre cresce, e não haveria uma única linha para travar quando duas pessoas vendem ao mesmo tempo.

Escolhi os dois, mudados em uma só transação e por uma só função. O preço é que eles podem discordar se alguém escrever nas tabelas à mão, então há uma consulta que procura diferenças, e ela roda depois dos testes.

Eu mudaria se a trava no saldo virasse uma fila que as pessoas percebem, por exemplo com um produto muito procurado. Aí eu mediria primeiro, e olharia para uma atualização mais curta ou para dividir o saldo. Escrevi isso em um registro de decisão, então quem vier depois pode discordar das razões e não só do código."

**Rubrica**

- Escolhe uma decisão que tem uma alternativa real
- Dá às opções recusadas as suas vantagens reais
- Liga a razão a uma necessidade do cliente, não a um gosto
- Cita o preço que se paga hoje
- Diz qual evidência reabriria a decisão

## Etapa 2: Uma funcionalidade no meio da entrega

"Eu não responderia 'sim, é pequeno' nem 'não, está tarde'. Eu perguntaria: 'o que você vai fazer com esse número nesse dia?' Se for para pagar comissão, um número errado é grave. Se for curiosidade, pode esperar. Depois: 'quem pode ver?', porque alguém pode não gostar que os outros vejam o seu número.

Suponha que seja para a comissão, uma vez por mês. Eu diria: 'Entendo por que você precisa. Neste primeiro mês, posso mandar os números do banco no dia, conferidos à mão. A página no sistema viria duas semanas depois das transferências. Se você preferir a página no mesmo dia, as transferências saem, e as lojas continuam se ligando. O que dói mais?'

Depois da ligação, eu escreveria a resposta e mandaria, porque uma decisão por telefone muda na memória dos dois lados. Eu abriria uma issue com um exemplo, colocaria no plano e manteria o plano antigo legível. A equipe também precisa saber no mesmo dia.

Eu não prometeria trabalhar à noite em silêncio. Se a estimativa das transferências já estava em risco, esta é a hora de dizer, e não dois dias antes da data."

**Rubrica**

- Pergunta para que serve o número antes de falar de tamanho
- Oferece um jeito pequeno de atender à data sem a funcionalidade inteira
- Mostra o que sai se isso entrar, e deixa o cliente escolher
- Deixa os testes e a qualidade fora da negociação
- Registra a decisão por escrito e avisa a equipe

## Etapa 3: Revise uma mudança

"O ponto mais grave é o `delete`. O histórico é como este serviço explica um número, e a venda foi mesmo registrada. Depois de desfazer, ninguém sabe que ela existiu nem quem a removeu. Eu acrescentaria uma movimentação com a mudança oposta, a pessoa que fez e o número da movimentação que ela desfaz.

Segundo, dois cliques. As duas requisições leem a movimentação, as duas mudam o saldo, e o segundo `delete` não encontra nada e não reclama. Dez lâmpadas voltam duas vezes, e aparecem 35 onde havia 25. Uma restrição de unicidade na coluna que diz o que foi desfeito deixaria só uma passar.

Terceiro, quem pode fazer, e o quê. Qualquer pessoa que vende consegue desfazer uma correção da gerência, então a regra das correções ganha uma porta dos fundos. Desfazer um lado de uma transferência quebra o outro lado. E desfazer uma compra retira unidades sem perguntar se foram vendidas ou separadas. Se foram vendidas, o `CHECK` recusa e o cliente vê 500. Se foram separadas, passa em silêncio.

Coisas menores: um número que não existe dá 500 e não 404, e a lógica está na rota, enquanto `change_balance` já tem a trava e a regra.

Eu começaria a revisão dizendo que a necessidade está certa e que o saldo muda em um só comando, o que é bom. E faria uma pergunta a Marina: até quando alguém pode desfazer?"

**Rubrica**

- Coloca o histórico perdido em primeiro, ou dá uma boa razão para outra ordem
- Descobre que duas requisições devolvem as unidades duas vezes
- Encontra a porta aberta: correções, transferências ou compras que não se desfazem como uma venda
- Propõe um desenho que usa o que o projeto já tem
- Separa o que bloqueia a mudança do que é detalhe, com respeito por quem escreveu

## Etapa 4: Prove com um teste

"Iniciar duas threads e torcer não basta, porque uma pode terminar antes de a outra começar, e o teste passaria sem a restrição. Então o próprio teste faz o papel da primeira requisição.

Eu registro uma venda de 10. Depois o teste abre a própria conexão com o PostgreSQL, começa uma transação, trava o saldo e insere a movimentação oposta, sem confirmar. Agora envio o pedido de desfazer pela API em outra thread. Ele precisa parar, porque a primeira segura o que ele precisa. Pergunto ao PostgreSQL, com `pg_blocking_pids`, até ele dizer que alguém espera pela minha conexão, com um limite de alguns segundos para o teste falhar e não ficar preso. Então atualizo o saldo e confirmo.

A API continua, descobre que a venda já foi desfeita e responde 409. Eu confiro o estado, não só o status: o saldo voltou a 25, há exatamente uma movimentação oposta, e o histórico ainda explica o saldo.

Por fim, tiro a restrição por um momento e rodo o teste. Se ele ainda passar, não prova nada. Eu não usaria um mock do banco, porque a trava e a restrição são exatamente o que quero ver."

**Rubrica**

- Explica por que duas threads sozinhas dependem da sorte
- Faz o teste segurar algo e espera por um fato, não por um tempo
- Confere o saldo e o histórico, não só o status
- Vê o teste falhar sem a proteção

## Etapa 5: Uma reclamação com um número

"O log diz o quê e onde, e não por quê. Uma reserva foi enviada pelo usuário 2, e o banco recusou uma escrita com um `IntegrityError`: alguma restrição disse não, e o código não esperava. A linha 94 de `stock.py` me diz qual foi o `INSERT`. O serviço e o banco funcionam, porque outras reservas passam, então não reinicio nada.

O log não tem os valores, de propósito. Então peço à pessoa o produto, o depósito, a quantidade e a referência. Depois listo as restrições da tabela `reservations` no banco real e comparo com as migrações. Se houver uma que o código não conhece, alguém a criou à mão ou uma migração mais nova criou.

Com os valores, repito a requisição no meu ambiente, com as mesmas restrições, até ver o mesmo erro. Então vem um teste que falha, e a decisão: ou a regra está certa e o serviço precisa responder 409 com um motivo, ou a regra está errada e sai do banco em uma migração. Essa é uma pergunta para o cliente, não para mim.

À pessoa eu digo hoje: 'nada foi reservado, e nada se perdeu. Por favor, anote esta no papel, e me mande o produto e o número do pedido. Até as quatro eu conto o que descobri.' E faço isso às quatro, mesmo sem a resposta."

**Rubrica**

- Lê nas linhas o que se sabe: pessoa, rota, tipo de erro, lugar
- Diz o que falta no log e pede à pessoa
- Compara as restrições do banco real com as do código
- Repete a falha e escreve um teste antes do reparo
- Dá à pessoa um jeito de trabalhar hoje e uma hora para a próxima notícia

**Aulas:** [Registros de decisões](../../../../modules/m02/decision-records/README.pt-BR.md), [Estimar e replanejar](../../../../modules/m01/estimating-and-replanning/README.pt-BR.md), [Escopo e o que fica fora](../../../../modules/m01/scope-and-non-goals/README.pt-BR.md), [Saldo e histórico](../../../../modules/m03/balance-and-history/README.pt-BR.md), [Permissão em cada operação](../../../../modules/m05/permission-on-each-operation/README.pt-BR.md), [Testar pedidos simultâneos](../../../../modules/m06/testing-simultaneous-requests/README.pt-BR.md), [Diagnosticar uma falha](../../../../modules/m08/diagnosing-a-failure/README.pt-BR.md)

---

[Guia](../../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../../interviews/mocks/mid/README.pt-BR.md)
