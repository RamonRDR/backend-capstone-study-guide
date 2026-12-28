# From Commit to Version

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Connect the version, the changelog, the tag and the image of a delivery

## Prerequisites

[The Project Pipeline](../the-project-pipeline/README.md), with everything committed. The tools need only Python. The last command of the example needs Docker.

## Concepts

Marina says: "since yesterday, the login refuses me". Which version is running? `GET /health` says `0.6.0`. Now you need to go from that number to the code, to the image and to what you told people about it. If each place has its own number, the first hour goes to finding out what is running.

So the version is written in one place, `app/__init__.py`, and every other place repeats it:

| Place | The question that it answers |
|---|---|
| `contract.json` | What was promised to whoever uses the API? |
| `CHANGELOG.md` | What changed for whoever uses or runs the service? |
| The tag, `v0.6.0` | Which commit is it? |
| The image, `stockhouse:0.6.0` | What exactly runs? |

People forget to repeat, so a program compares: `tools/version.py`. And a version that was delivered [never changes](https://semver.org/): a correction is a new number. The cost is some discipline before each delivery, and a few numbers "spent" on small mistakes. Numbers are free.

## Examples

Bring the tool, its test and the history of the older versions. In `app/__init__.py`, change the version to `0.6.0`. In `CHANGELOG.md`, delete the whole entry of 0.6.0, because you will write yours. Then run the tool:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tools/version.py tools/
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_version.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.6/CHANGELOG.md .
python tools/version.py
```

Repair the two places. The contract first, because the comparison says what the changelog must admit. Then write the entry, above the one of 0.5.0:

```bash
python tools/contract.py
python tools/contract.py save
```

```markdown
## 0.6.0, 2026-12-28

- **Whoever runs it must act:** the public practice password is accepted only with
  `STOCKHOUSE_ENVIRONMENT=practice`. Without that word, the service stops at startup.
- No operation of the API changed.
```

Run `python tools/version.py` again, and commit. Now build the image and give it the commit too. It works in Bash and in PowerShell:

```bash
docker build --tag stockhouse:0.6.0 --label "org.opencontainers.image.revision=$(git rev-parse HEAD)" .
docker inspect stockhouse:0.6.0 --format "{{json .Config.Labels}}"
```

## Expected results

The first run of the tool, the comparison of the contract, the second run and the label, on Linux:

```text
app/__init__.py says 0.6.0, and contract.json says 0.5.0
app/__init__.py says 0.6.0, and the first entry of CHANGELOG.md says 0.5.0

0 breaking change(s).

0.6.0

{"org.opencontainers.image.revision":"e0b8b7c579c917c24b4c482fc510904d40334d51"}
```

From an image that is running, you can now reach the commit without asking anyone.

## Common errors

Copying the list of commits to the changelog: "refactor settings" says nothing to Marina. Hiding what forces someone to act in the middle of the list: it goes first. Calling the image `latest`: tomorrow the same name is another thing. "The suite must pass before it can be judged": your old `judge.py` does not copy `CHANGELOG.md`, which a test now reads. Bring the new one.

## Safety

The changelog is public if the repository is. Say that a weakness was corrected and what to do, without a recipe for whoever did not update yet. The workflow of the release receives permission to write only in the job that publishes, and nowhere else.

## Guided activity

1. Bring the rest: copy `tools/judge.py`, `app/main.py`, which only changes its first line, and the two files of `.github/workflows`. In `tools/defects.json`, add the two new defects of the milestone after yours: "two versions migrate at the same time" and "the shop accepts the public password".
2. Read `release.yml`. Predict what `python tools/version.py` answers with each of these names, and which releases would stop: `v0.6.0`, `0.6.0`, `v0.6`, `v0.5.0`. Then run them.
3. Complete your entry. For each fact, decide if it enters and write it in the words of its reader: the service runs from an image without root; the address may come from a file; the seed refuses the shop; a lock in `env.py`; the pipeline exists; a test was renamed.
4. One hour after a release, you find a mistake in it. Someone proposes: "delete the tag, correct, and create the same tag again; nobody saw it". Answer.

Do not create the tag yet: two lessons still test this version. Compare with the [answer](../answers/README.md#from-commit-to-version). For the tools of a release, see [release management](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/professional-workflows/12-release-management/README.md).

## Summary

One number, written once and repeated by the contract, the changelog, the tag and the image. A program refuses the delivery when they disagree, and what was delivered never changes.

## Navigation

[Guide](../../../README.md) · [Previous: The Project Pipeline](../the-project-pipeline/README.md) · [Next: Going Back a Version](../going-back/README.md)
