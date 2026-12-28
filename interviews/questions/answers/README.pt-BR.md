# Perguntas de entrevista técnica: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Questão 1

**Uma regra do negócio pode ficar no código ou em uma restrição do banco. Como você decide?**

Eu pergunto duas coisas: a regra precisa de informação de mais de uma linha, e o que acontece se algum caminho a esquecer? Em um serviço de estoque, "o código de um produto nunca se repete" cabe em uma restrição única. O banco vê toda inserção, também a de um script ou a de duas requisições juntas, então confio mais nele do que em uma busca antes de inserir. "Vender só o que está disponível" precisa do saldo e das reservas abertas, então eu escrevo no código, dentro de uma transação, onde posso testar a regra sem um banco.

Muitas vezes uso os dois. O código dá uma recusa clara com a quantidade disponível, e uma verificação de que o saldo nunca fica negativo permanece embaixo dele, para o dia em que o código tiver um defeito. O custo é uma regra em dois lugares, que precisam mudar juntos. Depende de quem escreve no banco: quanto mais programas fazem isso, mais eu quero a regra lá.

**Rubrica**

- Dá uma regra que cabe em uma restrição e uma que não cabe, com o motivo
- Diz que uma busca antes de inserir falha com duas requisições juntas
- Usa o banco como última proteção, e o código para uma recusa clara
- Cita o custo de ter a regra em dois lugares

**Aulas:** [Regras no banco](../../../modules/m03/rules-in-the-database/README.pt-BR.md), [Regras de negócio em um só lugar](../../../modules/m04/business-rules-in-one-place/README.pt-BR.md)

## Questão 2

**Quando uma API responde 401, quando 403 e quando 404? Dê um exemplo de cada um.**

Eu penso no que o cliente pode fazer depois. 401 quer dizer "não sei quem você é": o token falta, está errado ou venceu, e fazer login ajuda. 403 quer dizer "sei quem você é, e você não pode fazer isso". Por exemplo, uma pessoa que vende tenta corrigir o estoque, e só um gerente pode. Fazer login de novo não muda nada. 404 quer dizer que a coisa não está lá, como um código de produto que ninguém cadastrou.

Eu confiro nesta ordem: primeiro quem está chamando, depois a permissão, depois a coisa. Assim, alguém sem token sempre recebe 401 e não descobre quais códigos existem. Há um caso que depende: quando até a existência é privada, como o pedido de outro cliente, prefiro 404 no lugar de 403, porque 403 confirma que o pedido existe. Em uma loja em que todo mundo que vende vê todos os produtos, isso só deixaria os erros mais difíceis de entender.

**Rubrica**

- Liga cada status ao que o cliente pode fazer depois
- Separa quem está chamando do que essa pessoa pode fazer
- Diz a ordem das conferências e o que ela evita revelar
- Conhece um caso em que se usa 404 no lugar de 403, e quando não vale a pena

**Aulas:** [Permissão em cada operação](../../../modules/m05/permission-on-each-operation/README.pt-BR.md), [Um só formato de erro](../../../modules/m02/one-error-format/README.pt-BR.md)

## Questão 3

**Um serviço tem `/health` e `/ready`. Por que são dois, e o que daria errado com um só?**

Eles respondem perguntas diferentes. `/health` diz que o processo está no ar, e não pergunta a mais ninguém. `/ready` diz que o serviço consegue fazer o trabalho agora, então no meu projeto ele pergunta ao banco se as tabelas que esta versão usa estão lá.

A diferença importa porque a reação é diferente. Quando um processo não está no ar, reiniciar ajuda. Quando ele está no ar e não está pronto, reiniciar em geral não ajuda: o problema é o banco ou uma migração, e o que faz sentido é parar de mandar requisições e olhar para lá. Se eu tivesse só o `/health` e ele perguntasse ao banco, uma parada de um minuto poderia fazer uma ferramenta reiniciar todas as cópias saudáveis do serviço. Se eu tivesse só o simples, chegariam requisições a um serviço que só consegue responder 503.

O que o `/ready` confere depende do serviço. Coloco nele só aquilo sem o que nenhuma requisição vive, e deixo barato, porque ele é perguntado o tempo todo.

**Rubrica**

- Define os dois estados com uma frase para cada um
- Diz que a reação é diferente: reiniciar, ou parar de mandar requisições
- Explica o dano de uma verificação de vida que pergunta ao banco
- Escolhe o que a verificação de pronto pergunta, e a deixa barata

**Aulas:** [Executar o primeiro marco](../../../modules/m00/running-the-first-milestone/README.pt-BR.md), [Tudo com um comando](../../../modules/m07/everything-with-one-command/README.pt-BR.md), [Diagnosticar uma falha](../../../modules/m08/diagnosing-a-failure/README.pt-BR.md)

## Questão 4

