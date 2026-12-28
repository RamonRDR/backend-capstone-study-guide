# Expiring Reservations

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Dar um prazo às reservas e devolver o estoque uma vez só, mesmo com pedidos simultâneos.

**Nível:** Mid-level · **Tempo:** 5-8 horas · **Antes:** [Testar pedidos simultâneos](../../modules/m06/testing-simultaneous-requests/README.pt-BR.md)

## Contexto

A primeira versão deixou uma coisa de fora de propósito: "Liberação automática de produtos separados. Rever se reservas esquecidas travarem vendas". Agora aconteceu. A Marina escreve: "No sábado eu tinha 12 lâmpadas na prateleira e não podia vender nenhuma, porque todas estavam separadas para pessoas que nunca vieram. Normalmente elas vêm em dois dias. Depois disso, as lâmpadas deviam ficar livres sozinhas."

"Sozinhas" é a parte difícil. Em um certo segundo alguma coisa muda, e ninguém enviou uma requisição. Você decide **quando a expiração acontece** no seu sistema. E nesse mesmo segundo um cliente pode estar no balcão com o dinheiro.

## Requisitos

1. `POST /reservations` aceita um `hours` opcional, um número inteiro de 1 a 168, e 48 quando ele falta. A resposta dele e `GET /reservations/{id}` têm um campo novo, `expires_at`.

2. Quando `expires_at` passa, as unidades ficam disponíveis na hora: nas listas de produtos e de saldos, e para uma venda, uma transferência e uma nova reserva. Isso não depende de um comando que alguém precisa executar. O histórico não recebe nenhuma linha, porque nenhuma unidade se moveu.

3. A partir desse momento, `GET /reservations/{id}` diz `expired` em `state`. `deliver` e `release` respondem 409, `/problems/reservation-closed`, com o mesmo `state`, e não mudam nada.

4. Quando uma entrega espera pela linha da reserva e o prazo passa nesse meio-tempo, a entrega é recusada. O que conta é o momento em que ela obtém a linha, e não o momento em que começou a esperar. Do mesmo modo, uma venda que espera pelo saldo recebe as unidades cujo prazo passou nesse meio-tempo.

5. Para os relatórios, `python -m app.expire` escreve `expired` na coluna `state` das reservas abertas cujo prazo passou e mostra, por exemplo, `3 reservations expired.` Ele chama `stock.expire_reservations(engine)`, que devolve o número. Cada reserva é contada uma vez, e uma que está sendo entregue ao mesmo tempo nunca é sobrescrita.

6. A migração acrescenta `reservations.expires_at`, nunca vazia. As reservas abertas de hoje recebem 48 horas a partir do momento da migração, e uma reserva que a versão 1.0 gravar depois dela também recebe 48 horas. Enquanto nenhuma linha está `expired`, o `downgrade` funciona e mantém todas as reservas.

7. Os seus testes ficam em `tests/test_expiry.py`, e nenhum espera o tempo passar. Um registro de decisão em `docs/decisions` compara pelo menos três momentos para a expiração, com o custo de cada um.

## Início

Em um terminal com o ambiente e as duas variáveis do seu Stockhouse, a partir da pasta do guia:

```bash
python practice/exercise.py start m09/expiring-reservations ../expiring-reservations
cd ../expiring-reservations
git init
git add -A
git commit -m "chore: start the project"
```

Para experimentar à mão, dê ao projeto um esquema só dele, como você fez com o `lab` em [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md), para que as migrações dele nunca cheguem aos dados do seu `my-stockhouse`. No Bash:

```bash
python tools/sql.py "CREATE SCHEMA expiry"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dexpiry"
python -m alembic upgrade head
python -m app.seed
```

No PowerShell, a segunda linha é `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dexpiry"`. Copie o `call.py` do seu `my-stockhouse` para enviar requisições. Quando quiser verificar o trabalho, volte à pasta do guia:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/expiring-reservations ../expiring-reservations
```

Escreva primeiro o registro de decisão. Depois procure `OPEN` em `app/`: cada lugar que soma o que está separado precisa mudar, e esquecer um deles dá uma tela e uma venda que discordam. Para fazer o tempo passar em um teste ou à mão, mude a linha:

```bash
python tools/sql.py "UPDATE reservations SET expires_at = now() WHERE id = 1"
```

## O que o verificador vê

Ele muda `expires_at` nas linhas e olha todos os lugares onde unidades aparecem ou saem. Para as requisições que se encontram, ele mesmo segura a linha da reserva ou a do saldo, pergunta ao PostgreSQL se a sua requisição está esperando e só então deixa o prazo passar, então a ordem nunca depende de sorte. Também migra dados antigos, grava uma reserva como a versão 1.0 e volta atrás. No fim executa `tests/test_expiry.py` e `tests/test_stock.py`.

Ele não julga o seu registro de decisão, nem se a definição de "separado" existe em um lugar ou em quatro. Não sabe dizer se 48 horas está certo para a Marina. Use a rubrica antes da [solução](solution/README.pt-BR.md).

## Rubrica

| Ponto | 0: falta | 1: com furos | 2: sólido |
|---|---|---|---|
| Decisão | Só a opção escolhida | Três opções, sem os custos | Três opções, o que cada uma mostra quando uma tarefa para, e quando rever |
| Uma definição | A condição foi copiada, e uma cópia é diferente | Foi copiada igual em todo lugar | Tem um nome e um lugar |
| Requisições que se encontram | Não foram consideradas | Protegidas, com um teste que dorme | Protegidas, com um teste que decide a ordem e que você viu falhar |
| Entrega | Clientes antigos perdem as unidades no primeiro dia | Ninguém perde unidades, e a volta não foi estudada | O plano diz até quando dá para voltar e o que fecha o caminho |

## Extensões

1. O cliente liga: "Vou amanhã, por favor espere". Acrescente uma operação que prorroga uma reserva. E se ela chegar um segundo tarde demais?
2. A Marina quer ligar para as pessoas cuja reserva termina hoje. De que o serviço precisa, e o que ele não deveria guardar?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Defect from an Issue](../defect-from-an-issue/README.pt-BR.md) · [Próximo: Repeatable CSV Import](../repeatable-csv-import/README.pt-BR.md)
