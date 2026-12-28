# Quiz Senior: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Questão 1

**Resposta:** B. Só na lista, se Marina aceitar um número velho, enquanto a venda ainda lê a linha travada.

Mostrar e decidir são usos diferentes. Uma lista já está velha quando alguém a lê, então 30 segundos podem ser um preço justo, e essa é uma pergunta para o cliente. A decisão de vender precisa do número de agora, sob a trava. Apagar a memória depois de uma venda só alcança a cópia que vendeu, e as outras três mantêm o número velho. O `CHECK` vê o saldo e não as unidades separadas, então deixaria sair lâmpadas prometidas. Antes de tudo isso, meça se é mesmo a lista que pesa no banco.

**Aulas:** [Pedidos simultâneos](../../../modules/m04/simultaneous-requests/README.pt-BR.md), [Escolher entre alternativas](../../../modules/m02/choosing-between-options/README.pt-BR.md)

## Questão 2

**Resposta:** Falso

`NOT VALID` só pula a conferência das linhas que já existem. A partir desse momento, todo `INSERT` e todo `UPDATE` precisam obedecer à regra, inclusive um `UPDATE` que toca uma linha antiga errada por outro motivo. Isso permite uma mudança em etapas: primeiro proteger o que chega, depois corrigir as linhas antigas com calma e, por fim, rodar `VALIDATE CONSTRAINT`, que lê a tabela sem parar as escritas. O aviso para a equipe é que uma linha antiga pode passar a recusar uma edição que ontem funcionava.

**Aulas:** [Mudar uma tabela em uso](../../../modules/m03/changing-a-table-in-use/README.pt-BR.md), [Regras no banco](../../../modules/m03/rules-in-the-database/README.pt-BR.md)

## Questão 3

**Resposta:** `5`

Quando a linha fica livre, o PostgreSQL lê a versão mais nova dela, confere o `WHERE` de novo e calcula com 15, não com os 25 que existiam quando o comando começou. Então nada se perde, e com 5 restantes uma terceira venda não mudaria linha nenhuma. A resposta 15 seria a atualização perdida, que acontece quando o programa lê o número, calcula do lado de fora e escreve o resultado. Essa forma curta protege um número em uma linha. Quando a decisão também precisa das reservas, uma trava antes das leituras diz o mesmo com mais liberdade.

**Aulas:** [Pedidos simultâneos](../../../modules/m04/simultaneous-requests/README.pt-BR.md), [Testar pedidos simultâneos](../../../modules/m06/testing-simultaneous-requests/README.pt-BR.md)

## Questão 4

**Resposta:** D. Manter a linha e o `id` dela, e trocar o `username` por um neutro, como `former-7`.

O histórico guarda um número, e o nome vive em um só lugar, então uma mudança o tira de todas as listas. Apagar com tudo o que aponta para a linha destrói o histórico, e os saldos perdem a explicação. Com `NULL`, ou com um só usuário para todos, o nome some, mas ninguém distingue as movimentações de duas pessoas. Lembre-se dos outros lugares: as cópias do banco ainda têm o nome antigo até serem descartadas. E se um nome neutro basta é uma pergunta para quem responde pela privacidade na empresa, não para o código.

**Aulas:** [Registrar quem fez](../../../modules/m05/who-did-it/README.pt-BR.md), [Saldo e histórico](../../../modules/m03/balance-and-history/README.pt-BR.md)

## Questão 5

**Resposta:** A. Quanto tempo as travas duram, e quais requisições esperam nesse meio-tempo.

Cinco linhas provam o que a migração faz com os dados, e não dizem nada sobre tempo. O `ALTER TABLE` que cria a coluna pega uma trava forte e, na mesma transação, ela fica até a última das 3 milhões de linhas ser escrita, então as vendas esperam. Meça em uma cópia com tamanho realista. Se demorar demais, crie a coluna em uma etapa, preencha em grupos pequenos com uma confirmação em cada um, e só então a torne obrigatória. Os valores e os tipos são o que testes pequenos enxergam bem, e um único `UPDATE` nunca fica pela metade.

**Aulas:** [Testar migrações](../../../modules/m06/testing-migrations/README.pt-BR.md), [Quando migrar](../../../modules/m07/when-to-migrate/README.pt-BR.md)

## Questão 6

**Resposta:** C. Que a imagem publicada inicia, porque ninguém nunca rodou exatamente aquela.

Os hashes provam os pacotes, e o commit prova o código. Mas a segunda construção é outro objeto: os arquivos recebem outros horários, então o digest normalmente é diferente, e um disco cheio ou uma etapa mudada naquele job só apareceria na loja. A chance é pequena, e fechar esse buraco é barato: publique a imagem que foi testada, identificada pelo digest, ou inicie exatamente a imagem que será publicada. O `release.yml` do Stockhouse faz a segunda coisa: inicia a imagem que vai publicar, antes do push.

**Aulas:** [Do commit à versão](../../../modules/m07/from-commit-to-version/README.pt-BR.md), [Uma imagem para o Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.pt-BR.md)

## Questão 7

**Resposta:** B. Escrever a mensagem em uma tabela junto com a venda, e outro processo a envia até dar certo.

