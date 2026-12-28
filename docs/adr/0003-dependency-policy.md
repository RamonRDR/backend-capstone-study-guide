# Packages, images and pinned versions

[English](0003-dependency-policy.md) · [Português](0003-dependency-policy.pt-BR.md) · [Español](0003-dependency-policy.es.md)

**Status:** proposed in the foundation PR, and accepted only with its authorized squash.

Stockhouse uses only tools that the earlier steps of the path already teach: FastAPI, SQLAlchemy, Psycopg, Alembic, pytest, PostgreSQL, Docker Compose and GitHub Actions. All the milestones share one set of locked packages in `stockhouse/requirements`, with exact versions and hashes for Linux and Windows. A milestone that builds an image carries a copy of that folder, because an image is built from one folder only, and a test keeps the copies equal. A package enters the lock only in the sprint that uses it. Images are pinned by tag and SHA-256 digest, and actions by full commit SHA. The validators and their tests use only the Python standard library. Versions are reviewed before each release, and an update is a focused PR.

Changes go through a reviewed ADR, and earlier versions are kept.
