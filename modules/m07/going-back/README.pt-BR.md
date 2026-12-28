# Voltar uma versão

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Voltar à imagem anterior e explicar quando o banco torna isso impossível

## Pré-requisitos

[Do commit à versão](../from-commit-to-version/README.pt-BR.md), com as imagens `stockhouse:0.5.0` e `stockhouse:0.6.0`, a tag `v0.5.0` e as duas variáveis da prática definidas. Sem o Docker, a versão antiga roda a partir de uma pasta própria, como o exemplo mostra.

## Conceitos

A versão nova tem um defeito sério, e a Marina está esperando. A primeira ideia é "volte a antiga". Para o código isso é fácil: a imagem antiga ainda existe e não mudou. O banco mudou. Ele tem as tabelas novas e também o que as pessoas registraram desde a entrega. Não existe um banco antigo para recolocar, só o de agora.

Então há três caminhos, e eles não custam o mesmo:

| Caminho | Quando é possível | O que se perde |
|---|---|---|
| Voltar só no código | A versão antiga entende as tabelas **e as linhas** de agora | As funções novas |
| Voltar também no banco, com `downgrade` | Nenhuma linha usa o que será removido | O que a versão nova registrou nos lugares novos |
| Para a frente, com uma correção | Sempre, se houver tempo para escrevê-la e testá-la | Tempo, com o defeito na loja |

Recolocar a cópia do banco feita antes da migração é um quarto caminho, para um desastre: perde todas as vendas desde então. O melhor momento para escolher é antes da entrega, quando ninguém está esperando.

## Exemplos

Volte da 0.6 para a 0.5 de verdade. Entre elas nenhuma tabela mudou. Escolha a versão e inicie. No Bash:

```bash
export STOCKHOUSE_VERSION=0.6.0
docker compose up --detach --wait
python call.py ana POST /movements sku=CABLE-10 warehouse=NORTH reason=sale quantity=5
export STOCKHOUSE_VERSION=0.5.0
docker compose up --detach --wait
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/ready
python call.py marina GET "/products/CABLE-10/movements?limit=1"
```

No PowerShell, as duas linhas da versão são `$env:STOCKHOUSE_VERSION = "0.6.0"` e `$env:STOCKHOUSE_VERSION = "0.5.0"`, e `curl` é `curl.exe`. Não há `--build`: voltar nunca deve construir nada.

Sem o Docker, venda com o seu serviço de hoje, pare-o e inicie o código antigo com o mesmo banco. Depois pergunte do mesmo jeito:

```bash
git worktree add ../stockhouse-before v0.5.0
cd ../stockhouse-before
python -m uvicorn app.main:create_app --factory
```

## Resultados esperados

Os dois jeitos foram executados no Linux com PostgreSQL 17 em Docker:

```text
201 {"id":8,"sku":"CABLE-10","warehouse":"NORTH","change":-5,"reason":"sale","balance":60}
{"status":"ok","version":"0.5.0"}
{"status":"ready"}
200 {"items":[{"id":8,"warehouse":"NORTH","change":-5,"reason":"sale","created_at":"2026-12-28T08:29:13.217104Z","by":"ana"}],"next":8}
```

A venda feita com a 0.6 está lá, lida pela 0.5. Nada se perdeu além do que a 0.6 trouxe, o que inclui a recusa da senha pública. Voltar também leva embora as proteções: escreva isso ao lado.

## Erros comuns

Tentar voltar pela primeira vez durante o problema. Construir a versão antiga de novo: talvez ela já não seja a mesma. Executar `downgrade` primeiro "para deixar limpo": a versão no ar pode precisar do que você remove. Confiar só no `/ready`: ele pergunta por tabelas e colunas e nunca lê as suas linhas.

## Segurança

A atividade muda o banco de prática e o recoloca no lugar no fim. Em uma loja real, faça uma cópia dos dados antes de qualquer um dos três caminhos, porque um `UPDATE` feito com pressa também não tem volta.

## Atividade guiada

Imagine a versão 0.7: uma reserva que ninguém retira passa a `expired`. Escolha de novo a versão `0.6.0` e inicie. Sem o Docker, volte para `my-stockhouse` e inicie o seu serviço de hoje. Reserve duas lâmpadas e guarde o `id` da resposta:

```bash
python call.py ana POST /reservations sku=LAMP-E27 warehouse=NORTH quantity=2 reference=ORDER-9
```

Crie a migração da 0.7, `migrations/versions/0005_lab.py`:

```python
"""lab: a reservation may expire"""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

STATE = op.f("reservations_known_state")


def upgrade() -> None:
    op.drop_constraint(STATE, "reservations", type_="check")
    op.create_check_constraint(STATE, "reservations", "state IN ('open', 'released', 'delivered', 'expired')")


def downgrade() -> None:
    op.drop_constraint(STATE, "reservations", type_="check")
    op.create_check_constraint(STATE, "reservations", "state IN ('open', 'released', 'delivered')")
```

Aplique-a e faça com SQL o que a versão 0.7 faria:

```bash
python -m alembic upgrade head
python tools/sql.py "UPDATE reservations SET state = 'expired' WHERE reference = 'ORDER-9'"
```

Agora a 0.7 tem um defeito, e você quer a 0.6 de volta. Preveja cada resultado e depois tente:

1. `docker compose down` e depois `docker compose up --detach --wait` com a imagem 0.6.0. O `api` inicia? Sem o Docker, execute `python -m alembic upgrade head` em `stockhouse-before`, que também não conhece a 0005.
2. `docker compose up --detach --wait --no-deps api`, que pula o `migrate`. O que `/ready` diz? O que `python call.py ana GET /reservations/1` responde, com o seu `id`? E `GET /products`?
3. `python -m alembic downgrade 0004`. Funciona? O que você teria de fazer antes, e o que a Marina perderia?
4. Escolha um dos três caminhos para este caso e diga como a 0.7 poderia ter sido entregue para que a volta continuasse aberta.
5. Escreva a seção "Voltar" em `docs/delivery.md`: de qual versão para qual, é possível, e com qual comando?

Para limpar, primeiro termine o item 3 como a resposta mostra e só então apague `0005_lab.py`. Remova a outra pasta com `git worktree remove ../stockhouse-before`, se você a criou, e tire `STOCKHOUSE_VERSION` do terminal: `unset STOCKHOUSE_VERSION` no Bash, `Remove-Item Env:STOCKHOUSE_VERSION` no PowerShell. Compare com a [resposta](../answers/README.pt-BR.md#voltar-uma-versão).

## Resumo

O código volta em segundos, e os dados não. A volta está aberta enquanto a versão antiga entende as tabelas e as linhas de agora. Decida, teste e escreva antes da entrega.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Do commit à versão](../from-commit-to-version/README.pt-BR.md) · [Próxima: Prova em uma máquina limpa](../a-clean-machine/README.pt-BR.md)