**Os testes poderiam usar um PostgreSQL real, um banco mais leve em memória ou um substituto escrito por você. O que você escolheria?**

Eu começo pelo que o teste precisa provar. Uma regra como "uma venda tira no máximo o que está disponível" é uma função que recebe números, então os testes dela não precisam de banco nenhum e rodam em milissegundos.

Quando o comportamento depende do banco, uso o mesmo que roda na loja. No meu projeto as promessas importantes são desse tipo: uma restrição recusa um código repetido, uma trava de linha faz a segunda venda esperar, uma migração preserva as linhas antigas. Um substituto só repetiria aquilo em que acredito sobre o PostgreSQL, e um banco mais leve tem outros tipos e outras travas. Os testes poderiam passar ali enquanto o serviço real vende a mesma lâmpada duas vezes.

O preço é um servidor que precisa estar no ar e uma suíte mais lenta. Pago menos criando as tabelas uma vez e esvaziando-as antes de cada teste. Se o código só usasse consultas simples, ou se o outro lado fosse uma empresa de pagamentos, um substituto faria sentido, com alguns testes contra o real.

**Rubrica**

- Separa as regras que não precisam de banco do comportamento que precisa
- Cita algo que só o banco real mostra, como uma trava ou uma restrição
- Admite o preço e diz como diminuí-lo
- Dá um caso em que um substituto é a boa escolha

**Aulas:** [Testar com o PostgreSQL](../../../modules/m06/testing-with-postgresql/README.pt-BR.md), [Testar as regras](../../../modules/m06/testing-the-rules/README.pt-BR.md), [Um plano de testes por risco](../../../modules/m06/a-test-plan-by-risk/README.pt-BR.md)

## Questão 5

**O que uma transação garante, e o que ela não garante? Use uma operação que muda duas tabelas.**

Uma transação faz várias mudanças valerem como uma. Quando alguém registra uma venda, meu serviço diminui o saldo e acrescenta uma linha ao histórico. Se a energia acaba entre as duas, ou se uma regra recusa a segunda, o banco não guarda nenhuma. Ninguém vê um saldo sem a explicação dele, e depois do commit as duas ficam, também quando o servidor reinicia.

Ela não garante que a minha decisão estava certa. No nível padrão do PostgreSQL, duas transações podem ler 25 unidades, decidir que 20 podem sair e escrever, as duas. Cada uma está completa, e o estoque está errado. Para isso preciso de uma trava na linha antes de ler, ou de uma conferência no momento de escrever.

Ela também não alcança o que está fora do banco. Um e-mail que já foi enviado não volta quando a transação é desfeita. Por isso mantenho a transação curta, só com o que precisa mudar junto, e faço o resto depois do commit.

**Rubrica**

- Explica o tudo ou nada com duas mudanças concretas
- Diz que duas transações completas ainda podem dar juntas um resultado errado
- Cita uma proteção para esse caso, como uma trava
- Sabe que um efeito fora do banco não é desfeito

**Aulas:** [Transferências e transações](../../../modules/m04/transfers-and-transactions/README.pt-BR.md), [Registrar movimentações](../../../modules/m04/recording-movements/README.pt-BR.md)

## Questão 6

**Por que usar migrações, se alguém pode executar um `ALTER TABLE` à mão no banco?**

O comando à mão muda um banco, em um dia, e deixa o conhecimento com uma pessoa. Uma migração é a mesma mudança escrita em um arquivo numerado, no repositório. A minha máquina, o pipeline e a loja executam os mesmos passos na mesma ordem, e cada banco lembra em que passo está. A revisão do código também vê a mudança da tabela.

A parte que mais valorizo é o teste. Posso criar as tabelas da versão antiga, colocar linhas nelas, executar a migração e conferir que nada se perdeu. Uma coluna obrigatória sem valor só falha quando existem linhas.

Nunca edito uma migração que outro banco já executou, porque ela não rodaria de novo lá: escrevo uma nova. Também leio o que a ferramenta gerou, porque, quando eu mudo um nome, ela acredita que uma coluna sumiu e outra nasceu. Em uma emergência, um comando à mão pode ser necessário, e então escrevo a migração que diz o mesmo.

**Rubrica**

- Diz que todo banco recebe os mesmos passos na mesma ordem
- Menciona a revisão ou o histórico da mudança
- Testa com linhas que já existem, e não só com um banco vazio
- Nunca edita uma migração que já rodou em outro lugar

**Aulas:** [A primeira migração](../../../modules/m03/first-migration/README.pt-BR.md), [Testar migrações](../../../modules/m06/testing-migrations/README.pt-BR.md), [Dados iniciais](../../../modules/m03/seed-data/README.pt-BR.md)

## Questão 7

**Como um serviço deve guardar as senhas dos usuários, e por que criptografá-las não é uma boa resposta?**

