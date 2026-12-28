# Simulado de entrevista Senior: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Desenhe um pequeno serviço a partir de um pedido

"A perda está clara: dois professores, uma sala, um horário. A sala vazia é um segundo problema, e os alunos são um 'talvez', então eu os deixo de fora e escrevo por quê.

Minhas perguntas são as que mudam o desenho. As aulas começam em qualquer minuto, ou em blocos fixos? Elas se repetem toda semana? Quem pode cancelar a reserva de outra pessoa? O que a escola faz se o sistema parar por uma hora? Suponha as respostas: qualquer horário, quase sempre semanais, só a secretaria, e uma lista impressa na porta.

Os nomes: `room`, `teacher` e `booking`, com um início, um fim e um estado, `booked` ou `cancelled`. As operações: ver as reservas de um dia, reservar, cancelar. Uma reserva que não cabe recebe 409 e diz qual já está lá.

A regra que importa é que duas reservas de uma sala não se sobreponham. Perguntar primeiro e escrever depois tem uma brecha. O PostgreSQL tem uma restrição de exclusão exatamente para isso: mesma sala, intervalos de tempo que se sobrepõem, só para o estado `booked`. O outro jeito é travar a linha da sala antes da conferência. Escolho a restrição, porque ela também protege de um script feito à mão, e traduzo a recusa dela no 409. O preço é uma extensão, `btree_gist`, e uma regra que menos gente conhece. O fim não pertence ao intervalo, então das 10 às 11 e das 11 às 12 cabem.

As aulas semanais são uma decisão: eu registraria uma reserva para cada data, criadas juntas, em uma transação. Mudar uma aula fica fácil, e mudar o semestre inteiro dá mais trabalho. A hora é a do relógio na parede da escola, então guardo o fuso horário e testo uma mudança de horário.

A primeira fatia é uma sala, um dia, reservar e recusar, com o teste de dois professores ao mesmo tempo. A secretaria consegue ver isso em uma semana. Para as salas vazias, eu primeiro contaria: um botão 'o professor não veio' por um mês, antes de qualquer liberação automática. Deixo de fora os alunos, os pagamentos e as mensagens, cada um com um sinal para olhar de novo."

**Rubrica**

- Parte da perda e a separa dos desejos
- Faz poucas perguntas cujas respostas mudam o desenho, e declara suposições
- Protege a sobreposição contra duas requisições simultâneas, e compara dois jeitos
- Trata o tempo com cuidado: o limite entre duas aulas, a repetição ou o fuso horário
- Termina com uma primeira fatia que pode ser mostrada e uma lista do que fica de fora

## Etapa 2: Uma entrega que deu errado depois de uma migração

"Duas coisas deram errado, e eu as separo. A primeira é a ordem da entrega: o novo índice já está no banco, e a versão 1.0 não o conhece. Quando ela quebra a regra, o PostgreSQL recusa, e a 1.0 não tem resposta para isso, então dá 500. `/ready` diz sim porque procura tabelas e colunas, e nenhuma falta.

A segunda é pior: a própria regra. Um pedido com lâmpadas e cabos é trabalho comum, e o índice aceita só uma linha para cada referência. Então terminar a entrega não resolve. O 500 viraria um 409 educado, e o cliente continuaria sem os cabos.

Nos próximos dez minutos, eu paro a troca e aviso as lojas: 'anotem o segundo produto no papel, o primeiro está registrado'. Depois coloco a 1.0 de volta na cópia que tem a 1.1, e só então removo o índice. A ordem importa: a 1.1 cita o índice no `ON CONFLICT`, e sem ele toda reserva ali falharia. Com a 1.0 em todas, remover um índice não perde nenhuma linha, e as reservas funcionam como ontem. Confiro com um pedido real de dois produtos, e não com `/ready`.

O banco então diz 0005 e o índice não está lá, então anoto isso agora. A correção é uma nova migração, 0006, que aceita as duas situações. Não edito a 0005, porque um banco já a rodou.

Amanhã, pergunto ao cliente para que servia a regra. Provavelmente para o mesmo produto duas vezes em um pedido, por dois cliques. Aí o índice tem a referência, o produto e o depósito. As linhas antigas são procuradas antes da entrega. E o código que entende a recusa sai uma versão antes do índice. Na revisão, procuro o que deixou isso passar: nenhum exemplo da regra tinha um pedido com dois produtos, e nenhum teste rodou a versão antiga com as novas tabelas. Eu não procuraria quem fez."

**Rubrica**

- Explica o 500: a versão antiga encontra uma regra que não conhece
- Percebe que a própria regra está errada, então seguir em frente não ajuda
- Coloca o código antigo de volta antes de o índice sair, e diz que nenhuma linha se perde
- Diz às lojas o que fazer enquanto isso e confere com um caso real
- Muda o processo, com uma nova migração e uma ordem melhor, sem culpar uma pessoa

## Etapa 3: A lista lenta

"As duas propostas podem estar certas, e nenhuma diz o que está lento. A palavra que me ajuda é 'sábados'. Algo é diferente nesse dia: mais gente, mais vendas ou uma tarefa que roda na mesma hora.

Começo pelo log, que tem a rota e os milissegundos de cada requisição. Só essa lista está lenta, ou tudo? Se tudo está lento, a consulta não é a causa, e olho para as conexões, o processador e o que mais roda naquela máquina. Se só a lista está lenta, rodo `EXPLAIN (ANALYZE, BUFFERS)` em uma cópia com a quantidade real de linhas, porque um plano com dez produtos não diz nada.

