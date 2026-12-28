# M01: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Fazer as perguntas certas

1. Se você escreveu as mesmas dúvidas da resposta do M00, todas passam no teste, algumas por pouco. "Pode abrir um terceiro depósito?" parece pequena, mas decide se os depósitos são dados que alguém cadastra ou dois nomes fixos no código.

2. Um jeito de reescrever:

- "O que acontece na loja se o sistema parar por uma hora?" A resposta sobre um dia inteiro provavelmente vem sozinha.
- "Por quanto tempo os produtos costumam ficar separados?"
- "O que você quer decidir quando olhar os gráficos?"
- "Quem pode corrigir um número errado?"

3. As respostas de Marina. O resto do guia usa estas respostas, então copie também as que você não perguntou:

| Pergunta | Resposta |
|---|---|
| Pode abrir um terceiro depósito? | Sim, talvez no ano que vem. |
| As planilhas acabam? | Sim. No primeiro dia contamos tudo e digitamos o resultado. |
| O que o segundo vendedor deve ver? | Que não há o suficiente, e quantas unidades restam. |
| Você precisa ver caixas "a caminho"? | Não. Basta que saiam de um lado e entrem no outro. |
| Por quanto tempo os produtos ficam separados? | Normalmente dois dias. Um vendedor libera à mão. |
| Quem pode corrigir os números? | Só gerentes. Um vendedor não precisa ver quem corrigiu. |
| O que você quer decidir com os gráficos? | O que comprar. Uma lista já serve. |
| O que acontece se o sistema parar por uma hora? | Anotamos no papel e digitamos depois. Um dia inteiro seria um problema. |
| Que data importa? | Primeiro de março, antes da temporada de mais movimento. |

Uma boa lista de perguntas tem poucos itens, nenhuma palavra técnica, um assunto em cada uma e pelo menos uma que possa cancelar uma parte do trabalho. Aqui, a pergunta sobre os gráficos fez isso.

[Voltar para a aula](../asking-the-right-questions/README.pt-BR.md)

## Escrever requisitos

1. (a) Nenhum serviço consegue prometer isso, e Marina não precisa: uma hora no papel é aceitável. O que sobra da preocupação vira o Q4, abaixo. (b) Rápido para quem? Ninguém reclamou, então tire até alguém esperar. (c) É uma solução. Tire daqui. (d) "Fácil" não dá para conferir. Vira o Q3, abaixo.

2. O que o serviço faz:

| ID | Requisito | Da frase |
|---|---|---|
| R1 | Registrar produtos e depósitos, com um código que nunca se repete | 1 |
| R2 | Dizer quantas unidades de cada produto existem em cada depósito | 2 |
| R3 | Registrar entradas e saídas, e nunca deixar um saldo ficar abaixo de zero | 3 |
| R4 | Mover unidades entre depósitos: os dois lados mudam, ou nenhum muda | 4 |
| R5 | Separar unidades para um cliente, e liberar ou entregar depois | 5 |
| R6 | Deixar só gerentes corrigirem um saldo, e registrar quem corrigiu | 6 |
| R7 | Explicar cada saldo com o seu histórico | 3 e 6 |

É fácil não ver o R7. Marina não pediu um histórico. Ela perguntou quem corrigiu um número e contou a história de um número errado, e nada disso pode ser explicado depois se o serviço guarda só o número atual.

3. Quão bem ele faz. As duas situações são o Q2 e o Q4. O Q2 e o Q3 vieram da equipe, não de uma frase, então conte a Marina sobre eles:

| ID | Requisito | Como é conferido |
|---|---|---|
| Q1 | Com 20 saídas simultâneas de 1 unidade e 5 unidades em estoque, exatamente 5 são aceitas | Um teste automatizado |
| Q2 | Uma requisição repetida muda o estoque uma vez só | Um teste automatizado |
| Q3 | Alguém novo inicia o serviço em 15 minutos com o README | Uma pessoa que nunca viu o projeto tenta |
| Q4 | Depois de uma parada do banco, o serviço volta a funcionar sem ser reiniciado | Um teste automatizado |

As suas palavras podem ser diferentes. Uma boa lista tem um ID e uma origem em cada linha, uma ideia por linha, uma verificação para cada qualidade, nenhuma tecnologia e nada que as respostas de Marina contradigam.

