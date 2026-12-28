# M05: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Quem pode fazer o quê

1. `POST /movements`. Uma compra, uma venda e uma correção usam o mesmo endereço, e a permissão depende do `reason` no corpo. Guarde isto: uma verificação que olha só para a rota não consegue decidir.

2. Uma boa tabela, depois das respostas da Marina:

| Operação | Sem login | `seller` | `manager` | Quem decidiu |
|---|---|---|---|---|
| `GET /health`, `GET /ready` | Sim | Sim | Sim | A equipe: quem vigia o serviço não tem senha |
| Fazer login | Sim | Sim | Sim | A equipe |
| Fazer logout | Não | Sim | Sim | A equipe |
| Ler produtos, saldos, movimentações e reservas | Não | Sim | Sim | Marina |
| Ver quem fez cada movimentação | Não | Não | Sim | Marina: quem vende não precisa ver quem corrigiu |
| Compra, venda, transferência, reserva | Não | Sim | Sim | Marina |
| Registrar uma correção | Não | Não | Sim | Marina: "só gerentes" |
| Liberar ou entregar a reserva de outra pessoa | Não | Sim | Sim | Ninguém, até a segunda pergunta abaixo |
| Acrescentar um produto ou depósito | Não | Não | Sim | Ninguém, até a primeira pergunta abaixo |
| Cadastrar ou desativar uma pessoa | Não | Não | Não | A equipe: só com um comando, na máquina do serviço |

3. Duas perguntas com um caso concreto, e o que a Marina respondeu:

- "Chega uma caixa com uma lâmpada que não está no sistema. Quem está no balcão pode cadastrar?" A resposta: "Não, só gerentes. Duas pessoas criariam a mesma lâmpada duas vezes."
- "Ana separou 10 lâmpadas e está no almoço. O cliente chega. Outra pessoa pode entregar?" A resposta: "Sim. O cliente não escolhe quem está no balcão."

A sua tabela é boa se toda operação do contrato tem uma linha, nenhuma célula está vazia, nenhum palpite aparece como decisão da Marina e cada pergunta pode ser respondida sem saber o que é uma API.

[Voltar para a aula](../who-may-do-what/README.pt-BR.md)

## Acrescentar login ao serviço

1. e 2. Medido no Linux, antes e depois da simplificação:

```text
ana: 190 ms, nobody: 190 ms
ana: 187 ms, nobody: 4 ms
```

O texto é idêntico, e o relógio conta quais nomes existem. Todos os testes continuam passando, porque comparam o texto e não o tempo. Um teste de tempo falharia de vez em quando em uma máquina ocupada, então a proteção aqui é o comentário acima de `NOBODY`: ele explica a linha estranha para a próxima pessoa que quiser simplificar.

3. Um exemplo, resumido: "Precisamos saber quem chama, as senhas precisam resistir a uma cópia do banco, e quem sai deve perder o acesso no mesmo dia. Para a senha comparamos SHA-256, rápido demais, Argon2id, que pede uma dependência, e scrypt, que escolhemos. Para o token comparamos um assinado com um aleatório em uma tabela, e ficamos com a tabela. Cada requisição faz mais uma consulta, e cada login leva cerca de 0,2 segundo e 16 MiB. Se um segundo serviço precisar reconhecer as mesmas pessoas, olhamos de novo para os tokens assinados."

Uma boa página cita o requisito por trás de cada escolha, uma opção recusada com a vantagem real dela, um custo que você aceita e o que reabriria a decisão.

[Voltar para a aula](../adding-login/README.pt-BR.md)

## Permissão em cada operação

1. Ele falha e cita a rota:

```text
E                   AssertionError: ('get', '/sold')
E                   assert 200 == 401
```

2. Não. A rota está fechada, mas a conta dá 13 e não 12:

```text
E       assert 13 == 12
```

O número está ali por dois motivos. Se o laço não encontrasse nenhuma operação, o teste passaria sem tentar nada. E quem acrescenta uma rota precisa parar, abrir `docs/roles.md`, decidir quem pode usá-la e só então mudar o número.

3. Tudo passa, e a rota está aberta: o teste só vê o que o contrato mostra. Um jeito de fechar o buraco é recusar rotas escondidas, em um arquivo novo, `tests/test_routes.py`:

```python
from app.routes import private, public


def test_no_route_is_hidden_from_the_contract():
    assert [route.path for route in [*public.routes, *private.routes] if not route.include_in_schema] == []
```

Com a rota escondida, a lista é `['/sold']` e o teste falha. O marco não tem esse teste. Se você o guardar, os seus totais nas próximas aulas têm um teste a mais. Ele ainda não vê uma rota escondida escrita direto em `app/main.py`. Nenhum teste acha tudo, então anote o que o seu não vê.

[Voltar para a aula](../permission-on-each-operation/README.pt-BR.md)

## Limitar o que entra

1. As quatro respostas:

| Requisição | Status | Quem recusa |
|---|---|---|
| marina compra 0 | 422, "The quantity must be at least 1." | `rules.py` |
| marina compra 2000000 | 422, "Input should be less than or equal to 1000000" | `schemas.py` |
| `sku=lamp-e27` | 422, o padrão do código | `schemas.py` |
| Sem login, `discount=5` | 401 | O login |

No último caso, quem não tem token não descobre nada sobre os campos. Um corpo grande demais é diferente: recebe 413 mesmo sem token, porque o tamanho é verificado antes de tudo.

2. "Pelo menos 1" vem do negócio e depende do motivo: uma correção pode ser negativa. A regra precisa desse conhecimento e deve valer para qualquer porta, não só HTTP. "No máximo 1000000" é uma proteção do serviço contra valores absurdos. Se um dia a Marina pedir um número maior, só o limite muda.

3. Nenhum limite impede: o texto é curto e só tem caracteres normais. A resposta é 201, e agora há dados pessoais no banco. O contrato pede o número de um pedido, mas só em uma descrição. Se os pedidos da Lumen seguem um formato, como `ORDER-7`, pergunte à Marina e transforme em um padrão. Se não seguem, explique à equipe e confira a coluna de vez em quando. Um limite de forma não consegue julgar o significado de um texto.

[Voltar para a aula](../limiting-input/README.pt-BR.md)

## Segredos do serviço

1. Encontrado por `test_no_secret_is_kept_or_logged`. O objeto `body` escreve todos os seus campos quando vira texto, e a senha é um deles.
2. Encontrado por `test_a_wrong_body_does_not_come_back`: o `4711` volta na resposta.
3. Não é encontrado. `caplog` só vê o que passa por `logging`, e `print` escreve direto no terminal. Este teste olha os dois lugares:

```python
import logging

from tests.test_access import log_in


def test_no_secret_is_printed(shop, caplog, capsys):
    caplog.set_level(logging.DEBUG)
    token = log_in(shop).json()["token"]
    shown = caplog.text + "".join(capsys.readouterr())
    assert "practice-only" not in shown and token not in shown
```

O marco não tem esse teste, então guarde o seu. Com ele, a suíte tem 141 testes.

O comando falha porque o nome tem 50 letras e a coluna guarda 40. O SQLAlchemy põe os valores do comando SQL no erro, e entre eles estão o salt e o hash da senha nova (encurtados aqui):

```text
[parameters: {'username': 'aaaaaaaaaaaa...', 'password': '619aebf27c4a5198...$4d7c40854ec0ab5c...', 'role': 'seller'}]
```