O serviço não deveria conseguir lê-las. A criptografia pode ser desfeita por quem tem a chave, então um servidor roubado entrega todas as senhas. Eu guardo um hash, que vai em uma direção só, feito por uma função lenta de propósito, como scrypt, Argon2 ou bcrypt. Uma função rápida como SHA-256 deixaria alguém com uma cópia da tabela tentar um número enorme de palpites por segundo.

Cada senha também recebe o próprio sal, um valor aleatório guardado ao lado do hash. Duas pessoas com a mesma senha ficam com linhas diferentes, e uma tabela de respostas prontas não serve para nada. No login eu calculo de novo com o mesmo sal e comparo.

O resto importa tanto quanto. A senha nunca entra em um log ou em um erro, e um nome errado e uma senha errada recebem a mesma resposta. A função lenta também custa memória e tempo no meu próprio serviço, então eu meço. Se a empresa já tem um provedor de identidade, prefiro nem guardar senhas.

**Rubrica**

- Explica a direção única, em contraste com algo que uma chave desfaz
- Pede uma função lenta e diz contra o quê
- Diz o que o sal resolve
- Deixa a senha fora de logs e erros, ou prefere nem guardá-la

**Aulas:** [Acrescentar login ao serviço](../../../modules/m05/adding-login/README.pt-BR.md), [Segredos do serviço](../../../modules/m05/secrets-of-the-service/README.pt-BR.md)

## Questão 8

**Todos os testes de um projeto passam. O que isso prova, e como você descobre se são bons testes?**

Isso prova só que o código faz o que aqueles testes pedem, nos casos de que alguém se lembrou. Uma suíte vazia também passa. Então faço outra pergunta: se o código estivesse errado, alguém perceberia?

O jeito mais simples de saber é ver o teste falhar. Quando conserto um defeito, escrevo o teste antes e o executo enquanto o defeito ainda está lá. Para uma suíte que já existe, escolho uma regra que custaria dinheiro, quebro de propósito e executo os testes. No meu projeto tirei a trava da venda, e os testes comuns continuaram verdes, porque mandam uma requisição por vez. Faltava um teste com duas requisições.

Também leio o que cada teste compara. "O status é 200" diz pouco se o saldo no banco está errado. A cobertura me ajuda a achar código que ninguém executa, mas conta uma linha mesmo quando nenhum teste olha o resultado dela. Até onde ir depende do risco: não quebro todas as linhas, só o que doeria.

**Rubrica**

- Diz que o verde vale só para os casos que alguém escreveu
- Vê o teste falhar, ou quebra o código de propósito
- Confere o resultado, como o saldo, e não só o status
- Dá à cobertura o valor real dela e escolhe pelo risco

**Aulas:** [Avaliar a suíte](../../../modules/m06/judging-the-suite/README.pt-BR.md), [Seu ritmo de trabalho](../../../modules/m00/working-rhythm/README.pt-BR.md)

## Questão 9

**Compare uma trava na linha com uma conferência otimista, como um número de versão. Quando você usa cada uma?**

Com uma trava, leio a linha com `FOR UPDATE`, e quem chega depois espera até a minha transação terminar. Com uma conferência otimista, ninguém espera: leio a linha e a versão dela, e escrevo só se a versão ainda for a mesma. Se não for, alguém mudou antes, e preciso decidir de novo.

Escolho por duas coisas: com que frequência duas pessoas querem a mesma linha, e quanto tempo a decisão leva. Em uma venda, a decisão leva milissegundos, e em uma hora cheia muitos caixas querem o mesmo produto. Uma trava curta é simples ali: cada um espera e depois vê o número verdadeiro. Com a conferência otimista, muitos falhariam e tentariam de novo.

Quando uma pessoa abre um formulário e salva dez minutos depois, uma trava seria terrível, porque uma conexão e uma linha esperariam por um ser humano. Ali uso a versão, e mostro "alguém mudou isto, olhe de novo". Nos dois casos testo com uma ordem que eu controlo, e as travas de várias linhas seguem sempre a mesma ordem.

**Rubrica**

- Diz quem espera e quem tenta de novo em cada uma
- Decide pela frequência das colisões e pela duração da decisão
- Nunca segura uma trava enquanto uma pessoa pensa
- Menciona a ordem das travas ou um teste do caso simultâneo

**Aulas:** [Pedidos simultâneos](../../../modules/m04/simultaneous-requests/README.pt-BR.md), [Testar pedidos simultâneos](../../../modules/m06/testing-simultaneous-requests/README.pt-BR.md)

## Questão 10

**Um cliente pode mandar a mesma requisição duas vezes. Quando uma restrição única basta, e quando você precisa de uma chave de idempotência?**

Pergunto se duas requisições iguais podem ser as duas reais. Dois produtos com o mesmo código não podem, então uma restrição única para o segundo. O cliente recebe um 409, lê que o produto existe, e nada foi duplicado.

