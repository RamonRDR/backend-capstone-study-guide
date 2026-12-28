# Backend Capstone Study Guide

[English](README.md) · [Português](docs/localized/README.pt-BR.md) · [Español](docs/localized/README.es.md)

<div align="center">

### Study. Understand. Practice.

<img src="docs/assets/learning-hub/banner.png" alt="Ramon Rodriguez Learning Hub, Backend Capstone Study Guide. Olive green stone arch with its top stone in place inside cyan code braces and hexagon, with an open book. Study. Understand. Practice." width="100%" />

<p align="center"><strong>Choose your language</strong><br/><sub>Available in 3 languages</sub></p>
<p align="center">
  <a href="README.md"><img src="docs/assets/language-badges/language-en-v2.svg" alt="English (EN)" width="207" height="34" /></a>
  <a href="docs/localized/README.pt-BR.md"><img src="docs/assets/language-badges/language-pt-br-v2.svg" alt="Português do Brasil (PT-BR)" width="207" height="34" /></a>
  <a href="docs/localized/README.es.md"><img src="docs/assets/language-badges/language-es-v2.svg" alt="Español (ES)" width="207" height="34" /></a>
</p>

<!-- learning-hub:start -->
<p align="center"><strong>Ramon Rodriguez Learning Hub</strong><br/><sub>Study. Understand. Practice.</sub></p>
<p align="center"><a href="https://github.com/RamonRDR/learning-hub/blob/main/README.md"><img src="docs/assets/learning-hub/badge-en.svg" alt="Explore Learning Hub" width="207" height="34" /></a></p>
<p align="center">
  <a href="https://github.com/RamonRDR/python-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-python-en.svg" alt="Study Python" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/git-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-git-en.svg" alt="Study Git" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/sql-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-sql-en.svg" alt="Study SQL" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/terminal-cli-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-terminal-en.svg" alt="Study Terminal" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/http-api-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-http-api-en.svg" alt="Study HTTP &amp; API" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/fastapi-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-fastapi-en.svg" alt="Study FastAPI" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/software-testing-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-software-testing-en.svg" alt="Study Software Testing" width="207" height="34" /></a>
  <a href="README.md" title="Current guide"><img src="docs/assets/learning-hub/study-backend-capstone-en.svg" alt="Study Backend Capstone (Current guide)" width="207" height="34" /></a>
  <br/><sub>Current guide: Backend Capstone</sub>
</p>
<p align="center"><a href="docs/specs/project-foundation/overlap-map.md">What the other guides already teach</a></p>
<!-- learning-hub:end -->

<p align="center"><sub>Created and maintained by Ramon Rodriguez</sub></p>
<p align="center">
  <a href="https://www.linkedin.com/in/ramon-e-rodriguez/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-0A66C2" /></a>
  <a href="https://ramonrodriguez.com.br/"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-334155" /></a>
  <a href="https://rdrlabs.com.br/"><img alt="RDR Labs" src="https://img.shields.io/badge/RDR%20Labs-0F766E" /></a>
  <a href="https://github.com/RamonRDR"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-24292F" /></a>
</p>

<hr />

<!-- technical-badges:start -->
<p align="center"><strong>Technology &amp; Continuous Integration</strong></p>
<p align="center">
  <a href=".github/workflows/quality.yml"><img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB" /></a>
  <a href="docs/adr/0010-platform-compatibility.md"><img alt="CI runners Ubuntu · Windows" src="https://img.shields.io/badge/CI%20runners-Ubuntu%20%C2%B7%20Windows-334155" /></a>
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/workflows/quality.yml"><img alt="GitHub Actions Quality" src="https://github.com/RamonRDR/backend-capstone-study-guide/actions/workflows/quality.yml/badge.svg?branch=main" /></a>
</p>

<hr />

