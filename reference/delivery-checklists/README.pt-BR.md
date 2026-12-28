# Listas de conferência da entrega

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Listas curtas para os dias em que outra pessoa depende do projeto.

## Clean machine

Prova que o README basta. Você segue só o que está escrito, em uma pasta vazia, e anota cada passo que falta.

**Sintaxe**

```text
[ ] A new clone in an empty folder
[ ] A new terminal, without the variables of the old one
[ ] Only the commands of the README
[ ] Every missing step written down, corrected and tried again
```

**Exemplo**

```text
git clone my-stockhouse clean-copy
cd clean-copy
docker compose --project-name clean up --build --detach --wait
docker compose --project-name clean run --rm api python -m app.seed
```

**Cuidado:** Um clone traz só o que está em um commit, e essa é a ideia. Antes, pare o serviço da sua pasta, por causa da porta. O nome `clean` dá à cópia os próprios dados. Sem Docker, siga a seção "Change it" e use um banco vazio.

**Aprenda:** [Prova em uma máquina limpa](../../modules/m07/a-clean-machine/README.pt-BR.md) · [Documentação](https://git-scm.com/docs/git-clone)

## Going back

Escolhe entre a imagem anterior, uma nova correção e uma cópia dos dados. A resposta depende do que as migrações mudaram.

**Sintaxe**

```text
[ ] Does the old version understand the tables and the rows of now?
    Yes: run the previous image with the database of now
         (after a new migration: docker compose up --detach --wait --no-deps api)
    No:  go forward with a correction
[ ] Last choice: restore the copy, and lose what was recorded after it
```

**Exemplo**

```text
| From | To | Possible? |
| 1.0 | 0.6 | Yes: no table changed |
| 0.6 | 0.3 | It would start and work, but without a login. Do not do it |
| Migration 0003 or later | Migration 0002 | Only before the first transfer |
```

**Cuidado:** Responda antes da entrega, não durante a falha. `GET /ready` não vê uma regra que se perdeu, como o login, nem uma linha que a versão antiga não conhece.

**Aprenda:** [Voltar uma versão](../../modules/m07/going-back/README.pt-BR.md) · [Documentação](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

## Backup and restore

Copia os dados e prova que a cópia funciona, em um banco separado. Faça isso também antes de cada nova versão.

**Sintaxe**

```text
[ ] pg_dump --format custom
[ ] The file is on another machine, with the date in its name
[ ] createdb rehearsal, and pg_restore into it
[ ] Count the movements, and compare
[ ] dropdb rehearsal
```

**Exemplo**

```text
(inside the container of the database)
pg_dump --username stockhouse --format custom --file /tmp/stockhouse.dump stockhouse
createdb --username stockhouse rehearsal
pg_restore --username stockhouse --dbname rehearsal --exit-on-error /tmp/stockhouse.dump
psql --username stockhouse --dbname rehearsal --command "SELECT count(*) FROM movements"
dropdb --username stockhouse rehearsal
```

**Cuidado:** A cópia tem os nomes das pessoas e os hashes das senhas. Proteja-a como o serviço e nunca a coloque no Git.

**Aprenda:** [Documentação para a próxima pessoa](../../modules/m08/documentation-for-the-next-person/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/app-pgdump.html)

## Demonstration script

Mostra o resultado ao cliente em dez minutos, com uma falha planejada e um plano para as que não são.

**Sintaxe**

```text
[ ] The whole script was rehearsed once, with a clock
[ ] The commands are in a file, in order
[ ] The sample data was loaded again
[ ] Each minute has something that the client learns
[ ] The end says what is not there
```

**Exemplo**

```text
| Minute | Who watches learns | What we do |
| 2 | A sale and its history | Ana sells 10. The history has a new line |
| 6 | The planned failure | Stop the database. The service says that it cannot work now, and nothing is lost |
```

**Cuidado:** Não procure a causa de uma surpresa na frente de todos. Anote o número da requisição e passe para a próxima linha.

**Aprenda:** [A demonstração](../../modules/m08/the-demonstration/README.pt-BR.md) · [Documentação](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones)

## Answer to a review

Dá a cada ponto de uma revisão uma resposta que pode ser conferida depois: mudou, vai mudar ou não vai mudar.

**Sintaxe**

```text
[ ] Points: 0 missing, 1 with holes that matter, 2 works and there is proof
[ ] What was seen, and not what was supposed
[ ] Changed: the commit
[ ] Will change: the issue
[ ] Will not change: the reason
```

**Exemplo**

```text
An example, from the limits that docs/security.md admits
Point:  The access is closed
Seen:   nothing counts the wrong logins
Answer: will change, with an issue, before anyone outside the shop reaches the service
```

**Cuidado:** "Obrigado" não é uma resposta. Revisar o próprio trabalho é uma evidência mais fraca: espere um dia e diga que foi você.

**Aprenda:** [Revisão com rubrica](../../modules/m08/review-with-a-rubric/README.pt-BR.md) · [Documentação](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/incorporating-feedback-in-your-pull-request)

## Closing a version

Compara o que foi pedido com o que foi entregue, diz o que falta e executa as verificações finais.

**Sintaxe**

```text
[ ] Each requirement has a proof
[ ] Each missing part has a reason and a moment
[ ] The changelog says what changes for whoever uses or runs the service
[ ] The suite, the judge, the contract and the version pass
```

**Exemplo**

```text
python -m pytest -q
204 passed in 14.64s
python tools/judge.py
python tools/contract.py
0 breaking change(s).
python tools/version.py
1.0.0
```

**Cuidado:** "Em parte" é uma boa resposta quando é verdade. Na 1.0, ninguém de fora do projeto seguiu o README ainda (Q3). Os tempos variam com a máquina.

**Aprenda:** [Fechar a versão 1.0.0](../../modules/m08/closing-version-one/README.pt-BR.md) · [Documentação](https://keepachangelog.com/en/1.1.0/)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Logs e diagnóstico](../logs-and-diagnosis/README.pt-BR.md)
