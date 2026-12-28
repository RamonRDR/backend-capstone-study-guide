# Capstone Reference

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

- [Requirements and Issues](requirements-and-issues/README.md): How to turn what the client says into work that someone can start and finish.
- [Design and Decisions](design-and-decisions/README.md): Short forms to decide, write the reason and review the design before it becomes code.
- [API Conventions](api-conventions/README.md): What every client of Stockhouse can expect from the API. Tokens and long answers are shortened.
- [Errors and Status Codes](errors-and-status-codes/README.md): The refusals of Stockhouse: when each one appears and what the client can do. The bodies are shortened.
- [Database Patterns](database-patterns/README.md): Rules and queries in PostgreSQL that keep the stock right and answer real questions.
- [Migration Steps](migration-steps/README.md): How to change the tables with Alembic without losing data. Every command runs in the folder of the project.
- [Transactions and Concurrency](transactions-and-concurrency/README.md): What keeps the stock right when several requests arrive together.
- [Access and Security Checks](access-and-security-checks/README.md): Who may do what, what may come in and what must never appear. All of it is for your own service.
- [Testing Patterns](testing-patterns/README.md): Ways to prove the rules of Stockhouse, with a real PostgreSQL where it matters.
- [Container and Pipeline Commands](container-and-pipeline-commands/README.md): From a clean copy to an image, a pipeline and a version. The Docker commands need Docker with Compose.
- [Logs and Diagnosis](logs-and-diagnosis/README.md): What to look at when something fails, from the outside to the inside. Look first, and change later.
- [Delivery Checklists](delivery-checklists/README.md): Short lists for the days when someone else depends on the project.

[Guide](../README.md)