Duas vendas de 10 lâmpadas podem ser as duas reais: dois clientes queriam a mesma coisa. Só o cliente sabe que está repetindo, então ele manda uma `Idempotency-Key`, nova para cada intenção e a mesma em cada repetição. Salvo a chave, a requisição e a resposta na mesma transação da venda. A repetição recebe a primeira resposta, e não um erro, que é a outra vantagem sobre a restrição. A mesma chave com outro corpo é recusada.

A chave também é protegida por uma restrição única, então uma é construída sobre a outra. O custo é uma tabela que cresce e uma decisão sobre quanto tempo guardá-la. Se o cliente já tem um número natural, como a linha de um pedido, eu usaria esse número com uma restrição.

**Rubrica**

- Pergunta se duas requisições iguais podem ser as duas reais
- Salva a chave na mesma transação da mudança
- Compara o que o cliente recebe na segunda vez em cada solução
- Recusa a mesma chave com outro corpo, ou diz quanto tempo a chave é guardada

**Aulas:** [Repetição segura](../../../modules/m04/safe-retries/README.pt-BR.md), [Regras no banco](../../../modules/m03/rules-in-the-database/README.pt-BR.md)

## Questão 11

**Uma lista cresce todo dia. Compare páginas por número, com `OFFSET`, e páginas que continuam do último item. Qual você escolhe?**

Com `OFFSET`, o cliente pede a página 5, e o banco lê e joga fora tudo o que vem antes. Uma página longe do começo custa mais, e quando uma linha nova entra no topo, todas as linhas andam uma posição, então o cliente vê o último item de uma página de novo no começo da próxima.

Do outro jeito, chamado keyset, o cliente manda o último item que viu, e a consulta pede o que vem depois dele: `WHERE id < 120 ORDER BY id DESC LIMIT 50`. Com um índice nessa coluna, uma página distante custa quase o mesmo que a primeira, e linhas novas não deslocam nada. A ordem precisa de uma coluna única, ou duas linhas com o mesmo valor poderiam se perder entre páginas.

Perco o salto para a página 37 e o total de páginas. Para o histórico de um estoque escolho keyset, porque as pessoas voltam no tempo passo a passo. Para uma tabela administrativa pequena que quase não muda, números de página servem e são mais simples.

**Rubrica**

- Explica uma linha repetida ou perdida quando a lista muda entre as páginas
- Explica por que uma página longe do começo custa mais com um deslocamento
- Pede uma ordem sem empates, e um índice para ela
- Diz o que se perde e quando números de página bastam

**Aulas:** [Listas e relatórios](../../../modules/m04/lists-and-reports/README.pt-BR.md), [Índices com evidência](../../../modules/m03/indexes-with-evidence/README.pt-BR.md)

## Questão 12

**Um relatório que levava um segundo agora leva vinte. Conte o que você faz antes de criar um índice.**

Primeiro confiro se a consulta é mesmo a parte lenta, e se é lenta sempre. O log tem a duração de cada requisição, então consigo ver quando começou e se outras rotas também ficaram lentas. Se tudo está lento, ou se é lento só em algumas horas, procuro uma trava ou uma máquina ocupada antes de olhar para a consulta.

Depois executo a consulta com `EXPLAIN (ANALYZE, BUFFERS)`, em uma cópia com tantas linhas quanto o banco real, porque com dez linhas o plano é outro. Procuro o passo que lê muito mais linhas do que devolve. Muitas vezes o conserto está na consulta: ela lê dois anos para mostrar um mês.

Se uma condição seletiva lê a tabela inteira, crio o índice na cópia, meço de novo e guardo os dois planos no pull request. Um índice ocupa espaço, e toda inserção paga por ele. Se o relatório roda uma vez por mês, vinte segundos podem até ser aceitáveis, e eu perguntaria.

**Rubrica**

- Confirma com evidência qual parte é lenta, e desde quando
- Lê um plano real com um número realista de linhas
- Considera uma trava ou uma mudança na consulta antes do índice
- Mede de novo e cita o que o índice custa

**Aulas:** [Índices com evidência](../../../modules/m03/indexes-with-evidence/README.pt-BR.md), [Diagnosticar uma falha](../../../modules/m08/diagnosing-a-failure/README.pt-BR.md)

## Questão 13

**Como você sabe se uma mudança em uma API quebra os clientes, e como entrega uma que quebra?**

Imagino um cliente que foi escrito no mês passado e não vai mudar. O que ele manda hoje precisa continuar aceito, e o que ele lê hoje precisa continuar lá, com o mesmo significado. Então um campo opcional novo ou uma operação nova é compatível. Tirar ou renomear um campo, tornar um campo obrigatório ou baixar um limite não é.

