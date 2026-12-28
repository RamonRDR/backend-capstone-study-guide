# Quiz Senior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escreva suas respostas antes de abrir a página de respostas. Compare de forma exata: uma letra, verdadeiro ou falso, ou o texto.

## Questão 1

Quatro cópias do serviço rodam atrás de um só endereço. Para aliviar o PostgreSQL, alguém propõe que cada cópia guarde a quantidade disponível de cada produto na própria memória por 30 segundos. Onde isso é aceitável?

- **A.** Na lista e na venda, porque o `CHECK` da tabela barra qualquer saldo abaixo de zero.
- **B.** Só na lista, se Marina aceitar um número velho, enquanto a venda ainda lê a linha travada.
- **C.** Na lista e na venda, se cada cópia apagar o seu número depois de cada venda que registra.
- **D.** Em lugar nenhum, porque um número guardado fora do banco nunca pode ser mostrado a uma pessoa.

## Questão 2

Uma tabela grande tem linhas antigas que quebram uma nova regra. Verdadeiro ou falso: depois do comando abaixo, o PostgreSQL também aceita linhas novas que quebram a regra, até alguém rodar `VALIDATE CONSTRAINT`.

```sql
ALTER TABLE shelf ADD CONSTRAINT not_below_zero CHECK (units >= 0) NOT VALID;
```

- Verdadeiro
- Falso

## Questão 3

O Norte tem 25 lâmpadas. Duas pessoas vendem 10 no mesmo momento, cada uma com o mesmo `UPDATE` único na própria transação, no nível padrão do PostgreSQL. A segunda espera, porque a primeira segura a linha. Que quantidade o segundo `UPDATE` devolve depois da primeira confirmação?

```sql
UPDATE balances SET quantity = quantity - 10
WHERE product_id = 1 AND warehouse_id = 1 AND quantity >= 10
RETURNING quantity;
```

## Questão 4

Marina decide que, um ano depois de uma pessoa sair da Lumen, o nome dela não deve mais aparecer. Ela ainda quer saber quais movimentações foram feitas pela mesma pessoa. O histórico aponta para `users` por `user_id`. Qual mudança dá as duas coisas?

- **A.** Apagar a linha da pessoa em `users`, com a opção que também apaga o que aponta para ela.
- **B.** Colocar `NULL` no `user_id` das movimentações da pessoa, e depois apagar a linha em `users`.
- **C.** Apontar as movimentações de todos os que saíram para um só usuário, chamado `former`.
- **D.** Manter a linha e o `id` dela, e trocar o `username` por um neutro, como `former-7`.

## Questão 5

Uma migração preenche uma nova coluna em 3 milhões de movimentações com um só `UPDATE`. O teste dela parte da versão mais antiga, com 5 linhas, e passa. A loja vai continuar vendendo durante a migração. Que risco esse teste não mostra?

- **A.** Quanto tempo as travas duram, e quais requisições esperam nesse meio-tempo.
- **B.** Se as linhas antigas mantêm os seus valores depois da mudança.
- **C.** Se a nova coluna tem o tipo que os modelos descrevem.
- **D.** Se metade das linhas fica mudada quando o `UPDATE` falha.

## Questão 6

Em uma release, um job constrói a imagem, inicia e testa. O job seguinte constrói de novo a partir do mesmo commit, com a base e os pacotes fixados, e publica essa segunda imagem. Está tudo verde. O que ainda não foi provado?

- **A.** Que os pacotes da segunda imagem têm as versões que a equipe escolheu.
- **B.** Nada: o mesmo commit com partes fixadas dá a mesma imagem, byte por byte.
- **C.** Que a imagem publicada inicia, porque ninguém nunca rodou exatamente aquela.
- **D.** Que o código dentro da segunda imagem é o do commit que tem a tag.

## Questão 7

Depois de cada venda, o programa de contabilidade da Lumen deve receber uma mensagem por HTTP. Uma venda nunca pode se perder lá, mesmo que um dos dois programas pare. A contabilidade aceita mensagens repetidas com o mesmo número. Qual desenho cumpre essa promessa?

