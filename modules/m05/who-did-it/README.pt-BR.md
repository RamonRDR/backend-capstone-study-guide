# Registrar quem fez

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Registrar quem mudou o estoque na mesma transação da mudança

## Pré-requisitos

[Segredos do serviço](../secrets-of-the-service/README.pt-BR.md), com os vazamentos plantados desfeitos e todos os testes passando.

## Conceitos

O serviço recusa uma correção de quem vende, mas a segunda metade do pedido da Marina continua aberta: "quero saber quem corrigiu". O histórico tem a mudança e o momento, e nenhum nome.

Quatro decisões:

- **A autoria é uma coluna da movimentação**, `user_id`, escrita pelo mesmo `INSERT`. Ela está na transação da mudança, então não há mudança sem autoria nem autoria de uma mudança que não aconteceu. Uma linha de log ficaria fora da transação e poderia discordar.
- **A pessoa vem do token**, nunca do corpo. O que o cliente escreve sobre si mesmo não é evidência.
- **Linhas antigas ficam vazias.** Ninguém registrou quem as fez. Um usuário chamado "desconhecido" pareceria um fato, e `NULL` diz a verdade.
- **Só gerentes veem os nomes**, no campo `by`, porque a Marina disse que quem vende não precisa deles.

Uma reserva precisa de dois nomes, `created_by` e `closed_by`, porque uma pessoa pode separar e outra entregar.

## Exemplos

As colunas vieram com a migração 0004. Traga os testes completos de acesso e veja três falharem com `python -m pytest -q tests/test_access.py`:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_access.py tests/test_access.py
```

Em `app/stock.py`, `change_balance` recebe a pessoa e escreve a autoria. Toda movimentação passa por aqui, então um lugar basta:

```python
def change_balance(session: Session, person: Person, sku: str, code: str, change: int, reason: str) -> tuple[int, int]:

    # and at the end of the same function
    movement = session.scalar(insert(Movement).values(
        product_id=product, warehouse_id=warehouse, change=change, reason=reason, user_id=person.id).returning(Movement.id))
```

Em `record_movement`, passe a pessoa adiante. A chave também pertence a quem a enviou, então outra pessoa que a repita não recebe a resposta guardada:

```python
        movement, balance = change_balance(session, person, sku, warehouse, change, reason)

        return once(session, key, {"by": person.id, "movement": [sku, warehouse, reason, quantity]}, work)
```

Em `app/catalog.py`, importe `User` de `app.models` e `MANAGER` de `app.rules`. A função `list_movements` recebe `role: str` depois de `engine` e começa assim:

```python
    columns = [Movement.id, Warehouse.code.label("warehouse"), Movement.change, Movement.reason, Movement.created_at]
    if role == MANAGER:
        columns.append(User.username.label("by"))
    with transaction(engine) as session:
        query = (select(*columns).join(Warehouse, Warehouse.id == Movement.warehouse_id)
                 .outerjoin(User, User.id == Movement.user_id)
                 .where(Movement.product_id == product_id(session, sku)))
```

O `outerjoin` mantém as movimentações sem autoria. O resto repete o mesmo passo em transferências, reservas e rotas. Faça um commit, copie os três arquivos e leia o que o `git diff` mostra antes de aceitar:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/app/stock.py app/stock.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/catalog.py app/catalog.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/routes.py app/routes.py
git diff app
python -m pytest -q
```

Reinicie o serviço. Ana vende, Marina corrige, e Ana tenta vender demais:

```bash
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=2
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=500
python call.py marina GET "/products/LAMP-E27/movements?limit=3"
python call.py ana GET "/products/LAMP-E27/movements?limit=1"
```

## Resultados esperados

A suíte termina com `151 passed`, contando o seu `tests/test_secrets.py`. As três últimas respostas, no Linux com PostgreSQL 17 em Docker:

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"19 units of LAMP-E27 are available in NORTH.","available":19}
200 {"items":[{"id":16,"warehouse":"NORTH","change":-1,"reason":"correction","created_at":"2026-12-28T02:21:26.152454Z","by":"marina"},{"id":15,"warehouse":"NORTH","change":-2,"reason":"sale","created_at":"2026-12-28T02:21:25.872797Z","by":"ana"},{"id":14,"warehouse":"NORTH","change":-1,"reason":"sale","created_at":"2026-12-28T02:21:22.043211Z","by":null}],"next":14}
200 {"items":[{"id":16,"warehouse":"NORTH","change":-1,"reason":"correction","created_at":"2026-12-28T02:21:26.152454Z"}],"next":16}
```

A venda recusada não deixou linha nem autoria. Marina vê nomes, e `null` na movimentação de antes desta aula. Ana vê a mesma correção sem o campo `by`. O campo está ausente: um `null` ali diria "antes do login", o que é falso.

## Erros comuns

Tornar `user_id` obrigatório na migração: o PostgreSQL recusa, porque as linhas antigas não têm valor, e a saída fácil é inventar um. Usar `join` no lugar de `outerjoin`: as movimentações antigas somem da lista de quem gerencia. Copiar o nome de usuário para a movimentação: se o nome muda, o histórico tem dois nomes para uma pessoa.

## Segurança

Este registro diz que conta agiu, não que mão estava no teclado. Uma senha compartilhada tira o valor dele, então cada pessoa precisa da sua. Ele também não cobre quem escreve SQL direto no banco. E voltar da migração 0004 apaga todas as autorias.

## Atividade guiada

1. Ana sai da loja. Preveja o que cada comando faz, execute e depois leia o histórico como marina. O que `by` mostra na venda da Ana?

```bash
python tools/sql.py "DELETE FROM tokens; DELETE FROM users WHERE username = 'ana'"
python -m app.users disable ana
```

2. Liste as correções com a autoria, usando a consulta abaixo. Você sabe que marina fez duas das que estão vazias, em [Permissão em cada operação](../permission-on-each-operation/README.pt-BR.md). Pode preencher o nome agora?

```bash
python tools/sql.py "SELECT m.id, m.change, u.username FROM movements AS m LEFT JOIN users AS u ON u.id = m.user_id WHERE m.reason = 'correction' ORDER BY m.id"
```

3. Alguém propõe uma tabela `audit`, escrita por uma segunda transação logo depois da mudança, "para o `stock.py` ficar limpo". Descreva dois jeitos em que a tabela e as movimentações discordam.

Compare com a [resposta](../answers/README.pt-BR.md#registrar-quem-fez) e traga Ana de volta para a próxima aula:

```bash
python tools/sql.py "UPDATE users SET active = true WHERE username = 'ana'"
```

## Resumo

A autoria entra com a mudança, em uma transação, e vem do token. O que não foi registrado fica vazio, e só quem precisa dos nomes os vê.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Segredos do serviço](../secrets-of-the-service/README.pt-BR.md) · [Próxima: Revisão básica de segurança](../basic-security-review/README.pt-BR.md)