Uma ferramenta pode comparar o contrato antigo com o novo no pipeline. Mas ela compara a forma. Se `expires_in` passa de segundos para minutos, o tipo é o mesmo e todos os clientes quebram em silêncio. Para o significado preciso de uma pessoa que leia a diferença.

Quando preciso quebrar algo, pergunto primeiro se posso acrescentar em vez de mudar: um campo novo ao lado do antigo. Se não, o comportamento novo vai para um endereço novo, como `/v2`, e o antigo continua com uma data para acabar, e eu meço quem ainda o usa. Com um único cliente no mesmo repositório, eu simplesmente mudaria os dois juntos.

**Rubrica**

- Raciocina a partir de um cliente antigo que não vai mudar
- Dá uma mudança compatível e uma que quebra
- Diz que uma mudança de significado escapa de uma ferramenta
- Tem um jeito de entregar: acrescentar ao lado, versão nova, data e medida do uso

**Aulas:** [Contrato e compatibilidade](../../../modules/m02/contract-and-compatibility/README.pt-BR.md), [Testar o contrato](../../../modules/m06/testing-the-contract/README.pt-BR.md)

## Questão 14

**O que você escreve no log de um serviço de backend, e o que nunca escreve lá?**

Começo pela pergunta que alguém vai fazer: "falhou para mim às dez horas, por quê?". Para isso quero uma linha para cada requisição, em um formato que um programa consiga ler, com o horário, o método, a rota, o status, a duração e um número que identifica a requisição. O cliente recebe o mesmo número, então uma reclamação leva a uma linha. Quando algo falha por dentro, uma segunda linha tem o tipo do erro e o lugar, com o mesmo número.

Nunca escrevo senhas, tokens, o corpo de uma requisição nem um cabeçalho de autorização. Também evito nomes, e-mails e o endereço com os valores, porque uma busca ou um código pode ser pessoal. Escrevo o padrão da rota e o número do usuário.

Há um preço: algumas perguntas não têm resposta no log, como qual produto foi recusado. Acrescento um campo quando uma pergunta real precisa dele. E 409 não é um erro para mim, ou logo ninguém olha para os erros.

**Rubrica**

- Parte das perguntas que o log precisa responder
- Usa um número da requisição que o cliente também recebe
- Deixa de fora segredos e dados pessoais, também no endereço
- Admite o que o log não responde, ou separa recusas de erros

**Aulas:** [Logs que respondem perguntas](../../../modules/m08/logs-that-answer-questions/README.pt-BR.md), [Segredos do serviço](../../../modules/m05/secrets-of-the-service/README.pt-BR.md)

## Questão 15

**A mesma imagem roda na sua máquina e na loja. Como você trata o que é diferente, e o que acontece quando alguém esquece uma configuração?**

A imagem tem o código e nada sobre o lugar. O que muda, como o endereço do banco, vem de fora quando o container inicia. Assim, o que testei é exatamente o que entrego, e nenhuma senha está dentro de algo que é copiado para um registro.

Leio todas as configurações em um lugar só, na partida, e confiro ali. Se o endereço falta ou tem um formato errado, o serviço para com uma mensagem que cita a variável e nunca mostra o valor.

O padrão merece cuidado, porque ele é o que acontece quando alguém esquece. No meu projeto o lado rígido é o padrão: a senha pública de prática só funciona quando alguém escreve que aquele é o ambiente de prática. Se a loja esquece a configuração, ela continua protegida e se recusa a iniciar. O padrão contrário abriria a loja em silêncio.

Para o segredo, prefiro um arquivo ou um gerenciador de segredos a uma variável, porque variáveis aparecem em mais lugares. Isso depende da plataforma.

**Rubrica**

- Mantém uma imagem só, e traz de fora o que muda
- Confere na partida, e cita a variável sem o valor
- Escolhe o padrão pelo que acontece quando alguém esquece
- Deixa o segredo fora da imagem e diz onde ele fica

**Aulas:** [Configuração por ambiente](../../../modules/m07/configuration-per-environment/README.pt-BR.md), [Uma imagem para o Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.pt-BR.md), [Segredos do serviço](../../../modules/m05/secrets-of-the-service/README.pt-BR.md)

## Questão 16

**O que você ganha ao separar rotas, regras e acesso ao banco, e quando essa separação é demais?**

Ganho um lugar para cada tipo de mudança. A rota conhece HTTP: lê a requisição e dá a resposta. A regra conhece o negócio e recebe valores simples, então testo "unidades reservadas não podem ser vendidas" em milissegundos, sem servidor. A parte do banco conhece a transação e as travas. Quando aparece uma segunda porta, como um comando ou uma importação, ela chama a mesma função, e a regra não é copiada.

O que torna isso real é uma direção: as regras não importam nem o framework web nem o banco. Confiro isso com um teste pequeno que lê os imports, porque uma pasta com um nome bonito não segura ninguém.

