# Simulado de entrevista Junior: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Apresente um serviço que você construiu

"O Stockhouse é o estoque de uma empresa fictícia com dois depósitos. A gerente tinha vendido 12 lâmpadas que não existiam, porque duas pessoas olharam a mesma planilha. Então o serviço tem uma promessa principal: o que sai estava mesmo disponível. É uma API em FastAPI com PostgreSQL. Ela registra compras, vendas, transferências e unidades separadas, e todo número pode ser explicado pelo histórico.

A parte mais difícil foi a venda por duas pessoas ao mesmo tempo. Minha primeira versão passava em todos os testes, porque os testes enviavam uma requisição por vez. Escrevi um que faz duas requisições se encontrarem, vi falhar, e só então corrigi com uma trava na linha do saldo.

Ele não prova que o serviço aguenta muitos usuários, porque nunca medi isso, nem como eu trabalho em equipe, porque fiz por conta própria, com um guia. O que dá para conferir é o README, os testes e uma página que diz o que ainda falta, como HTTPS."

**Rubrica**

- Começa pelo problema do cliente, antes de qualquer tecnologia
- Conta uma dificuldade como história: o que falhou, como foi visto, o que mudou
- Diz pelo menos uma coisa que o projeto não prova
- É honesto sobre a ajuda recebida e cita algo que pode ser conferido
- Termina em três minutos, sem passar por todas as rotas

## Etapa 2: Leia uma função

"Para `NORTH` ela responde 90, e está certo. Para `EAST` não há linha nos saldos, e a soma de nenhuma linha em SQL é `NULL` e não 0, então `units` é `None` e o cliente recebe `null`. Para `WEST` o resultado é exatamente o mesmo, e isso me preocupa mais: um depósito vazio e um erro de digitação ficam iguais.

Eu faria duas coisas. Primeiro, procurar o depósito e recusar com `NotFound` quando ele não existe, para a rota responder 404. O projeto já tem `warehouse_id` para isso. Depois colocaria `func.coalesce` em volta da soma, para um depósito vazio dar 0.

Eu escreveria três testes, um para cada caso, e veria os dois últimos falharem antes da mudança. Também perguntaria se somar lâmpadas e metros de cabo faz sentido para quem pediu esse número. Talvez a pessoa precise de uma linha para cada produto."

**Rubrica**

- Responde 90 para o primeiro caso e explica que a soma de nenhuma linha é `NULL`
- Percebe que um depósito vazio e um código desconhecido dão a mesma resposta
- Recusa o código desconhecido com 404 e dá 0 para o vazio
- Cita um teste para cada um dos três casos
- Lê o código em voz alta antes de propor uma mudança

## Etapa 3: Duas pessoas venderam a última unidade

"As duas requisições leram 1 antes que qualquer uma escrevesse. Cada uma estava certa com o que tinha lido, e as duas escreveram 0. O saldo nem parece estranho, então a loja descobre na prateleira. A transação não ajuda aqui: ela faz as escritas de uma requisição andarem juntas, mas não faz outra requisição esperar.

Eu leria a linha com `SELECT ... FOR UPDATE`, dentro da mesma transação. A primeira requisição segura a linha até a confirmação. A segunda espera um instante, lê 0 e é recusada. A pessoa vê 'unidades insuficientes, 0 disponíveis', com o status 409, e pode dizer algo verdadeiro ao cliente.

Eu não usaria uma trava em Python, porque uma segunda cópia do serviço não a veria. O custo é que as vendas da mesma lâmpada formam uma fila, então a transação precisa ser curta. E eu escreveria um teste que segura a linha, envia a segunda venda e espera até o banco dizer que ela está bloqueada. Enviar duas requisições juntas e torcer para se encontrarem prova pouco."

**Rubrica**

- Explica a ordem: as duas leram antes que uma escrevesse
- Diz por que a transação sozinha não evita isso
- Propõe uma proteção no banco, e não na memória de um processo
- Descreve o que a segunda pessoa vê, com um número que ajuda
- Cita um custo da escolha ou um jeito de prová-la

## Etapa 4: Uma frase que não está clara

"A palavra que eu não entendo é 'velhos'. Pode ser um produto que está na prateleira há muito tempo, um que ninguém compra ou um que o fornecedor não fabrica mais. Cada um é uma consulta diferente, e o último nem está nos dados. Então eu começaria com: 'me conte da última vez em que um produto velho foi um problema'. Um caso real costuma responder três perguntas de uma vez.

Depois eu perguntaria o que fariam com o aviso: baixar o preço, devolver, parar de comprar? E quem lê, e com que frequência? Se uma pessoa decide uma vez por mês, uma lista basta, e ninguém precisa de mensagens todo dia.

Depois da conversa, eu escreveria duas ou três frases com um exemplo, como 'nenhuma venda nos últimos 90 dias, com unidades em algum depósito', e mandaria de volta para confirmar. Eu não começaria o código enquanto o número 90 fosse só um palpite meu."

**Rubrica**

- Encontra a palavra com mais de um sentido e dá pelo menos duas leituras
- Pergunta sobre um caso real ou sobre a decisão por trás do aviso
- Não usa palavra técnica nas perguntas
- Devolve um exemplo escrito para ser confirmado antes do código

## Etapa 5: Sexta-feira, cinco da tarde

"Primeiro eu leria a falha, porque a segunda execução não explicou a primeira. Eu copiaria a mensagem para uma issue antes que ela sumisse. Depois gastaria pouco tempo, digamos vinte minutos, em duas perguntas: também falha sem a minha mudança, se eu repetir várias vezes? E depende do tempo, da ordem ou de duas requisições que se encontram?

Se falha em `main` também, minha mudança não é a causa, e eu diria isso com a evidência, não com 'passou na segunda vez'. Se eu não conseguir saber, esperaria até segunda, já que ninguém perde nada sem essa mudança em um fim de semana. Se alguém precisasse dela hoje, eu explicaria o que sei e o que não sei a quem decide. Ainda estou aprendendo a julgar isso, então pediria ajuda cedo e não às sete."

**Rubrica**

- Lê e guarda a primeira falha antes de qualquer coisa
- Confere se também acontece sem a mudança
- Compara o que se perde esperando com o que se perde com um erro
- Diz com clareza o que sabe e o que não sabe, e pede ajuda

**Aulas:** [O que é um capstone](../../../../modules/m00/what-is-a-capstone/README.pt-BR.md), [Fazer as perguntas certas](../../../../modules/m01/asking-the-right-questions/README.pt-BR.md), [Consultas para perguntas reais](../../../../modules/m03/queries-for-real-questions/README.pt-BR.md), [Pedidos simultâneos](../../../../modules/m04/simultaneous-requests/README.pt-BR.md), [Um plano de testes por risco](../../../../modules/m06/a-test-plan-by-risk/README.pt-BR.md), [A demonstração](../../../../modules/m08/the-demonstration/README.pt-BR.md)

---

[Guia](../../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../../interviews/mocks/junior/README.pt-BR.md)
