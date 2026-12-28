# Stockhouse and its milestones

[English](0005-stockhouse-project.md) · [Português](0005-stockhouse-project.pt-BR.md) · [Español](0005-stockhouse-project.es.md)

**Status:** proposed in the foundation PR, and accepted only with its authorized squash.

One project crosses the whole guide: Stockhouse, the stock API of a fictional company with more than one warehouse. It has seven milestones, 0.1 to 0.6 and 1.0. Each one is a complete copy in its own folder, `stockhouse/<milestone>`, that starts, reaches PostgreSQL and passes its own tests. The finished milestone is the solution of its modules and the starting point of the next ones, so a learner can compare or resume at any moment.

The copies repeat code on purpose. A learner reads one folder, not a history of patches, and CI runs every milestone on every PR, so an old one cannot rot in silence. The alternative, one application with tags or patches, would need less space but would hide the state that a lesson describes. A fix that concerns several milestones is made in all of them in the same PR.

Stockhouse uses PostgreSQL from the first milestone, because simultaneous requests and migrations behave differently in SQLite. It does not copy the inventory projects of the other guides.

Changes go through a reviewed ADR, and earlier versions are kept.