<p align="center"><strong>Tools &amp; Dependencies</strong></p>
<p align="center">
  <a href="stockhouse/1.0/requirements/runtime.in"><img alt="FastAPI 0.169.1" src="https://img.shields.io/badge/FastAPI-0.169.1-176B87" /></a>
  <a href="stockhouse/1.0/requirements/runtime.in"><img alt="SQLAlchemy 2.1.10" src="https://img.shields.io/badge/SQLAlchemy-2.1.10-176B87" /></a>
  <a href="stockhouse/1.0/requirements/runtime.in"><img alt="Alembic 1.20.1" src="https://img.shields.io/badge/Alembic-1.20.1-176B87" /></a>
  <a href="stockhouse/1.0/compose.yaml"><img alt="PostgreSQL 17" src="https://img.shields.io/badge/PostgreSQL-17-176B87" /></a>
  <a href="docs/adr/0003-dependency-policy.md"><img alt="Actions full commit SHA" src="https://img.shields.io/badge/Actions-full%20commit%20SHA-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Testing &amp; Execution</strong></p>
<p align="center">
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Repository tests 72 PASS" src="https://img.shields.io/badge/Repository%20tests-72%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Stockhouse 1.0 tests 204 PASS" src="https://img.shields.io/badge/Stockhouse%201.0%20tests-204%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Exercise proofs 142 PASS" src="https://img.shields.io/badge/Exercise%20proofs-142%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Proved quizzes 15 PASS" src="https://img.shields.io/badge/Proved%20quizzes-15%20PASS-2E7D32" /></a>
</p>

<hr />

<p align="center"><strong>Documentation &amp; Repository Integrity</strong></p>
<p align="center">
  <a href="docs/curriculum.md"><img alt="Documentation EN · PT-BR · ES" src="https://img.shields.io/badge/Documentation-EN%20%C2%B7%20PT--BR%20%C2%B7%20ES-176B87" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Curriculum PASS" src="https://img.shields.io/badge/Curriculum-PASS-2E7D32" /></a>
  <a href="docs/learning-hub/handoff.md"><img alt="Integration contract schema 1" src="https://img.shields.io/badge/Integration%20contract-schema%201-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Engineering &amp; Development</strong></p>
<p align="center">
  <a href="projects/supplier-registry/README.md"><img alt="Practical projects 8" src="https://img.shields.io/badge/Practical%20projects-8-3F6B0A" /></a>
  <a href="reference/README.md"><img alt="Reference entries 100" src="https://img.shields.io/badge/Reference%20entries-100-3F6B0A" /></a>
  <a href="docs/specs/project-foundation/specification.md"><img alt="SDD Specifications" src="https://img.shields.io/badge/SDD-Specifications-3F6B0A" /></a>
</p>

<sub>Verified snapshot: <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711">GitHub Actions run 52286584711</a>, main 34f4e65, tree c6eea915, 2026-12-28 UTC. The numbers are from that run on Ubuntu, not live. On Windows, the planted defects of the exercises do not run. The groups are different: do not add them.</sub>
<!-- technical-badges:end -->

</div>

A free, independent guide in which you build one backend service from start to finish, in English, Portuguese and Spanish. You turn the request of a client into a plan, design the API and the database, protect the stock from simultaneous requests, test, package, document and demonstrate version 1.0.0. The project is Stockhouse, the stock API of a fictional company, with Python, FastAPI and PostgreSQL.

**Status:** in development. The 12 modules are published, and version 1.0.0 is not released yet.

## How to study

Start with M00 and follow the order of the table below. The [full curriculum](docs/curriculum.md) lists every entry. Your service grows in a folder of your own, through seven milestones. The `stockhouse` folder has the finished code of each one, so you can compare it with yours or start again from any point. When you finish a milestone, a [checker](practice/check.py) tests your service and says what is still missing. Only then open the answers of the module.

After the lessons, use M09 for the projects, M10 to look things up, and M11 for quizzes, challenges and mock interviews.

## Prerequisites

You need to read and write simple Python, and to know the basics of SQL, HTTP, Git, FastAPI and automated tests. The guide does not teach them again from the start: the [readiness check](modules/m00/readiness-check/README.md) has short tasks and says which part of the other guides to review.

To follow the project, you need Git, Python 3.12 or newer, and Docker or PostgreSQL 17. [Preparing the Environment](modules/m00/preparing-the-environment/README.md) shows both ways. Without Docker, a few container parts of M07 and M08 are for reading. No account or paid service is needed, and the data is fictional.