A venda e a mensagem entram em uma só transação, então não existe venda sem uma mensagem à espera. Quem envia pode parar entre enviar e marcar como enviada, e aí envia de novo: o número torna a repetição inofensiva. Dentro da transação, as lâmpadas ficam travadas durante a chamada, e uma venda desfeita não consegue recolher uma mensagem que já saiu. Depois da confirmação, ou em uma thread, um processo que para no momento errado esquece a mensagem, e nada lembra que ela faltou. O preço é mais um processo, um pequeno atraso e alguém que acompanhe as mensagens que nunca saem.

**Aulas:** [Transferências e transações](../../../modules/m04/transfers-and-transactions/README.pt-BR.md), [Repetição segura](../../../modules/m04/safe-retries/README.pt-BR.md)

## Questão 8

**Resposta:** D. Contar por conta e por origem em um lugar comum, com esperas que crescem e acabam.

Uma só contagem para as três cópias é a contagem real. Olhar para a conta e para a origem enxerga tanto uma pessoa que tenta muitas senhas quanto um lugar que tenta muitos nomes, e uma espera que acaba não vira arma. Uma conta que fecha até a gerência agir pode ser fechada por qualquer um que saiba o nome `ana`. Uma memória em cada cópia dá o triplo de tentativas e esquece tudo ao reiniciar. Um login de cinco segundos castiga todo mundo, e alguns palpites juntos ocupam o processador do serviço inteiro. Um segundo fator viria depois, primeiro para a gerência.

**Aulas:** [Revisão básica de segurança](../../../modules/m05/basic-security-review/README.pt-BR.md)

## Questão 9

**Resposta:** C. Uma cópia a cada 30 minutos em outra máquina, e uma restauração já ensaiada e cronometrada.

A frase dela tem dois limites: quanto trabalho pode se perder e, por trás disso, quanto tempo a loja pode esperar. Cópias a cada 30 minutos perdem no máximo cerca de meia hora, outra máquina sobrevive à que quebrou, e o ensaio cronometrado diz quando a loja volta. Uma cópia noturna perde a manhã inteira. Uma cópia no mesmo disco quebra junto com ele, e um alerta não muda isso. O segundo servidor ajuda quando uma máquina para, mas também repete na hora um `DELETE` errado, então não substitui as cópias. Mostre a Marina o tempo medido, porque ela pode responder que é demais.

**Aulas:** [Escrever requisitos](../../../modules/m01/requirements/README.pt-BR.md), [Documentação para a próxima pessoa](../../../modules/m08/documentation-for-the-next-person/README.pt-BR.md)

## Questão 10

**Resposta:** `6`

O PostgreSQL pega o próximo número antes de descobrir o conflito, e um número que foi pego nunca volta, nem quando a transação é desfeita. As duas linhas recusadas gastaram 4 e 5. Devolver os números obrigaria cada inserção a esperar o fim da transação anterior. Então um `id` identifica uma linha e não diz mais nada: não conta os produtos, um buraco não é uma linha apagada, e ele não serve como número de uma nota fiscal que não pode ter buracos.

**Aulas:** [Do domínio às tabelas](../../../modules/m03/from-domain-to-tables/README.pt-BR.md), [A primeira fatia completa](../../../modules/m04/first-complete-slice/README.pt-BR.md)

## Questão 11

**Resposta:** B. Uma transferência recusada pode manter a metade já escrita, porque nenhuma exceção a desfaz.

No Stockhouse, uma exceção que atravessa a transação é o que desfaz tudo. Aqui ela para lá dentro, e a transação confirma. Uma transferência de 10 lâmpadas do Sul, que não tem nenhuma, para o Norte escreve primeiro no Norte, porque a ordem é alfabética, e depois o Sul recusa: o Norte termina com 10 lâmpadas vindas do nada. Há um segundo efeito: depois de uma nova compra, uma repetição com a mesma chave ainda receberia a recusa antiga. A tabela cresce mesmo, mas isso é só um custo. A chave única ainda faz a segunda requisição esperar, e as travas terminam na confirmação.

**Aulas:** [Repetição segura](../../../modules/m04/safe-retries/README.pt-BR.md), [Transferências e transações](../../../modules/m04/transfers-and-transactions/README.pt-BR.md)

## Questão 12

**Resposta:** A. A versão que cada cópia informa em `GET /health`, perguntada uma por uma.

Uma em cada três, com três cópias, aponta para uma cópia que é diferente, e uma operação que não existe lá dá exatamente um 404. Perguntar direto a cada cópia confirma em segundos: uma delas provavelmente ainda diz 1.0. As três usam o mesmo banco, então uma migração errada falharia em todas. Um plano lento dá uma resposta lenta, não um 404. E uma cópia antiga também está pronta, porque as tabelas dela existem, então `/ready` diz sim todas as vezes. Depois veja por que aquela cópia ficou para trás, ou a próxima entrega vai repetir isso.

**Aulas:** [Diagnosticar uma falha](../../../modules/m08/diagnosing-a-failure/README.pt-BR.md), [Executar o primeiro marco](../../../modules/m00/running-the-first-milestone/README.pt-BR.md)

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../quizzes/senior/README.pt-BR.md)
