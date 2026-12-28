# Delivery Checklists

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Short lists for the days when someone else depends on the project.

## Clean machine

Proves that the README is enough. You follow only what is written, in an empty folder, and note each missing step.

**Syntax**

```text
[ ] A new clone in an empty folder
[ ] A new terminal, without the variables of the old one
[ ] Only the commands of the README
[ ] Every missing step written down, corrected and tried again
```

**Example**

```text
git clone my-stockhouse clean-copy
cd clean-copy
docker compose --project-name clean up --build --detach --wait
docker compose --project-name clean run --rm api python -m app.seed
```

**Caution:** A clone brings only what is in a commit, and that is the point. Stop the service of your own folder first, because of the port. The name `clean` gives the copy its own data. Without Docker, follow the section "Change it" and use an empty database.

**Learn:** [Proof on a Clean Machine](../../modules/m07/a-clean-machine/README.md) · [Documentation](https://git-scm.com/docs/git-clone)

## Going back

Chooses between the previous image, a new correction and a copy of the data. The answer depends on what the migrations changed.

**Syntax**

```text
[ ] Does the old version understand the tables and the rows of now?
    Yes: run the previous image with the database of now
         (after a new migration: docker compose up --detach --wait --no-deps api)
    No:  go forward with a correction
[ ] Last choice: restore the copy, and lose what was recorded after it
```

**Example**

```text
| From | To | Possible? |
| 1.0 | 0.6 | Yes: no table changed |
| 0.6 | 0.3 | It would start and work, but without a login. Do not do it |
| Migration 0003 or later | Migration 0002 | Only before the first transfer |
```

**Caution:** Answer before the delivery, not during the failure. `GET /ready` does not see a rule that was lost, such as the login, nor a row that the old version does not know.

**Learn:** [Going Back a Version](../../modules/m07/going-back/README.md) · [Documentation](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

## Backup and restore

Copies the data and proves that the copy works, in a database of its own. Do it before each new version too.

**Syntax**

```text
[ ] pg_dump --format custom
[ ] The file is on another machine, with the date in its name
[ ] createdb rehearsal, and pg_restore into it
[ ] Count the movements, and compare
[ ] dropdb rehearsal
```

**Example**

```text
(inside the container of the database)
pg_dump --username stockhouse --format custom --file /tmp/stockhouse.dump stockhouse
createdb --username stockhouse rehearsal
pg_restore --username stockhouse --dbname rehearsal --exit-on-error /tmp/stockhouse.dump
psql --username stockhouse --dbname rehearsal --command "SELECT count(*) FROM movements"
dropdb --username stockhouse rehearsal
```

**Caution:** The copy has the names of the people and the hashes of their passwords. Protect it like the service, and never put it in Git.

**Learn:** [Documentation for the Next Person](../../modules/m08/documentation-for-the-next-person/README.md) · [Documentation](https://www.postgresql.org/docs/17/app-pgdump.html)

## Demonstration script

Shows the client the result in ten minutes, with one planned failure and a plan for the unplanned ones.

**Syntax**

```text
[ ] The whole script was rehearsed once, with a clock
[ ] The commands are in a file, in order
[ ] The sample data was loaded again
[ ] Each minute has something that the client learns
[ ] The end says what is not there
```

**Example**

```text
| Minute | Who watches learns | What we do |
| 2 | A sale and its history | Ana sells 10. The history has a new line |
| 6 | The planned failure | Stop the database. The service says that it cannot work now, and nothing is lost |
```

**Caution:** Do not look for the cause of a surprise in front of everyone. Note the number of the request and go to the next line.

**Learn:** [The Demonstration](../../modules/m08/the-demonstration/README.md) · [Documentation](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones)

## Answer to a review

Gives every point of a review an answer that can be checked later: changed, will change, or will not change.

**Syntax**

```text
[ ] Points: 0 missing, 1 with holes that matter, 2 works and there is proof
[ ] What was seen, and not what was supposed
[ ] Changed: the commit
[ ] Will change: the issue
[ ] Will not change: the reason
```

**Example**

```text
An example, from the limits that docs/security.md admits
Point:  The access is closed
Seen:   nothing counts the wrong logins
Answer: will change, with an issue, before anyone outside the shop reaches the service
```

**Caution:** "Thank you" is not an answer. A review of your own work is weaker evidence: wait a day, and say that you did it.

**Learn:** [Review with a Rubric](../../modules/m08/review-with-a-rubric/README.md) · [Documentation](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/incorporating-feedback-in-your-pull-request)

## Closing a version

Compares what was asked with what was delivered, says what is missing and runs the final checks.

**Syntax**

```text
[ ] Each requirement has a proof
[ ] Each missing part has a reason and a moment
[ ] The changelog says what changes for whoever uses or runs the service
[ ] The suite, the judge, the contract and the version pass
```

**Example**

```text
python -m pytest -q
204 passed in 14.64s
python tools/judge.py
python tools/contract.py
0 breaking change(s).
python tools/version.py
1.0.0
```

**Caution:** "Partly" is a good answer when it is true. In 1.0, nobody outside the project has followed the README yet (Q3). Times vary with the machine.

**Learn:** [Closing Version 1.0.0](../../modules/m08/closing-version-one/README.md) · [Documentation](https://keepachangelog.com/en/1.1.0/)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Logs and Diagnosis](../logs-and-diagnosis/README.md)