Eu olharia para dois suspeitos. Um são requisições que esperam por uma conexão, porque cada cópia do serviço tem um número pequeno delas. Aí a consulta é rápida, e a requisição é lenta. O outro é uma soma sobre reservas que cresceram, o que um índice ou uma página menor resolve.

O cache é o meu último passo e não o primeiro. Ele mostraria quantidades velhas no dia mais movimentado, exatamente quando elas importam, então o cliente teria de aceitar isso. O servidor maior é honesto quando a medição mostra uma máquina realmente cheia, e custa dinheiro todo mês.

No fim da tarde, quero um número de antes, uma mudança e um número de depois, ou uma frase clara: 'ainda não sei, e no sábado esta medição vai nos dizer'. Eu também perguntaria quão rápido é suficiente. Um segundo pode estar bom."

**Rubrica**

- Usa a diferença entre os dias como primeira pista
- Separa uma consulta lenta de uma requisição que espera
- Mede com dados realistas antes de escolher
- Diz o preço do cache e o do servidor maior
- Define o que é rápido o bastante, e o que se informa no fim da tarde

## Etapa 4: Uma mudança grande e uma data próxima

"Eu conversaria antes de escrever. Quarenta comentários em uma tela ensinam menos que meia hora juntos. Eu começaria pelo que está bom, algo concreto, e depois diria o objetivo: 'na sexta quero que nós dois durmamos bem depois desta entrega'.

Depois dividimos. As renomeações vão para uma mudança própria, que se revisa em dez minutos. O resto são umas 700 linhas, e peço primeiro a parte com a regra principal. É ali que um erro custa dinheiro ao cliente, então é ali que leio cada linha.

Para o teste que falta, eu não o escreveria por conta própria à noite. Escrevemos juntos na quinta de manhã: eu mostro como o teste segura a linha, e a pessoa escreve o caso. Se falhar, achamos o defeito dois dias antes do cliente.

Se não couber até sexta, aviso o cliente na quinta e não na sexta, com uma parte menor que está pronta. A data é responsabilidade minha e não da pessoa Junior. O teste da regra não é o que cortamos.

E olho para a minha parte. Uma mudança de 1.400 linhas significa que ninguém olhou durante dias. Da próxima vez, peço uma primeira mudança pequena no segundo dia, e digo isso como regra da equipe, não como castigo para uma pessoa."

**Rubrica**

- Conversa com a pessoa, e começa por algo concreto que está bom
- Divide a mudança para a parte arriscada receber a atenção
- Mantém o teste da regra principal, e ensina enquanto o escreve
- Avisa o cliente cedo, com algo menor a oferecer
- Muda o jeito de trabalhar, e assume uma parte da responsabilidade

## Etapa 5: Abrir o serviço para fora

"Primeiro pergunto o que precisam em casa. Se for só olhar as quantidades, posso abrir a leitura e deixar as vendas dentro da loja, e isso muda muito o risco.

Antes de segunda, quatro coisas. HTTPS, com um proxy na frente do serviço, porque hoje uma senha atravessa a rede legível. Um limite para logins errados, porque lá fora qualquer um pode tentar. As contas de prática e a senha pública não podem existir lá, e o serviço já se recusa a iniciar com essa senha. E o banco e as páginas de administração ficam fechados para fora: só a porta do proxy se abre. Eu conferiria com um celular fora da loja, e não só lendo a configuração.

Os próximos podem esperar algumas semanas, com data: um segundo fator para a gerência, alertas quando muitos logins falham, e um jeito de cada pessoa trocar a senha sem ajuda.

Um celular perdido eu trato agora, porque vai acontecer: o token termina em uma hora, e desativar a pessoa o interrompe na hora. Alguém na loja precisa saber fazer isso, ou para quem ligar.

Se não couber, eu digo: 'Na segunda, a equipe consegue ver as quantidades em casa. Vender de casa vem uma semana depois, porque hoje alguém poderia ler uma senha no caminho e vender em nome de Ana. Se você precisa das vendas na segunda, posso abrir para duas pessoas, em celulares que nós preparamos.'

Ela decide do que a loja precisa. A minha parte é dizer o risco em uma frase que ela entenda, e não abrir em silêncio."

**Rubrica**

- Pergunta o que é preciso em casa e tenta abrir menos
- Coloca o tráfego cifrado e o limite de tentativas antes de segunda
- Fecha tudo o que não precisa responder lá fora, e confere de fora
- Separa o que pode esperar, com data e razão
- Explica o risco a Marina com as palavras dela e oferece um passo menor

**Aulas:** [Escrever requisitos](../../../../modules/m01/requirements/README.pt-BR.md), [Escolher entre alternativas](../../../../modules/m02/choosing-between-options/README.pt-BR.md), [Regras no banco](../../../../modules/m03/rules-in-the-database/README.pt-BR.md), [Índices com evidência](../../../../modules/m03/indexes-with-evidence/README.pt-BR.md), [Pedidos simultâneos](../../../../modules/m04/simultaneous-requests/README.pt-BR.md), [Revisão básica de segurança](../../../../modules/m05/basic-security-review/README.pt-BR.md), [Voltar uma versão](../../../../modules/m07/going-back/README.pt-BR.md), [Quando migrar](../../../../modules/m07/when-to-migrate/README.pt-BR.md), [Diagnosticar uma falha](../../../../modules/m08/diagnosing-a-failure/README.pt-BR.md), [Revisão com rubrica](../../../../modules/m08/review-with-a-rubric/README.pt-BR.md)

---

[Guia](../../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../../interviews/mocks/senior/README.pt-BR.md)
