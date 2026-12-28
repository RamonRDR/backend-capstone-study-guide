# Quiz Mid-level: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Questão 1

**Resposta:** `0`

O `LEFT JOIN` mantém as 7 movimentações, com `username` vazio. Depois o `WHERE` compara esse `NULL` com um nome, o resultado é desconhecido, e uma linha só entra quando a condição é verdadeira. O relatório diz que não existe nada, e nenhum erro avisa ninguém. Se as desconhecidas devem contar, escreva `u.username IS DISTINCT FROM 'marina'`, que dá 7. Antes disso, pergunte se "ninguém sabe quem foi" é o mesmo que "não foi marina" para quem lê o relatório.

**Aulas:** [Consultas para perguntas reais](../../../modules/m03/queries-for-real-questions/README.pt-BR.md), [Registrar quem fez](../../../modules/m05/who-did-it/README.pt-BR.md)

## Questão 2

**Resposta:** D. Uma venda leva unidades que alguém separou enquanto ela esperava pela trava do saldo.

A venda conta as reservas, para na trava, e enquanto isso alguém separa 20 lâmpadas e confirma. A venda continua com o saldo novo e a contagem velha. No nível padrão, cada comando vê o que estava confirmado quando ele começou, então estar em uma transação não congela as duas leituras. O saldo em si continua seguro, porque é lido com a trava, então duas vendas nunca usam o mesmo número. E não há deadlock com uma só trava para cada venda. A regra: primeiro trave, depois leia tudo o que a decisão usa.

**Aulas:** [Pedidos simultâneos](../../../modules/m04/simultaneous-requests/README.pt-BR.md)

## Questão 3

**Resposta:** Verdadeiro

No PostgreSQL, `CREATE TABLE` pertence à transação como qualquer `INSERT`, e `env.py` roda as migrações dentro de uma só transação, junto com o número da versão. Tudo entra ou nada entra, então você corrige o arquivo e roda de novo. Nem todo banco faz isso, e alguns comandos do PostgreSQL, como `CREATE INDEX CONCURRENTLY`, se recusam a rodar dentro de uma transação. Uma migração que os usa precisa de um plano próprio para uma falha no meio.

**Aulas:** [Quando migrar](../../../modules/m07/when-to-migrate/README.pt-BR.md), [Testar migrações](../../../modules/m06/testing-migrations/README.pt-BR.md)

## Questão 4

**Resposta:** B. 422, porque a chave pertence a uma requisição que outra pessoa fez.

A tabela tem uma linha para cada chave, seja quem for que a enviou, e o serviço compara a requisição guardada com a nova. A pessoa faz parte dela, então as duas são diferentes e a resposta é `key-reused`. Dar a resposta de ana a marina esconderia uma segunda venda, ou mostraria a alguém um resultado que é de outra pessoa. Chaves separadas para cada pessoa seriam um desenho possível, mas aí a pessoa teria de fazer parte da chave primária. O 409 é para o estado do estoque, e aqui o serviço recusa antes de olhar para o estoque.

**Aulas:** [Repetição segura](../../../modules/m04/safe-retries/README.pt-BR.md), [Registrar quem fez](../../../modules/m05/who-did-it/README.pt-BR.md)

## Questão 5

**Resposta:** C. Em uma regra que recebe a pessoa e o autor lido junto com a reserva.

A resposta depende de uma linha: quem criou esta reserva. Então a função lê a reserva com a trava e com `created_by`, e uma regra sem HTTP decide com as duas pessoas e o papel. A declaração da rota roda antes que alguém leia a linha, então só pode decidir o que depende apenas do papel. Um nome no corpo é o que o cliente diz sobre si mesmo, e qualquer um pode escrever outro. Um botão escondido é uma gentileza da tela, e a requisição pode ser enviada sem ele.

**Aulas:** [Permissão em cada operação](../../../modules/m05/permission-on-each-operation/README.pt-BR.md), [Quem pode fazer o quê](../../../modules/m05/who-may-do-what/README.pt-BR.md)

## Questão 6

**Resposta:** A. Na resposta de uma venda, `balance` pode ser `null` durante uma contagem.

O que entra e o que sai seguem regras opostas. O serviço pode aceitar mais do que antes, porque o programa antigo continua enviando o que sempre enviou. Ele não pode responder com algo novo em um campo que já existia: um programa que subtrai de `balance` recebe `null` no dia da contagem e para. O `reference` mais longo e o `limit` maior só aceitam mais, e o programa ignora o novo cabeçalho.

**Aulas:** [Contrato e compatibilidade](../../../modules/m02/contract-and-compatibility/README.pt-BR.md), [Testar o contrato](../../../modules/m06/testing-the-contract/README.pt-BR.md)

## Questão 7

**Resposta:** D. Fazer `0006` vir depois de `0005`, e testar as duas juntas com dados antigos.

