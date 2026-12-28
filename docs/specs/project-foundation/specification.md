# Specification

[English](specification.md) · [Português](specification.pt-BR.md) · [Español](specification.es.md)

Target: v1.0.0, guide ID `backend-capstone-study-guide`, public under the MIT license. After the guide, a learner has taken a stock service from the request of a client to version 1.0.0, and can demonstrate it, fix it and defend its decisions.

## Scope

- **Included:** requirements, acceptance criteria, architecture decisions, API contract, PostgreSQL, migrations, stock rules, concurrency, authentication, tests, container, pipeline, documentation, diagnosis, demonstration and review with a rubric.
- **Not included:** frontend, microservices, queues, Redis, cloud, Kubernetes, macOS and paid services. Advanced security belongs to a later step of the path.

## Prerequisites

- **Required:** Python, Git, the terminal, SQL, HTTP, a first API with FastAPI and automated tests, at a basic level.
- **Recommended before M07:** basic containers and GitHub Actions.
- **Tools:** Python 3.12, Git and PostgreSQL 17, in a container or installed directly. Docker is needed only in the container lessons of M07. Each lesson can also be read without installing anything.
- **Cost:** none.

## Goals by seniority

These are study goals, not a promise of a job or certification.

- **Junior:** delivers a complete slice with its test, fixes a defect that starts in an issue and presents the service.
- **Mid-level:** protects the balance from simultaneous requests, changes the database without losing data and maintains the pipeline.
- **Senior:** justifies decisions and what was left out, weighs risks and recovers an inherited service.

## Milestones

Each milestone works on its own. See [ADR-0005](../../adr/0005-stockhouse-project.md).

| Milestone | After | What already works |
|---|---|---|
| 0.1 | M02 | The API says whether it is alive and ready. The learner writes the plan, the decisions and the contract; an example is in `docs` of 0.2 |
| 0.2 | M03 | Database created by a migration, with seed data |
| 0.3 | M04 | Entries, withdrawals, transfers and reservations |
| 0.4 | M05 | Login, roles and a record of who did what |
| 0.5 | M06 | Complete test suite with a real database |
| 0.6 | M07 | One command starts everything; the pipeline tests and packages |
| 1.0 | M08 | Defects fixed, documentation and demonstration |

## Planned curriculum

| ID | Module | Entries |
|---|---|---:|
| M00 | Getting Started | 7 |
| M01 | From Request to Plan | 8 |
| M02 | Architecture & Contract | 8 |
| M03 | Data & Migrations | 8 |
| M04 | Rules & Flows | 8 |
| M05 | Access & Basic Security | 7 |
| M06 | Testing the Service | 7 |
| M07 | Container & Pipeline | 8 |
| M08 | Operation & Delivery | 7 |
| M09 | Practical Projects | 8 |
| M10 | Capstone Reference | 12 |
| M11 | Practice & Technical Interviews | 8 |

Total: 96 planned entries (68 lessons, 8 projects, 12 reference categories, 8 assessment chapters). The [manifest](../../../curriculum/manifest.json) says which ones are published.

## Projects

- Junior: Supplier Registry. Add suppliers to Stockhouse, from the table to the tested route.
- Junior: Low Stock Report. Answer which products need to be bought, with a query and a report checked by hand.
- Junior: Defect from an Issue. Fix a defect starting only from the issue of a user and leave a regression test.
- Mid-level: Expiring Reservations. Give reservations a time limit and return the stock once, even with simultaneous requests.
- Mid-level: Repeatable CSV Import. Import a CSV file that can be sent again, with a report of the refused lines.
- Mid-level: Table Change without Data Loss. Split a column in use into a new table without losing data or stopping the previous version.
- Senior: Inherited Service Rescue. Take over a service with defects, order the work by risk and deliver it stable.
- Senior: Your Own Service. Take a service of your choice from the request to a demonstration reviewed with a rubric.

Standard profile: 36 quizzes (12/12/12), 12 challenges (4/4/4), 24 technical questions (8/8/8), 8 projects (3/3/2) and 3 mock interviews (1/1/1; 30/45/60 minutes), ordered Junior/Mid-level/Senior. That is 75 assessment records plus 8 projects. Languages do not multiply counts, and difficulty is recorded separately from recommended seniority.
