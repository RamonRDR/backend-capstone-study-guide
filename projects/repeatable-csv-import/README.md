# Repeatable CSV Import

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Import a CSV file that can be sent again, with a report of the refused lines.

**Level:** Mid-level · **Time:** 6-9 hours · **Before:** [Safe Retries](../../modules/m04/safe-retries/README.md), [Testing with PostgreSQL](../../modules/m06/testing-with-postgresql/README.md)

## Context

When the system stops, the shop writes on paper, and later somebody types everything again. Marina found a shorter way: "The person who does our accounts makes a spreadsheet with all the papers. Can the system read it? Last time, with the old program, the internet fell in the middle. We sent the file again, and half of the purchases were there twice. And please do not refuse 200 lines because 3 are wrong. Tell me which 3."

Three problems are in that message: a request that is repeated, work that stops halfway, and a file written by a person. You already know a key for one request, from [Safe Retries](../../modules/m04/safe-retries/README.md). A file is not one request.

## Requirements

1. `POST /imports` receives a file as the body, with `Content-Type: text/csv`, in UTF-8. The first line is exactly `reference,sku,warehouse,reason,quantity`. Everyone who is logged in may use it.

2. Each line follows the rules of `POST /movements`, also the one of the manager for a correction, and becomes one movement with its author. The lines are recorded in the order of the file. The `reference`, from 1 to 40 characters, is the number of the paper.

3. A `reference` changes the stock once, whoever sends it, however many times, in the same file or in another, also when two equal files arrive together. The same `reference` with other values is refused as `/problems/key-reused`.

4. A wrong line never stops the others. The answer is 200 with `accepted`, `repeated` and `refused`. The first two are numbers. The last one is a list with `line`, `reference`, `type` and `detail`. The header is line 1, empty lines are skipped and counted, `type` is the one of the usual refusals, and for an invalid value `detail` names the column.

5. A refused line can be corrected and sent again with the same `reference`.

6. The `quantity` has only digits, with an optional minus sign. The number of columns must be right. No value has a line break, so a broken line, such as one with a forgotten quote, refuses only itself. The invisible mark that some spreadsheets write at the beginning, and the line breaks of Windows, are accepted.

7. The whole file is refused, and nothing is recorded, when it has another header or another encoding (422, `/problems/invalid-request`), more than 256 KiB, or more than 500 lines with data (413, `/problems/too-large`). The other operations keep their limit of 16 KiB.

8. Your tests are in `tests/test_imports.py`. A decision record compares "all or nothing" with "line by line". Update `tests/test_layers.py`, `tests/test_access.py` and `contract.json`.

## Start

In a terminal with the environment and the two variables of your Stockhouse, from the folder of the guide:

```bash
python practice/exercise.py start m09/repeatable-csv-import ../repeatable-csv-import
cd ../repeatable-csv-import
git init
git add -A
git commit -m "chore: start the project"
```

To try it by hand, give the project a schema of its own, as you did with `lab` in [Rules in the Database](../../modules/m03/rules-in-the-database/README.md), so that its migrations never reach the data of your `my-stockhouse`. In Bash:

```bash
python tools/sql.py "CREATE SCHEMA imports"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dimports"
python -m alembic upgrade head
python -m app.seed
```

In PowerShell, the second line is `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dimports"`. Copy `call.py` from your `my-stockhouse` to send requests. When you want to check your work, go back to the folder of the guide:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/repeatable-csv-import ../repeatable-csv-import
```

The folder has a small file with two wrong lines, [monday.csv](../../practice/m09/repeatable-csv-import/start/monday.csv). `call.py` sends only JSON, so save this as `send_file.py` beside it, and use `python send_file.py ana monday.csv`:

```python
"""Send a CSV file as one of the sample people: python send_file.py ana monday.csv"""
import sys
import urllib.error
import urllib.request
from pathlib import Path

from call import log_in

request = urllib.request.Request("http://127.0.0.1:8000/imports", Path(sys.argv[2]).read_bytes(), method="POST")
request.add_header("Content-Type", "text/csv")
request.add_header("Authorization", "Bearer " + log_in(sys.argv[1]))
try:
    with urllib.request.urlopen(request) as response:
        print(response.status, response.read().decode())
except urllib.error.HTTPError as error:
    print(error.code, error.read().decode())
```

In FastAPI, a parameter of the type `bytes` with `Body(media_type="text/csv")` receives the body as it came.

## What the checker sees

It sends good, repeated, longer, corrected and broken files, and compares the report and the balances. For two equal files at once, it holds the row of the balance until both are waiting, so they are always in the middle of their work together. Then it runs your tests, the ones of the layers and the ones of the limits.

It does not see what happens when the connection falls in the middle: you must reason about it, or stop the service during a long file and look at the table. It also does not read your decision record. Use the rubric before the [solution](solution/README.md).

## Rubric

| Point | 0: missing | 1: with holes | 2: solid |
|---|---|---|---|
| Repetition | The hash of the file is compared | Each line has an identity, and it is searched before the insertion | The table decides, in the transaction of the movement |
| Decision | "Line by line, because Marina asked" | The two ways, without what each one locks | What remains after a failure in each way, and which locks are held for how long |
| Report | A number of errors | Lines and reasons in technical words | Whoever made the spreadsheet can correct it alone |
| Separation | The route reads, decides and writes | The parts are separated, and one rule is copied | The file, the rule and the database are apart, and the movement has one path |

## Extensions

1. Marina wants to see the report **before** anything is recorded. Add a rehearsal. What can it not promise?
2. One day the file has 50,000 lines. What breaks first, and what do you change?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Expiring Reservations](../expiring-reservations/README.md) · [Next: Table Change without Data Loss](../table-change-without-data-loss/README.md)
