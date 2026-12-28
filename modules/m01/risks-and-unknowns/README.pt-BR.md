# Riscos e incertezas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ordenar os riscos do projeto e reduzir o maior com um experimento pequeno

## Pré-requisitos

[Escopo e o que fica fora](../scope-and-non-goals/README.pt-BR.md). Para o experimento, o banco do M00 rodando, o ambiente ativo e o endereço definido em `STOCKHOUSE_DATABASE_URL`.

## Conceitos

Um plano é uma lista de coisas em que você acredita. Algumas estão erradas, e as caras são as que você descobre na última semana. Um **risco** é algo que pode acontecer e que custaria caro. Dê a ele duas palavras, alta, média ou baixa: uma para a **chance** e outra para a **perda**. Coloque primeiro os que têm as duas altas.

As palavras são um palpite, e tudo bem: elas servem para escolher o que fazer primeiro. Depois, cada risco precisa de uma resposta: algo que você vai fazer, e quando. "Tomar cuidado" não é uma resposta.

Às vezes a melhor resposta é um **experimento**: um programa pequeno que responde a uma pergunta e depois é jogado fora. Escreva a pergunta antes de executar, e o que cada resultado mudaria no plano. Um experimento que não pode mudar o plano é só diversão.

## Exemplos

O maior risco deste projeto já aconteceu uma vez: dois vendedores, um número. Mas isso foi com planilhas. A pergunta é: também acontece com o PostgreSQL, se o código lê o saldo e depois escreve o novo? Se não, o R3 é simples. Se sim, o plano precisa de um teste e de uma decisão antes que algo dependa disso.

O script [oversell.py](../../../practice/m01/risks-and-unknowns/oversell.py) está **errado de propósito**, então não copie o código dele para o seu serviço. Ele cria uma tabela com 5 unidades e inicia 20 vendedores. Cada um faz isto:

```python
    seen = connection.execute("SELECT quantity FROM oversell_experiment").fetchone()[0]
    time.sleep(pause)  # the seller talks to the customer
    if seen < 1:
        return False
    connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
    return True
```

Antes de continuar, escreva quantas vendas você espera. Depois, em `my-stockhouse`, execute. O comando é o mesmo no PowerShell:

```bash
python ../backend-capstone-study-guide/practice/m01/risks-and-unknowns/oversell.py
```

## Resultados esperados

Isto foi executado no Linux, com o PostgreSQL 17 em Docker:

```text
units before:          5
sellers at once:       20
sales accepted:        20
sold without stock:    15
balance in the table:  4
```

O risco é real. Quinze unidades foram vendidas e não existem, e nenhum erro apareceu. O saldo é ainda pior: diz 4, como se tivesse havido uma venda, porque os vendedores leram 5 e cada um escreveu 4 por cima do outro. O PostgreSQL fez exatamente o que foi pedido. O defeito está no intervalo entre ler e escrever.

O experimento não diz como resolver. Isso é assunto do M04. O que muda hoje é o plano: agora ele tem um teste para escrever, o Q1, e uma decisão para tomar.

## Erros comuns

Listar trinta riscos: ninguém lê, então fique com os quatro ou cinco que mudariam o que você faz. "O banco pode parar" sem uma resposta: diga o que a loja faz durante essa hora. Transformar o experimento em produto: ele não tem testes e foi escrito para quebrar. Confiar em uma execução que não mostra problema: defeitos simultâneos dependem do momento.

## Segurança

O script cria só a tabela `oversell_experiment` e apaga só essa tabela: no fim, e também no começo, caso uma execução interrompida a tenha deixado. Execute só no banco de prática. Nunca tente um experimento assim em um banco que alguém usa.

## Atividade guiada

1. Preveja as três últimas linhas para cada opção e só depois execute: `--sellers 1`, `--sellers 5` e `--pause 0`. Que resultado é o mais perigoso para Marina, e por quê?
2. Crie `docs/plan.md` com uma tabela de riscos: risco, chance, perda e resposta. Use os dois vendedores e mais três: o saldo pode discordar do histórico, a primeira contagem é digitada por pessoas, e Marina ainda não viu nada. Coloque em ordem.
3. Acrescente um risco do seu próprio projeto que não seja de código, com a resposta.

Compare com a [resposta](../answers/README.pt-BR.md#riscos-e-incertezas).

## Resumo

Ordene os riscos por chance e perda, e dê uma ação a cada um. Para o maior, um experimento pequeno hoje é mais barato que uma surpresa na última semana.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Escopo e o que fica fora](../scope-and-non-goals/README.pt-BR.md) · [Próxima: Fatias verticais](../vertical-slices/README.pt-BR.md)
