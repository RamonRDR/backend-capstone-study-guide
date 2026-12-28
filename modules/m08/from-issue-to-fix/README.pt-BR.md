# De uma issue à correção

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Reproduzir um defeito a partir de uma issue, corrigi-lo com um teste de regressão e explicá-lo no pull request

## Pré-requisitos

[Diagnosticar uma falha](../diagnosing-a-failure/README.pt-BR.md), com as mudanças desfeitas e o serviço no ar com o endereço certo.

## Conceitos

Usuários não relatam causas. Relatam o que viram, com as palavras deles, muitas vezes com um palpite errado. O caminho até a entrega tem seis passos, e pular um sempre custa depois:

1. Ler a issue e separar o que foi visto do que foi suposto.
2. Repetir a falha com o menor número de passos.
3. Escrever um teste que falha por esse motivo.
4. Corrigir a causa, com a menor mudança.
5. Perguntar pelos dados que o defeito já deixou para trás.
6. Explicar a quem revisa e a quem reclamou.

O quinto é o mais esquecido. Código novo protege linhas novas. As antigas ficam como estão até alguém decidir.

## Exemplos

Chegou esta issue:

```markdown
# Bruno cannot log in

Bruno started at the counter today. I added the account myself and it said "Done."
The password is right, we typed it five times. I think the server is blocking new people.

Marina
```

Visto: a conta foi criada, o comando disse "Done.", o login falha. Suposto: o servidor bloqueia pessoas novas. Repita. O comando pede uma senha: digite `practice-only`, só porque isto é prática:

```bash
python -m app.users add Bruno seller
python call.py nobody POST /login username=Bruno password=practice-only
python call.py nobody POST /login username=bruno password=practice-only
```

As respostas, encurtadas, no Linux com PostgreSQL 17 no Docker:

```text
Done.
422 ... "errors":[{"field":"username","message":"String should match pattern '^[a-z0-9]+([.-][a-z0-9]+)*$'"}]} ca54e676e9c3c094
401 ... "detail":"The user or the password is wrong."} 6088d756a65dd92f
```

O 422 é a pista: a senha nem foi comparada. O login recusa letras maiúsculas, e o comando aceita. Dois lugares têm uma regra para o mesmo nome, e só uma delas está escrita. A sua revisão do M05 talvez já tenha isso como um item aberto pequeno. Agora alguém pagou por ele.

Escreva o teste de regressão em `tests/test_access.py`, antes de `test_without_the_database_nobody_enters`. Ele diz que os dois lugares concordam, e não só que "Bruno" é recusado:

```python
@pytest.mark.parametrize("name", ["Bruno", "bruno silva", "bruno.", "a" * 41, ""])
def test_a_name_that_could_never_log_in_is_refused(session, shop, engine, name):
    """The command and the login must agree. Bruno was added, and could not enter."""
    assert log_in(shop, name, "a long enough one").status_code == 422
    with pytest.raises(SystemExit, match="small letters"):
        users.add(engine, name, "seller", "a long enough one")
```

## Resultados esperados

`python -m pytest -q tests/test_access.py` falha pelo motivo certo. Encurtado:

```text
E       Failed: DID NOT RAISE SystemExit
FAILED tests/test_access.py::test_a_name_that_could_never_log_in_is_refused[Bruno]
5 failed, 17 passed in 5.22s
```

O primeiro `assert` passou: o login já recusa os cinco. Só o comando está errado. Agora a regra vai para um lugar só. Em `app/rules.py`, abaixo de `SELLER, MANAGER`:

```python
USERNAME, LONGEST_NAME = r"^[a-z0-9]+([.-][a-z0-9]+)*$", 40  # who adds a person and who logs in follow the same rule
```

Em `app/schemas.py`, importe os dois nomes de `app.rules` e use-os em `Login`:

```python
    username: Annotated[str, Field(max_length=LONGEST_NAME, pattern=USERNAME, examples=["ana"])]
```

Em `app/users.py`, importe `re` e os mesmos dois nomes, e comece `add` com a verificação:

```python
    if len(username) > LONGEST_NAME or not re.fullmatch(USERNAME, username):
        raise SystemExit(f"A name has small letters and numbers, with . or - between them, up to {LONGEST_NAME}.")
```

## Erros comuns

Corrigir o sintoma: trocar "Bruno" por "bruno" à mão fecha a issue, e Carla tem o mesmo problema amanhã. Escrever o teste depois da correção: você nunca o viu falhar. Copiar o padrão para `users.py`: duas cópias concordam até alguém mudar uma. Trazer uma melhoria sem relação na mesma mudança: quem revisa não consegue ver a correção.

## Segurança

Para repetir uma falha, nunca peça a senha de uma pessoa. Use uma conta sua, no banco de prática. Uma issue também fica legível por anos, então ela leva o número da requisição, e não um token ou um nome real.

## Atividade guiada

1. Execute a suíte inteira. O teste novo passa e um antigo, `test_the_command_adds_and_disables`, falha. É um defeito novo? Leia as últimas linhas dele, diga o que elas protegem de verdade e corrija o teste sem perdê-lo.
2. Bruno ainda existe no seu banco. Salve isto como `names.sql`, execute com `python tools/sql.py names.sql` e decida o que acontece com a linha: renomear, desativar ou deixar uma migração passar todas para letras minúsculas. Depois faça isso e entre com o login:

```sql
-- People whose name the login can never accept, and what each one already did.
SELECT u.id, u.username, u.active, lower(u.username) AS suggestion,
       (SELECT count(*) FROM movements AS m WHERE m.user_id = u.id) AS movements,
       EXISTS (SELECT 1 FROM users AS other WHERE other.username = lower(u.username)) AS taken
FROM users AS u
WHERE u.username !~ '^[a-z0-9]+([.-][a-z0-9]+)*$'
ORDER BY u.id;
```

3. Acrescente o defeito a `tools/defects.json` e execute `python tools/judge.py "never log in"`:

```json
{"name": "a name that can never log in is accepted", "file": "app/users.py", "old": " or not re.fullmatch(USERNAME, username)", "new": ""}
```

4. Escreva o texto do pull request, com o que aconteceu, a causa, a mudança, a prova e o que quem cuida do serviço precisa fazer. Depois escreva duas frases para Marina. Salve em um arquivo se você não usa o GitHub.

Compare com a [resposta](../answers/README.pt-BR.md#de-uma-issue-à-correção). Para praticar mais, veja [reproduzir um defeito](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m06/reproducing-a-defect/README.pt-BR.md).

## Resumo

Separe o visto do suposto, repita, veja um teste falhar, corrija a causa em um só lugar, cuide das linhas antigas e explique. O defeito está fechado quando a pessoa que reclamou consegue trabalhar.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Diagnosticar uma falha](../diagnosing-a-failure/README.pt-BR.md) · [Próxima: Documentação para a próxima pessoa](../documentation-for-the-next-person/README.pt-BR.md)
