# 0001. Dependencies go in one direction

**Status:** accepted, 2026-12-28

## Context

The routes, the tables and the settings are small now and will grow. If every file may import every other one, a change of the database reaches the routes.

## Options

1. One file for everything. Fast today, and hard to test later.
2. Folders for each feature, each with its own routes and tables. Good for many people, and too much for one.
3. Files by responsibility, with a rule about who may import whom.

## Decision

Option 3. `main.py` receives requests and does not know SQLAlchemy. `database.py` knows PostgreSQL and does not know FastAPI. `models.py` describes the tables. `settings.py` reads the environment and knows nobody.

## Consequences

`tests/test_layers.py` fails when an import breaks the rule. A simple feature touches two or three files. If one of them passes about 300 lines, look at option 2 again.