- **A.** Chamar a contabilidade dentro da transação da venda, com um limite de 2 segundos.
- **B.** Escrever a mensagem em uma tabela junto com a venda, e outro processo a envia até dar certo.
- **C.** Chamar a contabilidade logo depois da confirmação, porque aí a venda já é certa.
- **D.** Iniciar uma thread que envia a mensagem, para que quem vende não espere por ela.

## Questão 8

O Stockhouse vai responder fora da loja, com HTTPS e três cópias do serviço. Hoje nada conta os logins errados. Qual primeira proteção atrasa quem tenta adivinhar senhas, sem dar a essa pessoa um jeito de deixar ana sem trabalhar?

- **A.** Desativar uma conta depois de 5 senhas erradas, até alguém da gerência reabrir.
- **B.** Contar os logins errados na memória de cada cópia, e bloquear por um minuto.
- **C.** Aumentar o custo do hash até cada login levar cerca de cinco segundos.
- **D.** Contar por conta e por origem em um lugar comum, com esperas que crescem e acabam.

## Questão 9

Marina diz: "Se o computador quebrar, conseguimos digitar de novo uma hora de papel. Uma manhã inteira seria demais." Qual plano para as cópias do banco atende a isso, com prova?

- **A.** Uma cópia toda noite em outra máquina, e uma restauração já ensaiada e cronometrada.
- **B.** Uma cópia a cada 30 minutos no mesmo disco, com um alerta quando alguma falha.
- **C.** Uma cópia a cada 30 minutos em outra máquina, e uma restauração já ensaiada e cronometrada.
- **D.** Um segundo PostgreSQL que repete cada mudança na hora, no lugar de qualquer cópia.

## Questão 10

A tabela `products` tem três linhas, com os `id` 1, 2 e 3, e a coluna `id` dela é `GENERATED ALWAYS AS IDENTITY`. `LAMP-E27` é uma delas, e ninguém mais usa a tabela. Que `id` o último comando devolve?

```sql
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again') ON CONFLICT DO NOTHING;
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again') ON CONFLICT DO NOTHING;
INSERT INTO products (sku, name) VALUES ('PLUG-3', 'Plug, 3 pins') RETURNING id;
```

## Questão 11

Você revisa esta mudança na função `once`, cujo `work` faz a operação inteira. Quem escreveu diz: "agora uma requisição recusada também guarda a resposta, então repetir fica mais barato". `work` lança `Refusal`, e a transação está em volta de `once`. Qual é o efeito mais grave?

```diff
-    answer = work()
+    try:
+        answer = work()
+    except rules.Refusal as refusal:
+        answer = {"refused": refusal.detail}
```

- **A.** Duas requisições com a mesma chave fazem o trabalho, porque a primeira não espera mais.
- **B.** Uma transferência recusada pode manter a metade já escrita, porque nenhuma exceção a desfaz.
- **C.** A tabela de chaves cresce mais rápido, porque as requisições recusadas agora deixam uma linha nela.
- **D.** As linhas ficam travadas para sempre, porque a transação nunca descobre que o trabalho falhou.

## Questão 12

A versão 1.1 foi entregue hoje de manhã, com uma nova operação. Três cópias rodam atrás de um só endereço. Desde então, cerca de uma em cada três requisições à nova operação responde 404, e as outras funcionam. O código não tem nenhum defeito que você consiga reproduzir. Que evidência você procura primeiro?

- **A.** A versão que cada cópia informa em `GET /health`, perguntada uma por uma.
- **B.** O plano das consultas da nova operação, com `EXPLAIN`.
- **C.** O número da última migração, na tabela `alembic_version`.
- **D.** A resposta de `GET /ready` no endereço comum, repetida muitas vezes.

---

[Guia](../../docs/localized/README.pt-BR.md) · [Respostas](../../quizzes/senior/answers/README.pt-BR.md)