[Voltar para a aula](../requirements/README.pt-BR.md)

## Critérios de aceite

1. As três linhas que faltam:

| Antes | Ação | Esperado |
|---|---|---|
| O Norte tem 25 lâmpadas, 20 delas separadas | Retirar 10 | Recusado, e a resposta diz que 5 estão disponíveis |
| Qualquer número | Retirar 0 ou -5 | Recusado, porque a quantidade deve ser pelo menos 1 |
| O Norte tem 5 lâmpadas | 20 vendedores retiram 1 ao mesmo tempo | 5 aceitos e 15 recusados. O Norte tem 0 |

A primeira linha mostra que o número na prateleira e o número que pode ser vendido são duas coisas diferentes. Uma saída de -5 seria uma entrada disfarçada, então ela é recusada em vez de corrigida em silêncio.

2. Uma resposta possível. "Como vendedor, quero mover caixas entre depósitos, para que os dois números estejam certos quando o caminhão sair."

| Antes | Ação | Esperado |
|---|---|---|
| O Norte tem 25 lâmpadas e o Sul tem 0 | Mover 10 para o Sul | Aceito. O Norte tem 15 e o Sul tem 10, e cada um tem uma linha nova no histórico |
| O mesmo | Mover 25 para o Sul | Aceito. O Norte tem 0 e o Sul tem 25 |
| O mesmo | Mover 26 para o Sul | Recusado, e a resposta diz que 25 estão disponíveis. Nenhum lado muda |
| O mesmo | Mover 10 para um depósito que não existe | Recusado, e a resposta diz que o depósito não foi encontrado. O Norte continua com 25 |

Uma boa resposta tem os dois depósitos em cada resultado, pelo menos um limite exato, duas recusas que dizem o que a pessoa lê e o que continua igual, e nenhuma palavra sobre tabelas ou endereços.

3. A linha do 26. Se ela terminasse em "Recusado", passaria um serviço que responde "não" e mesmo assim muda o saldo ou escreve uma linha no histórico.

[Voltar para a aula](../acceptance-criteria/README.pt-BR.md)

## Escopo e o que fica fora

1. Uma tabela possível:

| O que | Por quê | Quando olhar de novo |
|---|---|---|
| Aplicativo e gráficos | A decisão por trás deles é o que comprar, e uma lista responde | Depois do primeiro mês de uso |
| Caixas "a caminho" | Marina não precisa, e a transferência passaria a ter dois passos | Se uma transferência começar a levar dias |
| Liberação automática de produtos separados | Um vendedor faz isso à mão hoje | Se reservas esquecidas impedirem vendas |
| Preços, clientes e notas fiscais | Ninguém pediu | Com um pedido novo |
| "Nunca falhe" | Uma hora no papel é aceitável, então um servidor basta | Se o custo de uma hora mudar |

2. O terceiro depósito já cabe: o R1 trata depósitos como registros com um código, então um novo é um registro novo. O e-mail fica fora do 1.0: Marina disse que uma lista basta para decidir o que comprar, então olhe de novo junto com os gráficos, depois do primeiro mês. A foto também fica fora: nenhuma frase pede isso e nenhum requisito falha. Nenhum deles precisa de uma pergunta agora, porque nenhuma resposta mudaria a versão 1.0.

3. Um exemplo: "Na versão 1.0, os produtos separados continuam separados até um vendedor liberar, como vocês fazem hoje. O serviço vai mostrar quantos estão separados. Se os esquecidos começarem a impedir vendas, avise, e estudamos uma liberação automática. Isso funciona para a temporada de mais movimento?"

Uma boa mensagem diz primeiro o que fica fora, usa as palavras do cliente, diz o que a loja faz enquanto isso, dá um sinal para olhar de novo e deixa espaço para um "não".

[Voltar para a aula](../scope-and-non-goals/README.pt-BR.md)

## Riscos e incertezas

1. Os resultados no Linux, com o PostgreSQL 17 em Docker. Primeiro, `--sellers 1`:

```text
sales accepted:        1
sold without stock:    0
balance in the table:  4
```

Um vendedor sozinho acerta, e é isso que você vê quando testa à mão. Depois, `--sellers 5`:

