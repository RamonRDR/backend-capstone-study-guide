# Changelog

[English](CHANGELOG.md) · [Português](docs/localized/CHANGELOG.pt-BR.md) · [Español](docs/localized/CHANGELOG.es.md)

## 1.0.0

[Release notes](docs/releases/v1.0.0.md)

The first version has the complete curriculum in three languages, the seven milestones of Stockhouse, the practice folders, the projects, the reference, the assessments, the integration contract and the V1 visual identity.

### Development history

- Basic documents, a small sample project and CI on Ubuntu and Windows.
- Sprint 1: foundation documents, ten ADRs, the planned curriculum (12 modules, 96 entries) with its schema and validator, the overlap map and Stockhouse 0.1 with PostgreSQL, which replaces the sample project.
- Sprint 2: M00 with seven lessons and answers, and the checker that the learner uses on each milestone, proven in CI with eight planted defects.
- Sprint 3: M01, M02 and M03 with 24 lessons and answers, and Stockhouse 0.2 with migrations, sample data, queries and its project documents, proven in CI with six more planted defects.
- Sprint 4: M04, M05 and M06 with 22 lessons and answers, and Stockhouse 0.3 to 0.5 with movements, transfers, reservations, login, roles, authors and a suite that judges itself, proven in CI with 27 more planted defects.
- Sprint 5: M07 and M08 with 15 lessons and answers, the M10 reference with 100 entries, and Stockhouse 0.6 and 1.0 with an image, a rehearsal of the shop, workflows, one log line for each request and the pages that close the project, proven in CI from a clean copy and with eight more planted defects.
- Sprint 6: eight projects (M09) with commented solutions, and 36 quizzes, 12 challenges, 24 technical questions and three mock interviews (M11), all with answers. `practice/exercise.py` starts and checks the projects and challenges. CI proves that each answer passes, that each start does not, and that 102 planted defects are rejected.
- Sprint 7: a final review of the whole guide, the integration contract, the handoff page and a reference consumer that refuses changed or unsafe content. The release workflow of Stockhouse 0.6 and 1.0 now starts the exact image before it publishes it.
- Sprint 8: the visual identity, with a stone arch in olive green, the final README in three languages, the full curriculum page, and checks that compare them with their data.
- Sprint 9: release notes in three languages, with their numbers compared with the curriculum, and the version in the README. The content did not change.