O hash não é a senha, mas permite que alguém tente palpites na própria máquina, sem o seu serviço. Um erro inesperado do banco dentro do serviço escreve o mesmo tipo de linha no log. Em `app/database.py`, acrescente [hide_parameters](https://docs.sqlalchemy.org/en/21/core/engines.html):

```python
    # hide_parameters keeps the values of a failed statement, such as the hash of a password, out of the error.
    return create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 3})
```

O fim do erro agora diz:

```text
[SQL parameters hidden due to hide_parameters=True]
```

O custo é um log que diz qual comando SQL falhou, mas não com quais valores. O marco 0.4 também tem esse argumento, e um dos testes que você copia na próxima aula precisa dele.

[Voltar para a aula](../secrets-of-the-service/README.pt-BR.md)

## Registrar quem fez

1. O primeiro comando é recusado, e a transação também devolve os tokens:

```text
error: update or delete on table "users" violates foreign key constraint "movements_user_id_fk" on table "movements"
DETAIL:  Key (id)=(2) is still referenced from table "movements".
```

O segundo responde `Done.` Ana não consegue mais fazer login, os tokens abertos dessa conta param na hora, e `by` ainda mostra `ana` na venda. A pessoa sai, e o que ela fez fica. É por isso que a linha é desativada e nunca apagada.

2. Nesta execução, marina fez as correções 10 e 11 antes de o serviço registrar nomes:

```text
id  change  username
3   -3
8   -5
9   5
10  -1
11  1
16  -1      marina
(6 rows)
```

Não preencha. O valor da coluna é que só o serviço escreve nela, a partir de um token. Se um nome foi escrito à mão, de memória, ninguém consegue mais distinguir os outros. Se a informação importa, escreva em uma nota, com a fonte e a data. Se você decidir preencher mesmo assim, precisa de uma segunda coluna que diga de onde veio o nome.

3. O serviço para entre as duas transações: o estoque mudou, e nenhuma autoria foi registrada. Ou a segunda transação falha, o cliente recebe um erro e envia a requisição de novo sem uma chave: há duas mudanças e uma autoria. Nos dois casos, a movimentação que mais importa, a estranha, é a que fica sem nome. Uma tabela separada é possível se a mesma transação a escreve.

[Voltar para a aula](../who-did-it/README.pt-BR.md)

## Revisão básica de segurança

1. Um exemplo da parte protegida, resumido:

| Risco | O que impede | Teste |
|---|---|---|
| Mudar o estoque sem login | O router privado | `test_no_operation_is_open_by_accident` |
| Alguém que vende esconde uma perda com uma correção | A regra do papel e a autoria de cada movimentação | `test_only_a_manager` |
| Uma cópia roubada do banco | Senhas com scrypt, tokens só como hash | `test_no_secret_is_kept_or_logged` |
| Um token roubado | Para depois de uma hora, no logout ou quando a pessoa é desativada | `test_an_old_token_and_a_disabled_person_stop_working` |

E a parte aberta, em ordem de risco:

| Risco | Hoje | Quando resolver |
|---|---|---|
| Palpites sem limite | Cada um é lento, nada os conta, e muitos juntos atrasam todo mundo | Antes que alguém de fora da loja alcance o serviço |
| O tráfego não é cifrado | O serviço fala HTTP e escuta só nesta máquina | Antes que ele saia desta máquina: um proxy com HTTPS na frente dele |
| As pessoas de exemplo têm uma senha pública | `python -m app.seed` as cria | Antes dos dados reais: nunca as carregue lá, ou desative as duas |
| O limite da coluna | Ela guarda até 2147483647. Depois de cerca de duas mil compras de um milhão de unidades, a próxima responde 500 | Quando um produto chegar perto |
| `/docs` e `/openapi.json` são públicos | Mostram quais operações existem, e nenhum dado | Aceito: a proteção não depende de escondê-los |

Talvez você tenha achado mais. Um exemplo pequeno, que também está no `docs/security.md` do marco: `python -m app.users add Bruno seller` responde `Done.`, mas o login só aceita minúsculas, então Bruno nunca consegue entrar. Isso não abre nenhuma porta, mas faz perder uma tarde. Uma boa revisão também anota esse tipo de achado, no final.

2. Sim. Na sua máquina, todos os itens abertos podem esperar. Na loja, o tráfego e as pessoas de exemplo vão para o topo, antes do primeiro dia: qualquer pessoa na rede poderia ler uma senha ou entrar como marina com a senha pública. Os palpites vêm em seguida, porque alguém da própria equipe também pode tentar. A coluna fica perto do fim.

Uma boa revisão cita uma prova para cada proteção, admite pelo menos um item aberto incômodo, diz o que acontece hoje e não o que está planejado, e tem uma ordem que você consegue defender.

3. Todos os testes passam, e o verificador não acha nada errado:

```text
Milestone 0.4, database running: 0 problem(s).
```

A comparação cita só o que você mudou de propósito, como os espaços em volta do endereço, do M00, além das pastas `__pycache__`. Se o verificador perguntar "Did you run python -m app.seed?", veja se Ana está ativa de novo.

[Voltar para a aula](../basic-security-review/README.pt-BR.md)
