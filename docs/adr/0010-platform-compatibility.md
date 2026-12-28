# Platforms and versions

[English](0010-platform-compatibility.md) · [Português](0010-platform-compatibility.pt-BR.md) · [Español](0010-platform-compatibility.es.md)

**Status:** proposed in the foundation PR, and accepted only with its authorized squash.

CI verifies Python 3.12 on the GitHub `ubuntu-latest` and `windows-latest` runners. The guide teaches PostgreSQL 17: the pinned image on Ubuntu, and on Windows the version that the runner brings, which was 17 when this record was written. The runner labels and their programs change over time, so a result belongs to the date of its run. Linux containers are verified only on Ubuntu. macOS, ARM machines and other PostgreSQL versions are not tested in CI, and the guide says so. Commands are shown for Bash and PowerShell where they differ.

Changes go through a reviewed ADR, and earlier versions are kept.