```text
sales accepted:        5
sold without stock:    0
balance in the table:  4
```

Este é o mais perigoso. Nada foi vendido sem estoque, então ninguém reclama, mas a prateleira está vazia e a tabela diz 4. Os próximos clientes vão comprar unidades que não existem. Por fim, `--pause 0`:

```text
sales accepted:        20
sold without stock:    15
balance in the table:  4
```

Um vendedor mais rápido não fecha o intervalo. Em oito execuções aqui, as 20 vendas passaram todas as vezes, e o saldo final foi 3 uma vez. Os seus números podem ser diferentes, porque cada execução tem o próprio ritmo. Mesmo uma execução com só 5 vendas não provaria que o código é seguro.

2. Uma tabela possível. As palavras de chance e perda são um julgamento, e as suas podem ser outras:

| Risco | Chance | Perda | Resposta |
|---|---|---|---|
| Duas vendas simultâneas passam pelas mesmas unidades | Alta: já aconteceu | Alta | Um experimento na primeira semana, e o teste do Q1 antes que algo dependa disso |
| O saldo e o histórico discordam | Média | Alta | Os dois mudam em uma transação, e uma consulta procura diferenças |
| A primeira contagem é digitada errado | Alta | Média | Correções feitas por gerentes, com registro de quem fez |
| Marina só vê o serviço no fim | Média | Alta | Uma demonstração no fim de cada marco |

Embaixo da tabela, uma linha guarda o resultado do experimento: "Ler e depois escrever vendeu 20 unidades quando havia 5, no PostgreSQL 17. O R3 precisa do teste do Q1 e de uma decisão, antes de a primeira saída ser entregue."

3. Um exemplo: "Só consigo trabalhar nos fins de semana, e dois já estão ocupados. Chance alta, perda média. Resposta: contar só os livres na estimativa." Um bom risco diz o que aconteceria, quanto custaria e uma ação com um momento. Se a ação é "me esforçar mais", escreva outra.

[Voltar para a aula](../risks-and-unknowns/README.pt-BR.md)

## Fatias verticais

1. Só o terceiro é uma fatia. "Criar todas as tabelas" vira "ver quantas unidades de cada produto existem em cada depósito", com as tabelas de que isso precisa. "Escrever o código das reservas" vira "separar unidades e ver a quantidade disponível diminuir". "Escrever os testes" some, porque cada fatia traz os seus.

2. Um plano possível. É o que este guia segue:

| Ordem | Fatia | Requisitos | Marco |
|---:|---|---|---|
| 1 | O serviço inicia, chega ao banco e avisa | Q4 | 0.1 |
| 2 | As tabelas existem, com dados de exemplo e as perguntas do cliente respondidas | R1, R2, R7 | 0.2 |
| 3 | Registrar uma entrada e uma saída | R3, Q1 | 0.3 |
| 4 | Transferir entre depósitos | R4 | 0.3 |
| 5 | Separar, liberar e entregar | R5, Q2 | 0.3 |
| 6 | Fazer login, limitar correções e registrar quem fez | R6 | 0.4 |
| 7 | Provar as regras, empacotar e entregar | Q3 | 0.5 a 1.0 |

Duas linhas não são fatias perfeitas, e é melhor dizer isso. A fatia 2 ainda não tem rota: Marina vê as respostas de consultas sobre dados de exemplo. Mesmo assim é mais do que "todas as tabelas", porque responde às perguntas dela. A fatia 7 é sobre a entrega, então o público dela é a pessoa que vai cuidar do serviço.

3. Dois exemplos. As fatias 2 e 3 não podem trocar, porque uma saída precisa de um saldo. As fatias 4 e 5 podem: nenhuma usa a outra, então pergunte a Marina de qual a loja sente mais falta.

Um bom plano tem algo para mostrar em cada linha, cobre todos os requisitos, trata o maior risco o quanto antes e ainda deixa algo útil se você parar em qualquer linha a partir da 3.

[Voltar para a aula](../vertical-slices/README.pt-BR.md)

## Issues e marcos

1. Pelo menos estas: que produtos, e para quê? O que acontece hoje quando roda pela segunda vez? O que deveria acontecer: nada, um erro ou tudo do começo? Os dados que alguém mudou são mantidos? Ela também junta dois resultados com "e", então podem ser duas issues.

