# Audit

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Checked locally on 2026-12-28 on Linux:

- The foundation validator, the curriculum validator and the unit tests pass, with the standard library only.
- Stockhouse 0.1 passes its tests with PostgreSQL 17 in Docker and with PostgreSQL 16 installed directly. In both it starts, reports its version, stays alive when the database stops and is ready again when the database returns.
- Every link of the overlap map leads to a file that exists in the published release, in the three languages.

Repository read back on 2026-12-28: public, MIT, `main` at `2c64c2e`. The ruleset `main protection` (30489965) is active and requires the four checks in strict mode.

Not verified by this record: the GitHub runners and Codex Review. Their evidence belongs to the PR.

## Sprint 2

Sprint 1 closed on 2026-12-28: PR 2 squashed as `9b39642`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux, with Python 3.13 and PostgreSQL 17 in Docker:

- The commands of M00 were run in a separate folder, as a learner does, and the outputs shown come from them.
- The checker accepts Stockhouse 0.1 with the database running and stopped, and rejects the eight planted defects, each with the exact problems expected. Four of them pass while the database is running, and the lesson about `/ready` shows why both states matter.
- The links to other guides lead to published releases, in the three languages.

Not verified: the installation of Python, Docker and PostgreSQL, which was read in the official documentation. The PowerShell commands that copy files and handle the variable were run with PowerShell 7 on Linux, not on Windows; the activation script and `curl.exe` were not run.

## Sprint 3

Sprint 2 closed on 2026-12-28: PR 3 squashed as `85e3943`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux, with Python 3.13 and PostgreSQL 17 in Docker:

- The commands of M02 and M03 that touch the service were run in separate folders, as a learner does, and the outputs shown come from them. The path of M03 ends in Stockhouse 0.2, with 32 tests and no problem in the checker.
- Stockhouse 0.2 migrates an empty database, loads the sample data twice and passes its tests. The checker rejects its six planted defects with the database running, empty and stopped.
- The experiment of M01 sells 20 units when there are 5. CI repeats it and checks that its table is gone.
- `alembic check` does not see a missing `CHECK` constraint with this configuration. The lesson says so, and a test tries to break each rule.

Not verified: the lessons on Windows, the paths of M01 to M03 without Docker, and the screens of GitHub. The PowerShell commands of these modules were read or parsed, and only some were run, with PowerShell 7 on Linux. The measurements of the index lesson belong to one machine. The definitions of HTTP status codes were not compared with RFC 9110.

## Sprint 4

Sprint 3 closed on 2026-12-28: PR 4 squashed as `cd07dcd`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux, with Python 3.13 and PostgreSQL 17 in Docker:

- The commands of M04, M05 and M06 were run in separate folders, as a learner does, each path starting from the previous milestone, and the outputs shown come from them. The paths end in Stockhouse 0.3, 0.4 and 0.5, with no problem in the checker.
- The suites of the milestones pass with 108, 150 and 175 tests. The checker rejects 12, 12 and 3 planted defects.
- The suite of 0.5 notices its 12 planted defects. The suite of 0.4 does not see four of them, and one more makes it run without end. M06 teaches with these holes, so 0.3 and 0.4 keep them.
- The experiment of M01 sells units that do not exist, and the fixed one of M04 does not. CI repeats both.
- The writing of the lessons found defects in our own service. Now the error of the database hides the values of the statement, which included the hash of a password, and a failed migration closes its connection from 0.5 on. The name with a capital letter, which can be added and never log in, is written as an open item.

Not verified: the lessons on Windows and without Docker, and their commands in Windows PowerShell 5.1. CI runs the milestones and the checker on Windows, but not the steps of the lessons. The times and the memory measured belong to one machine. The loss of a key saved in its own transaction was reasoned, not run. The definitions of HTTP status codes were not compared with RFC 9110. The planted defects prove only that these defects are noticed.

## Sprint 5

Sprint 4 closed on 2026-12-28: PR 5 squashed as `6b545e1`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux, with Python 3.13, Docker with Compose and PostgreSQL 17:

- The commands of M07 and M08 were run in separate folders, as a learner does, from 0.5 to 0.6 and from 0.6 to 1.0. The paths end with 189 and 204 tests, no problem in the checker, and 14 and 16 planted defects noticed.
- A clean copy of 0.6 and of 1.0 builds its image and starts with one command. The process is not root, and the image has only four names. With the settings of the shop, the same image refuses the public password and the sample people. CI repeats this on Ubuntu.
- A copy of the data was restored in another database, the database was stopped and started under the service, and version 0.6.0 ran on the data of 1.0.0.
- The writing of the lessons found gaps in our own pages. `delivery.md` now says that an old image needs `--no-deps` after a new migration, that `/ready` does not read the rows, and how to migrate without stopping the sales. `closing.md` admits that a forgotten password has no command, and that a 503 may be wrong when the connection falls at the commit.
- CI found a test that depended on luck. In 0.5, 0.6 and 1.0, the test of the repeated delivery missed its planted defect 4 times in 20 runs here. Now it decides the order itself and noticed it 20 times in 20, and so does the one of opposite transfers. The answer of M06 tells this story.
- The 76 official pages of the reference were opened.

Not verified: the workflows of the learner on GitHub, which were checked with actionlint and by running their steps here; publishing an image or a release; the lessons on Windows and with an installed PostgreSQL. CI on Windows runs the milestones and the checker with a native PostgreSQL, but no container. The pages for the next person were not tried by someone who never saw the project. The case of the 503 at the commit was found by reading, not reproduced. In the reference, two anchors of official pages and the text of the status codes in RFC 9110 were not confirmed. The times and sizes belong to one machine.

