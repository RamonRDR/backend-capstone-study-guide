# Verificações de acesso e segurança

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Quem pode fazer o quê, o que pode entrar e o que nunca deve aparecer. Tudo vale para o seu próprio serviço.

## Role table

Lista cada operação, o que cada papel pode fazer e quem decidiu. Os testes de acesso partem dela.

**Sintaxe**

```text
| Operation | Nobody logged in | ROLE | ROLE | Decided by |
```

**Exemplo**

```text
| Operation | Nobody logged in | Seller | Manager | Decided by |
| Record a purchase or a sale | No | Yes | Yes | Marina |
| Record a correction | No | No | Yes | Marina: only managers (R6) |
```

**Cuidado:** Uma célula que ninguém decidiu é uma pergunta para o cliente, não uma escolha do código.

**Aprenda:** [Quem pode fazer o quê](../../modules/m05/who-may-do-what/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Closed by default

Exige um token em toda rota de um router, inclusive na que alguém acrescentar amanhã.

**Sintaxe**

```python
router = APIRouter(dependencies=[Depends(CHECK)])
```

**Exemplo**

```python
# app/routes.py
public = APIRouter()
private = APIRouter(dependencies=[Depends(someone)], responses=refusals(401))
```

**Cuidado:** Uma rota no router errado continua aberta. Um teste chama cada operação do contrato sem token e espera 401.

**Aprenda:** [Permissão em cada operação](../../modules/m05/permission-on-each-operation/README.pt-BR.md) · [Documentação](https://fastapi.tiangolo.com/tutorial/bigger-applications/)

## hashlib.scrypt

Guarda uma senha como um hash lento com o próprio salt. Uma cópia da tabela não entrega as senhas, e cada palpite custa memória e tempo.

**Sintaxe**

```python
hashlib.scrypt(password, salt=SALT, n=COST, r=BLOCK, p=ROUNDS)
```

**Exemplo**

```python
# app/access.py
N, R, P = 2**14, 8, 5
salt = salt or secrets.token_hex(16)
return salt + "$" + hashlib.scrypt(password.encode(), salt=salt.encode(), n=N, r=R, p=P).hex()
```

**Cuidado:** SHA-256 sozinho é rápido demais para uma senha. Para um token longo e aleatório ele basta, e o Stockhouse o usa ali.

**Aprenda:** [Acrescentar login ao serviço](../../modules/m05/adding-login/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## extra="forbid"

Recusa um campo que a API não conhece e não aceita "10" onde se espera um número.

**Sintaxe**

```python
model_config = ConfigDict(extra="forbid", strict=True)
```

**Exemplo**

```json
{"type": "/problems/invalid-request", "status": 422,
 "errors": [{"field": "quantity", "message": "Input should be a valid integer"},
            {"field": "discount", "message": "Extra inputs are not permitted"}]}
```

**Cuidado:** Um campo ignorado em silêncio engana o cliente, que acredita em um desconto que nunca existiu. Acrescente também limites de tamanho e de faixa.

**Aprenda:** [Limitar o que entra](../../modules/m05/limiting-input/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## git log -S

Encontra os commits que trouxeram um texto para o projeto ou o tiraram. Use para verificar se um segredo já entrou em um commit.

**Sintaxe**

```bash
git log -S "TEXT" --oneline --all
```

**Exemplo**

```bash
# The public password of the practice, which may appear
git log -S "practice-only" --oneline --all
```

**Cuidado:** O texto que você procura fica no histórico do terminal, então procure só uma parte de um segredo real. Se achar um, troque-o: remover a linha não o remove dos commits antigos.

**Aprenda:** [Segredos do serviço](../../modules/m05/secrets-of-the-service/README.pt-BR.md) · [Documentação](https://git-scm.com/docs/gitdiffcore#_diffcore_pickaxe_for_detecting_additiondeletion_of_specified_string)

## STOCKHOUSE_ENVIRONMENT

Liga as regras de prática, que aceitam a senha pública e as pessoas de exemplo. Sem ela, o serviço é rigoroso.

**Sintaxe**

```bash
export STOCKHOUSE_ENVIRONMENT=practice      # Bash
$env:STOCKHOUSE_ENVIRONMENT = "practice"    # PowerShell
```

**Exemplo**

```text
(without the variable, in one line)
RuntimeError: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one,
or set STOCKHOUSE_ENVIRONMENT=practice on your own machine
```

**Cuidado:** Nunca use `practice` na loja para fazer o erro sumir. O serviço conhece só esta senha ruim e não garante que outra seja boa.

**Aprenda:** [Configuração por ambiente](../../modules/m07/configuration-per-environment/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/os.html#os.environ)

## python -m app.users

Acrescenta ou desativa uma pessoa, na máquina do serviço. Nenhuma rota faz isso, então ninguém consegue fazer pela rede.

**Sintaxe**

```bash
python -m app.users add NAME ROLE
python -m app.users disable NAME
```

**Exemplo**

```text
python -m app.users add Bruno seller
A name has small letters and numbers, with . or - between them, up to 40.
```

**Cuidado:** O comando pede a senha e nunca a recebe como argumento, porque o terminal guarda um histórico. Uma pessoa é desativada, não apagada: o histórico aponta para a linha.

**Aprenda:** [De uma issue à correção](../../modules/m08/from-issue-to-fix/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/getpass.html#getpass.getpass)

## Author of a change

Registra qual conta fez cada movimentação. Só um gerente vê o nome, no campo `by`.

**Sintaxe**

```sql
user_id integer REFERENCES users (id)
```

**Exemplo**

```text
SELECT m.id, m.reason, u.username FROM movements AS m LEFT JOIN users AS u ON u.id = m.user_id ...
id  reason      username
7   sale
8   sale        ana
9   correction  marina
```

**Cuidado:** Deixe as linhas antigas vazias. Um autor inventado parece um fato. E uma senha compartilhada tira o valor do registro.

**Aprenda:** [Registrar quem fez](../../modules/m05/who-did-it/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Open risk line

Diz o que ainda não está protegido e até quando pode esperar. Um risco aberto que está escrito pode ser decidido.

**Sintaxe**

```text
| Risk | Today | Before what must it be solved |
```

**Exemplo**

```text
| Guessing passwords without a limit | Each guess costs time and 16 MiB, and nothing counts them | Before anyone outside the shop reaches the service |
| The traffic is not encrypted | The service speaks HTTP and is only for this machine | Before it leaves this machine |
```

**Cuidado:** Estes dois continuam abertos na 1.0. Não abra o serviço para uma rede antes de resolvê-los.

**Aprenda:** [Revisão básica de segurança](../../modules/m05/basic-security-review/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Transações e concorrência](../transactions-and-concurrency/README.pt-BR.md) · [Próxima: Padrões de teste](../testing-patterns/README.pt-BR.md)
