# Execution boundaries

[English](0008-runtime-boundaries.md) · [Português](0008-runtime-boundaries.pt-BR.md) · [Español](0008-runtime-boundaries.es.md)

**Status:** proposed in the foundation PR, and accepted only with its authorized squash.

Every lesson can be read without installing anything and shows its commands and results as text. Practice happens on the learner's machine, with PostgreSQL in a container or installed directly. Only the container lessons of M07 need Docker. Each lesson states how its example was checked: run in CI, run locally or only analyzed. The workflow that publishes the learner's image and release is never started on GitHub by this repository, and the lesson says so.

The guide never calls the local setup a production server. Frontend, microservices, queues, Redis, cloud providers, Kubernetes and paid services are out of scope. Advanced security belongs to a later step of the path. There is no simulator, hosted execution, AI grader or AI interviewer.

Changes go through a reviewed ADR, and earlier versions are kept.