2. Um exemplo comentado, para os dados de exemplo:

```markdown
# Load sample data that explains every balance

Milestone: 0.2. Requirements: R1, R2, R7.

## Why
Marina needs numbers that look like her shop to judge the answers of the service.

## Ready when
- [ ] One command loads lamps, cables and switches, and the warehouses North and South.
- [ ] Each balance is the sum of its history.
- [ ] One product has no units in a warehouse, because that case must be visible.
- [ ] A second run adds nothing and does not fail.

## Not here
The real count of the first day. All names and numbers are invented.
```

O título é um resultado: dados que explicam cada saldo. Cada verificação pode ser vista executando algo. A terceira traz um caso que as pessoas esquecem, e a última parte evita que alguém peça as planilhas de Marina.

As outras duas podem ter estas verificações:

- **As tabelas existem:** um banco vazio recebe as tabelas com um comando; um código de produto repetido é recusado; um saldo abaixo de zero é recusado; o serviço diz que não está pronto enquanto as tabelas faltam. Fora daqui: qualquer rota para mudar dados.
- **As perguntas são respondidas:** quantas unidades de cada produto existem em cada depósito, também quando não há nenhuma; por que o Norte tem este número de lâmpadas, com uma linha para cada mudança; o que foi vendido em um mês. Cada resultado foi conferido à mão. Fora daqui: gráficos e rotas.

3. Palavras comuns para corrigir são "correto", "completo", "todos" e "como combinamos". Uma boa issue tem um título com um resultado, pelo menos um ID de requisito, de três a cinco verificações que outra pessoa consegue repetir, uma recusa ou um caso vazio entre elas e um limite. Se nenhuma das suas três issues pode ser terminada sozinha, elas são uma só.

[Voltar para a aula](../issues-and-milestones/README.pt-BR.md)

## Estimar e replanejar

1. Os números são seus. Um exemplo de linha: "Fatia 4, transferir: 4 a 8. O maior, se os dois lados não mudarem juntos na primeira tentativa." Uma boa tabela tem um número menor e um maior em cada linha, um problema concreto ao lado do maior, os testes dentro das horas e colunas vazias para o tempo real. Se todas as fatias têm a mesma faixa, você ainda não olhou uma por uma.

2. Há 48 horas, e as cinco fatias precisam de 40 a 70. Só cabe se quase nada der errado, então não prometa:

| Entrega em primeiro de março | Menor | Maior | Cabe em 48? |
|---|---:|---:|---|
| As cinco fatias | 40 | 70 | Só com sorte |
| Sem a 5 | 32 | 56 | Talvez, não com certeza |
| Sem a 4 e a 5 | 28 | 48 | Sim, sem sobra |

Uma boa proposta: prometer a 3, a 6 e a 7, e fazer a 4 e a 5 depois delas se houver tempo. A fatia 3 acaba com a perda que deu origem ao projeto, a 6 controla as correções da primeira contagem, e sem a 7 ninguém usa nada. Até a 4 existir, a loja registra uma saída no Norte e uma entrada no Sul, dois passos que alguém pode esquecer. Até a 5 existir, os produtos separados ficam no papel, e um vendedor precisa olhar o papel antes de vender. As duas coisas têm um custo, então Marina precisa aceitar. Outra escolha entre a 4 e a 5 também pode ser certa, se ela disser qual dói mais.

Isto é só um exercício sobre cortes. No guia, você vai construir todas as fatias, na ordem do plano.

3. Um exemplo: "Nem tudo vai estar pronto em primeiro de março. Nesse dia você terá entradas, saídas que nunca passam do estoque e correções com o nome de quem fez. Transferências e produtos separados podem chegar depois: até lá, uma transferência é registrada como uma saída e uma entrada, e os produtos separados ficam no papel. Se só uma das duas coisas puder ficar pronta a tempo, qual você prefere? Daqui a três semanas eu conto como estamos."

Uma boa mensagem começa pela notícia ruim, diz o que é certo, oferece uma escolha que ela consegue fazer, diz quando vem a próxima notícia e não culpa ninguém. Registre a mudança também em `docs/plan.md`, com a data e o motivo, e deixe o plano antigo legível.

[Voltar para a aula](../estimating-and-replanning/README.pt-BR.md)