O Alembic segue `down_revision` e não o tamanho do número, então hoje o histórico tem duas pontas. Como ninguém as rodou, mudar o `down_revision` de `0006` para `"0005"` volta a dar uma só linha, e o teste mostra se uma atrapalha a outra. Com `upgrade 0006`, a migração `0005` nunca rodaria, e ninguém perceberia até faltar uma coluna. Voltar não remove a segunda ponta, e rodar o pipeline de novo também não. Cada branch estava certo sozinho: só uma conferência no resultado do merge enxerga isso.

**Aulas:** [O pipeline do projeto](../../../modules/m07/the-project-pipeline/README.pt-BR.md), [Quando migrar](../../../modules/m07/when-to-migrate/README.pt-BR.md)

## Questão 8

**Resposta:** B. `WHERE product_id = 7 AND id < 90000 ORDER BY id DESC LIMIT 51`

Dentro do índice, as linhas do produto 7 estão juntas e já na ordem de `id`. O PostgreSQL entra em um ponto, anda para trás e para depois de 51 linhas, sem ordenar. A data e o depósito não estão no índice, então as duas condições que os usam leem a tabela inteira, mesmo com `LIMIT`, porque primeiro é preciso conhecer a ordem. Em `product_id + 0`, o índice tem a coluna e não o resultado da conta. O `EXPLAIN` mostrou isso aqui com dados inventados: leitura pelo índice para a primeira, e leitura sequencial para as outras três.

**Aulas:** [Índices com evidência](../../../modules/m03/indexes-with-evidence/README.pt-BR.md), [Listas e relatórios](../../../modules/m04/lists-and-reports/README.pt-BR.md)

## Questão 9

**Resposta:** `9`

Só as reservas abertas seguram unidades: 10 e 6 são 16, e 25 menos 16 deixa 9. As unidades liberadas estão livres de novo. As entregues já saíram do saldo, então subtrair de novo contaria duas vezes e daria 4. Somar todas as linhas daria 0. Uma correção segue a mesma regra de uma venda, porque unidades prometidas não estão livres, e uma pessoa precisa decidir qual cliente espera.

**Aulas:** [Reservas](../../../modules/m04/reservations/README.pt-BR.md), [Regras de negócio em um só lugar](../../../modules/m04/business-rules-in-one-place/README.pt-BR.md)

## Questão 10

**Resposta:** C. Fazer login, mover o `expires_at` da linha para o passado e esperar 401.

A regra compara um momento guardado com o agora. Você não consegue mover o agora, mas a linha é sua, então mudar o dado coloca o teste exatamente na situação que importa. Esperar mais ou menos o tempo de vida do token deixa o resultado para a velocidade da máquina. O valor `expires_in` é só o que o serviço diz: sem a condição na consulta, ele ainda seria 3600. E um relógio falso no Python não muda nada, porque a comparação acontece dentro do PostgreSQL.

**Aulas:** [Um plano de testes por risco](../../../modules/m06/a-test-plan-by-risk/README.pt-BR.md), [Acrescentar login ao serviço](../../../modules/m05/adding-login/README.pt-BR.md)

## Questão 11

**Resposta:** A. Olhar em `pg_stat_activity` quem segura as conexões e desde quando.

O PostgreSQL respondeu, então o endereço está certo: ele recusou porque todos os lugares estão ocupados. A pergunta é por quem. A visão mostra o programa, o estado e o início de cada conexão, e aqui o suspeito é um relatório que abre conexões e não as fecha. Reiniciar traz as vendas de volta por um tempo e apaga essa evidência. Um limite maior custa memória, e um programa que nunca fecha as conexões também o enche. Depois da evidência, você pode parar o relatório para ajudar a loja, e corrigi-lo com calma.

**Aulas:** [Diagnosticar uma falha](../../../modules/m08/diagnosing-a-failure/README.pt-BR.md)

## Questão 12

**Resposta:** C. Pedir a uma pessoa que conte e digite 50 produtos reais, com um relógio.

A dúvida é sobre pessoas, prateleiras e digitação, então o experimento precisa incluí-las. Se 50 produtos levam 50 minutos, 4.000 levam cerca de 67 horas de trabalho, ou 22 para cada pessoa, e o plano muda hoje. O script mede o banco, de que ninguém duvida. A tela de importação são dias de trabalho antes da primeira resposta, e talvez a decisão certa depois dela. Uma estimativa com metade a mais ainda é o mesmo palpite, só que maior. Decida antes de começar qual resultado mudaria o plano.

**Aulas:** [Riscos e incertezas](../../../modules/m01/risks-and-unknowns/README.pt-BR.md), [Estimar e replanejar](../../../modules/m01/estimating-and-replanning/README.pt-BR.md)

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../quizzes/mid/README.pt-BR.md)
