# Test plan

The order is the one of the risks in [plan.md](plan.md) and [security.md](security.md): what would cost Marina more comes first.

| Risk | Level of the test | File |
|---|---|---|
| Two sales pass through the same units | Simultaneous requests, with a real PostgreSQL | `test_simultaneous.py` |
| A rule accepts what it should refuse | The rule alone, without server and database | `test_rules.py` |
| The balance and its history disagree | Through the API, and a query after each test | `test_stock.py` |
| A migration loses or changes old data | Migrations with rows already in the tables | `test_migrations.py` |
| An operation is open, or a role does too much | Through the API, for each operation of the contract | `test_access.py` |
| A client stops working after a change | The contract against `contract.json`, without database | `test_contract.py` |
| Strange values stop the service | Through the API | `test_limits.py` |
| A list repeats or loses lines | Through the API | `test_catalog.py` |
| A wrong row enters by another door | SQL against the rules of the tables | `test_database.py`, `test_queries.py` |
| The service says that it is ready when it is not | Through the API, with three states of the database | `test_service.py` |
| A setting is missing or shown, or the public password reaches the shop | The function alone | `test_settings.py` |
| A failure cannot be found, or the log says too much | Through the API, reading the lines | `test_logs.py` |
| Two copies migrate at the same time | A migration that must wait, with a real PostgreSQL | `test_migrations.py` |
| The code, the contract, the changelog and the tag name different versions | The files alone | `test_version.py` |
| The image does not start from a clean copy | The pipeline builds it and starts everything | `.github/workflows/pipeline.yml` |
| The code grows in the wrong direction | The imports of each file | `test_layers.py` |

## What it does not test

- Speed with many people. Nobody asked for a number.
- PostgreSQL, FastAPI and scrypt, which have their own tests.
- The network between the shop and the service.

## Who tests the tests

`python tools/judge.py` plants sixteen defects, one at a time, in a copy of the project. Each one must make the suite fail. When a real defect escapes, first add it to `tools/defects.json`, see it missed, and only then write the test.