## Sprint 6

Sprint 5 closed on 2026-12-28: PR 6 squashed as `3cb3eff`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux, with Python 3.13 and PostgreSQL 17 in Docker:

- The fixed tests accept the 20 answers of the projects and challenges, and reject the 20 starts and the 102 planted defects, each with the exact tests expected. CI repeats all of it on Ubuntu, and the answers and starts on Windows.
- The tests of simultaneous requests decide the order themselves. Each was run at least 20 times with the same result.
- The outputs in the solutions come from real runs. The service of the project of your own was really built to write its example, and its demonstration was never presented to anyone, as the page says.
- The answers of 15 quizzes are proved by running them, and CI repeats this on both systems. The others were reviewed by reading, with the documentation or with a separate run.
- The people, shops and schools are invented. The security content is defensive.

Not verified: the projects and challenges on a Windows machine, step by step as a learner; CI there runs only their tests. Nobody else has followed a project from start to end, and no external person reviewed the model answers. The hours of each project are estimates. Passing the checker does not prove that the work is good: each page says what the checker does not see.

Two known limits stay for the final review. The example workflow `release.yml` tests one image and publishes another one, built again from the same commit; a quiz says it openly. The suite of 1.0 does not look at the second warehouse after a reservation, and a project teaches with this hole.

## Sprint 7

Sprint 6 closed on 2026-12-28: PR 7 squashed as `70c1dc2`. The pull request had the four required checks green.

Checked locally on 2026-12-28 on Linux:

- Read in Portuguese: the lessons and answers of M00 to M08 and the reference. Long code examples were cut in this reading, because the checkers and the runs of the earlier sprints cover them. Read in English, during Sprint 6 and now: the projects, quizzes, challenges, questions and mock interviews. Read as samples: lessons and answers of M02 and M05, a quiz, most of the challenges, a mock interview, a project and a reference page in Spanish, and lessons and answers of M04 and M07 in English.
- A comparison of the 142 pages that exist in three languages found the same code, headings, lists and tables. The 4 differences left are a placeholder with a translated name, in two decision records. All were reviewed.
- Corrected: the release workflow of milestones 0.6 and 1.0 published an image that no test had started. It now builds once, starts that image, checks the answer and the user without root, and only then publishes it. The build, start and check steps ran locally for both milestones. The login and the publication ran nowhere, because that needs a real tag in a repository of the learner.
- Corrected: the Portuguese and Spanish pages called the two warehouses "North" and "South" in some modules and by the translated names in others. They now use the translated names in the text and the codes in the examples.
- The 102 files of other study guides that this guide links to exist in the published tag of each guide.
- The reference consumer accepts the frozen files of this version and refuses each invalid case in the tests. It reads the content and never executes it.

One limit stays on purpose: the suite of 1.0 does not look at the second warehouse after a reservation, and a project teaches with this hole.

Not verified: the external documentation links were read in the earlier sprints and were not opened again. A site does not use the content yet, so nobody saw it there. No person has followed the guide from start to end, and mistakes may remain in the Spanish and English pages that were not read again.

## Sprint 8

Sprint 7 closed on 2026-12-28: PR 8 squashed as `34f4e65`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux:

- The maintainer chose the symbol A, a stone arch with its top stone in place, and the olive green `#5C940D` from a sheet with four symbols and three colors.
- The olive green has a contrast of 5.14:1 with the navy background and 3.36:1 with the light one, so it is used in shapes, not in small text. At 24 pixels, the stones of the arch, the book and the code symbol lose detail.
- The name of the guide is long, so the title of the banner is a little smaller than in the other guides, and the study badges say "Capstone".
- The 27 shared badges are equal, byte by byte, to the ones in the Learning Hub at the commit recorded in the provenance.
- The README was seen in a simulation of GitHub, on desktop and mobile widths, light and dark. The technical badges were approximations, because their site was not reachable from there.
- The numbers of the technical badges come from the logs of the run on `main` that the README links: 72 repository tests, 204 tests of Stockhouse 1.0, 142 proofs of the exercises and 15 proved quizzes.
- The README does not link the Docker and CI/CD guides, because their versions 1.0.0 are not published yet.

Not verified by this record: the README on GitHub itself, how each site shows the preview image, which the maintainer uploads in the settings of GitHub, and Windows and Codex Review, which belong to the PR.

## Sprint 9

Sprint 8 closed on 2026-12-28: the maintainer approved the art and the README, and PR 9 was squashed as `e059ba4`, with the four required checks green on `main`.

Checked on 2026-12-28:

- The README now uses the numbers of that run on `main`: 83 repository tests, 204 tests of Stockhouse 1.0, 142 proofs of the exercises and 15 proved quizzes.
- The numbers of the release notes are compared with the curriculum and the assessments, and a test proves that a wrong number is found.
- The description, the website, the MIT license and the 20 topics of the repository match the content and need no change.
- The first run of this sprint failed once on Windows: the database refused or did not answer the step that prepares a quiz, and the log did not say why. The cause is not known. Now a failed step prints its message, and the end of the log of the server.
- This sprint changes only the presentation, the notes, the records and the checks. The frozen paths are equal to the ones of `e059ba4`.

This record is part of the version, so it was written before the tag. The tag, the release and the preview image are checked after the publication, outside this file.