É demais quando uma camada só repete a de baixo. No meu projeto uma consulta simples não tem regra, então a rota chama a função que lê, e não há mais nada no meio. Para um script de cinquenta linhas, eu não separaria nada. Acrescento uma camada quando ela tira uma dor real, e anoto o motivo.

**Rubrica**

- Diz o que cada parte conhece, com um exemplo
- Liga a separação a um ganho concreto, como um teste rápido ou uma segunda porta
- Cita a direção das dependências e um jeito de conferi-la
- Reconhece uma camada que só repete outra

**Aulas:** [Camadas e dependências](../../../modules/m02/layers-and-dependencies/README.pt-BR.md), [Regras de negócio em um só lugar](../../../modules/m04/business-rules-in-one-place/README.pt-BR.md), [Escolher entre alternativas](../../../modules/m02/choosing-between-options/README.pt-BR.md)

## Questão 17

**Uma versão nova tem um defeito em produção. Como você decide entre voltar e seguir em frente com um conserto?**

Primeiro pergunto quanto isso custa agora, e para quem. Se as pessoas não conseguem vender, quero o passo seguro mais rápido, e procuro a causa depois. Voltar para a imagem anterior costuma ser esse passo, porque ela já foi testada e estava no ar ontem.

A pergunta que decide é a dos dados. A versão antiga precisa conseguir ler o que a nova escreveu. Se a entrega só acrescentou uma coluna opcional, o código antigo a ignora. Se ela já escreveu linhas com um estado que o código antigo não conhece, voltar troca um defeito por outro. Desfazer a migração é a última opção, já que pode apagar o que os clientes fizeram depois da entrega.

Então sigo em frente quando o caminho de volta está fechado, quando o defeito é pequeno, ou quando a causa é clara e o conserto é uma linha com um teste.

O que quero mesmo é decidir isso antes da entrega: cada migração funciona com duas versões, valores novos são lidos antes que alguém os escreva, e a volta foi ensaiada.

**Rubrica**

- Começa pelo dano de agora, e separa contê-lo de achar a causa
- Pergunta se a versão antiga consegue ler o que a nova escreveu
- Trata desfazer a migração como uma possível perda de dados
- Prepara o caminho de volta antes da entrega

**Aulas:** [Voltar uma versão](../../../modules/m07/going-back/README.pt-BR.md), [Mudar uma tabela em uso](../../../modules/m03/changing-a-table-in-use/README.pt-BR.md), [Do commit à versão](../../../modules/m07/from-commit-to-version/README.pt-BR.md)

## Questão 18

**Alguém propõe uma fila entre a API e o estoque, "para escalar". Como você avalia?**

Pergunto qual problema temos hoje. Com uma chamada síncrona, quem vende sabe no mesmo segundo se a venda foi aceita, e uma transação protege o saldo. Essa resposta é um requisito aqui: o cliente está no balcão. Com uma fila, a API só consegue dizer "recebido", e a recusa vem depois, quando o cliente já foi embora.

A fila também traz um trabalho que ninguém vê no desenho: mensagens que chegam duas vezes ou fora de ordem, um consumidor que parou, um lugar para as que sempre falham, e mais uma coisa para vigiar.

Eu a usaria para o que não precisa de resposta agora: mandar um e-mail, atualizar um relatório, avisar outro sistema. Ali ela protege a venda da falha de outra parte, e eu gravaria a mensagem na mesma transação da venda, para que uma não exista sem a outra.

Antes de decidir, eu mediria quantas vendas por segundo temos e quantas um servidor aguenta. Se o número estiver perto, reabro a discussão.

**Rubrica**

- Pede o problema de hoje e um número antes da solução
- Diz o que a pessoa perde quando a resposta vem depois
- Lista as falhas novas: repetida, fora de ordem, parada, que sempre falha
- Encontra um lugar em que a fila é a boa escolha

**Aulas:** [Escolher entre alternativas](../../../modules/m02/choosing-between-options/README.pt-BR.md), [Transferências e transações](../../../modules/m04/transfers-and-transactions/README.pt-BR.md), [Escopo e o que fica fora](../../../modules/m01/scope-and-non-goals/README.pt-BR.md)

## Questão 19

**Como você decide o que fica fora da primeira versão de um produto, e como defende essa decisão?**

Começo pela perda que fez alguém nos chamar. Em um projeto de estoque, duas pessoas tinham vendido as mesmas caixas, então a primeira versão precisava recusar uma venda além do estoque. Todo o resto é comparado com isso: se isto faltar no primeiro dia, a perda continua?

Algumas coisas parecem opcionais e não são. Ninguém pediu um histórico de cada mudança, mas sem ele ninguém explicaria um número errado, e ele não pode ser acrescentado para o passado. Mantenho dentro o que é caro ou impossível de acrescentar depois, e tiro o que pode entrar sem mudar o resto.