CI tests every milestone on Ubuntu, with PostgreSQL in Docker, and on Windows, with PostgreSQL installed. macOS was not tested.

## Learning roadmap

<table align="center">
<thead><tr><th scope="col">ID</th><th scope="col">Module</th><th scope="col">First entry</th><th scope="col">Entries</th></tr></thead>
<tbody>
  <tr><td>M00</td><td>Getting Started</td><td><a href="modules/m00/what-is-a-capstone/README.md">What a Capstone Is</a></td><td align="right">7</td></tr>
  <tr><td>M01</td><td>From Request to Plan</td><td><a href="modules/m01/asking-the-right-questions/README.md">Asking the Right Questions</a></td><td align="right">8</td></tr>
  <tr><td>M02</td><td>Architecture &amp; Contract</td><td><a href="modules/m02/naming-the-domain/README.md">Naming the Domain</a></td><td align="right">8</td></tr>
  <tr><td>M03</td><td>Data &amp; Migrations</td><td><a href="modules/m03/from-domain-to-tables/README.md">From Domain to Tables</a></td><td align="right">8</td></tr>
  <tr><td>M04</td><td>Rules &amp; Flows</td><td><a href="modules/m04/first-complete-slice/README.md">The First Complete Slice</a></td><td align="right">8</td></tr>
  <tr><td>M05</td><td>Access &amp; Basic Security</td><td><a href="modules/m05/who-may-do-what/README.md">Who May Do What</a></td><td align="right">7</td></tr>
  <tr><td>M06</td><td>Testing the Service</td><td><a href="modules/m06/a-test-plan-by-risk/README.md">A Test Plan by Risk</a></td><td align="right">7</td></tr>
  <tr><td>M07</td><td>Container &amp; Pipeline</td><td><a href="modules/m07/an-image-for-stockhouse/README.md">An Image for Stockhouse</a></td><td align="right">8</td></tr>
  <tr><td>M08</td><td>Operation &amp; Delivery</td><td><a href="modules/m08/logs-that-answer-questions/README.md">Logs That Answer Questions</a></td><td align="right">7</td></tr>
  <tr><td>M09</td><td>Practical Projects</td><td><a href="projects/supplier-registry/README.md">Supplier Registry</a></td><td align="right">8</td></tr>
  <tr><td>M10</td><td>Capstone Reference</td><td><a href="reference/requirements-and-issues/README.md">Requirements and Issues</a></td><td align="right">12</td></tr>
  <tr><td>M11</td><td>Practice &amp; Technical Interviews</td><td><a href="quizzes/junior/README.md">Junior Quiz</a></td><td align="right">8</td></tr>
</tbody>
</table>

Modules: 12 · Entries: 96 · Projects: 8 · Quizzes: 36 · Challenges: 12 · Interview questions: 24 · Mock interviews: 3

## Practice and interviews

- **Projects:** [Supplier Registry](projects/supplier-registry/README.md) is the first of eight, each with a rubric and a separate solution.
- **Quizzes:** [Junior](quizzes/junior/README.md) · [Mid-level](quizzes/mid/README.md) · [Senior](quizzes/senior/README.md)
- **Challenges:** [twelve broken copies of Stockhouse to repair](challenges/README.md), with a checker.
- **Interviews:** [technical questions](interviews/questions/README.md) and mock interviews: [Junior](interviews/mocks/junior/README.md) · [Mid-level](interviews/mocks/mid/README.md) · [Senior](interviews/mocks/senior/README.md)

The levels are study goals, not a promise of a job or a certification.

## Visual identity

The [V1 visual identity](docs/assets/learning-hub/README.md) has the mark, the credits and the downloads.

## More about the guide

- [Roadmap](docs/roadmap.md)
- [Handoff to Learning Hub](docs/learning-hub/handoff.md)
- [Specification](docs/specs/project-foundation/specification.md)
- [What the other guides already teach](docs/specs/project-foundation/overlap-map.md)
- [Contributing](CONTRIBUTING.md)
- [MIT License](LICENSE)

Ramon Rodriguez maintains this independent project. Lumen, the client of the project, and its people are invented.