Defendo por escrito, com três colunas: o que está fora, por quê, e qual sinal nos faz olhar de novo. Também digo o que as pessoas fazem enquanto isso, porque "depois" sem um jeito de trabalhar hoje é só um problema que passei para elas. Se o cliente diz que errei a ordem, mudo a ordem, e não a data em silêncio.

**Rubrica**

- Compara cada item com a perda principal do cliente
- Mantém dentro o que não pode ser acrescentado depois, mesmo que ninguém tenha pedido
- Escreve o motivo e o sinal para olhar de novo
- Diz o que as pessoas fazem enquanto isso, e aceita que o cliente mude a ordem

**Aulas:** [Escopo e o que fica fora](../../../modules/m01/scope-and-non-goals/README.pt-BR.md), [Fatias verticais](../../../modules/m01/vertical-slices/README.pt-BR.md), [Estimar e replanejar](../../../modules/m01/estimating-and-replanning/README.pt-BR.md), [Fechar a versão 1.0.0](../../../modules/m08/closing-version-one/README.pt-BR.md)

## Questão 20

**Um serviço pequeno começa a receber usuários reais, e você só pode criar três alertas. Quais você escolhe?**

Um alerta interrompe uma pessoa, então só aceito um quando alguém está sendo prejudicado e quem recebe o alerta pode fazer algo agora. Começo pelo que sente quem vende.

O primeiro: uma venda está falhando. Conto as respostas 5xx nas rotas que escrevem, como parte de todas as requisições, durante cinco minutos. Um 409 é uma regra que funcionou, então fica de fora.

O segundo: o serviço não responde de fora. O log não consegue me dizer isso, porque um serviço que parou não escreve nada.

O terceiro é sobre os dados: uma vez por dia, uma consulta compara cada saldo com a soma das movimentações dele. Uma diferença quer dizer que algo escreveu fora do caminho que conhecemos.

Recuso "o processador está em 80%". Ele ajuda em um diagnóstico, em uma página que eu abro, mas sozinho não diz que alguém perdeu algo. Os limites dependem das horas da loja e de quem atende. Depois de um mês olho de novo: um alerta que não levou ninguém a agir é mudado ou removido.

**Rubrica**

- Aceita um alerta só quando alguém é prejudicado e uma pessoa pode agir agora
- Vigia o serviço de fora, porque um serviço parado não escreve log
- Separa uma regra que recusa de uma falha
- Recusa um alerta só sobre a máquina, e revê os que existem

**Aulas:** [Logs que respondem perguntas](../../../modules/m08/logs-that-answer-questions/README.pt-BR.md), [Diagnosticar uma falha](../../../modules/m08/diagnosing-a-failure/README.pt-BR.md), [Saldo e histórico](../../../modules/m03/balance-and-history/README.pt-BR.md)

## Questão 21

**A página de saldos fica lenta nas horas cheias, e alguém quer um cache na frente dela. O que você pergunta antes de dizer sim?**

Minha primeira pergunta é por que ela está lenta, porque um cache esconde a causa. Nas horas cheias suspeito de uma espera e não de um cálculo: uma trava, ou nenhuma conexão livre. Olho a duração nos logs e o que o banco está esperando. Se uma consulta lê linhas demais, uma consulta melhor ou um índice resolve.

A segunda pergunta é quão velho o número pode ser. Para uma página que ajuda a decidir o que comprar, um minuto serve. Para a venda não: a decisão precisa ler a linha real. Então um cache nunca entra no caminho que escreve.

A terceira é quem tira o valor antigo. Um tempo de vida curto é simples, com um erro pequeno. Apagar a entrada a cada venda parece exato, e falha quando o serviço para entre o commit e a remoção.

Se medimos, a consulta já está boa e a página pode ter um minuto de atraso, digo sim, com esse limite escrito e um jeito de desligar.

**Rubrica**

- Procura a causa com uma medição antes de aceitar
- Pergunta quão velho o número pode ser, para cada uso
- Deixa o cache fora da decisão que escreve
- Diz como o valor antigo sai, e o que pode dar errado

**Aulas:** [Saldo e histórico](../../../modules/m03/balance-and-history/README.pt-BR.md), [Índices com evidência](../../../modules/m03/indexes-with-evidence/README.pt-BR.md), [Escolher entre alternativas](../../../modules/m02/choosing-between-options/README.pt-BR.md)

## Questão 22

**Um teste falha uma vez a cada vinte execuções, e a equipe executa o pipeline de novo até ficar verde. O que você faz?**

Trato como informação. Ou o teste depende de algo que ele não controla, ou o serviço tem um defeito que só aparece em alguma ordem. Repetir até ficar verde ensina todo mundo a ignorá-lo.

Primeiro faço falhar de propósito: executo só aquele teste muitas vezes, depois com os vizinhos. Então procuro o que decide o resultado. Os suspeitos de sempre são dados deixados por outro teste, uma pausa que adivinha um tempo, uma data perto da meia-noite, ou duas requisições que às vezes se encontram.

No meu projeto, um teste de vinte entregas só pegava a falta de uma trava quando as threads se encontravam. O conserto foi deixar o teste decidir a ordem: ele segura a linha, espera até o banco dizer que alguém está bloqueado, e só então continua.

Se não consigo consertar hoje, tiro o teste do caminho dos outros com uma issue, uma pessoa responsável e uma data, e digo qual risco fica sem teste até lá. Apagar, ou acrescentar repetições automáticas, só esconde a pergunta.

**Rubrica**

- Considera que o defeito pode estar no serviço e não no teste
- Reproduz a falha e procura o que decide o resultado
- Faz o teste controlar a ordem, os dados ou o tempo
- Tem um plano para hoje que não esconde o risco

**Aulas:** [Testar pedidos simultâneos](../../../modules/m06/testing-simultaneous-requests/README.pt-BR.md), [Avaliar a suíte](../../../modules/m06/judging-the-suite/README.pt-BR.md), [O pipeline do projeto](../../../modules/m07/the-project-pipeline/README.pt-BR.md)

## Questão 23

**Uma revisão de segurança de um serviço pequeno traz quinze achados, e você tem uma semana. Como você os ordena?**

Reescrevo cada achado como uma frase com uma pessoa dentro: quem conseguiria fazer o quê, e o que perderíamos. Vários costumam virar um só, como quatro rotas sem login.

Depois ordeno por três coisas: o dano, quão fácil é, e quem alcança isso hoje. Uma operação aberta para qualquer um na rede vem primeiro, antes de uma política de senhas perfeita. O lugar conta tanto quanto o defeito. O tráfego sem criptografia pode esperar enquanto o serviço responde só na minha máquina, e vira o primeiro item na véspera de sair dela.

Também olho o que uma mudança resolve. Pedir login no roteador inteiro fecha as abertas e a que alguém vai criar no mês que vem. Acrescento um teste que tenta cada operação, para o achado não voltar.

No fim da semana alguns itens continuam abertos. Escrevo cada um com o que acontece hoje e antes de qual evento precisa ser resolvido, e alguém do negócio aceita isso comigo.

**Rubrica**

- Transforma cada achado em uma pessoa, uma ação e uma perda
- Ordena por dano, facilidade e quem alcança hoje
- Prefere uma mudança que fecha uma classe inteira, com um teste
- Escreve o que fica aberto, até quando, e quem aceita

**Aulas:** [Revisão básica de segurança](../../../modules/m05/basic-security-review/README.pt-BR.md), [Quem pode fazer o quê](../../../modules/m05/who-may-do-what/README.pt-BR.md), [Revisão com rubrica](../../../modules/m08/review-with-a-rubric/README.pt-BR.md)

## Questão 24

**Quando você dividiria um serviço em dois, e o que perde no dia em que faz isso?**

Eu dividiria por um motivo que consigo nomear: duas equipes que travam as entregas uma da outra, uma parte com uma carga muito diferente, ou uma parte que precisa continuar quando a outra para. "O código está uma bagunça" não é um deles, porque a bagunça passaria a ter uma rede no meio.

O que perco primeiro é a transação. Hoje uma reserva entregue e a venda dela mudam juntas. Com as reservas em um serviço e o estoque em outro, um pode funcionar e o outro falhar, e preciso escrever o que acontece então: repetir com segurança ou compensar. Também perco a consulta simples que junta duas tabelas, e ganho duas entregas e um contrato entre eles.

Então o primeiro passo é dentro do mesmo serviço: módulos claros, uma direção para os imports, e nenhum módulo que leia as tabelas do outro. Se essa fronteira fica quieta, cortar ali é barato.

Para uma loja com dois depósitos e uma equipe, eu ficaria com um serviço, e anotaria o que me faria olhar de novo.

**Rubrica**

- Dá um motivo concreto para dividir, e recusa um fraco
- Cita a transação como a primeira perda, com um exemplo
- Tenta primeiro a fronteira dentro de um serviço
- Decide para o caso em questão e diz o que reabriria a decisão

**Aulas:** [Camadas e dependências](../../../modules/m02/layers-and-dependencies/README.pt-BR.md), [Dar nome ao domínio](../../../modules/m02/naming-the-domain/README.pt-BR.md), [Registros de decisões](../../../modules/m02/decision-records/README.pt-BR.md), [Transferências e transações](../../../modules/m04/transfers-and-transactions/README.pt-BR.md)

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../interviews/questions/README.pt-BR.md)
