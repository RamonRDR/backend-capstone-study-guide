# Requirements and Issues

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

How to turn what the client says into work that someone can start and finish.

## Fact, wish, doubt

Sorts a message of the client before you plan anything. A sentence may go to more than one group.

**Syntax**

```text
Fact:  something that happened, and that someone could show
Wish:  what the client wants to be different
Doubt: what allows two different readings
```

**Example**

```text
Fact:  "Last month we sold 12 lamps that we did not have."
Wish:  "It would be nice to have an app with charts."
Doubt: What does she want to decide with the charts?
```

**Caution:** Do not answer a doubt alone and in silence. If two answers lead to two different services, ask the client.

**Learn:** [The Client and the Request](../../modules/m00/the-client-and-the-request/README.md) · [Documentation](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/managing-labels)

## Requirement with an ID

Says what the service must do, in one line that someone else can check. Tests, issues and decisions point to the ID.

**Syntax**

```text
| ID | Requirement | Origin or check |
```

**Example**

```text
| R3 | Record entries and withdrawals, and never let a balance go below zero | From sentence 3 |
| Q2 | A repeated request changes the stock once | An automated test |
```

**Caution:** "Fast" and "modern" cannot be checked. Find the worry behind the word, or leave it out.

**Learn:** [Writing Requirements](../../modules/m01/requirements/README.md) · [Documentation](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-tables)

## Non-goal

Records something reasonable that stays out of the version, so that nobody discovers it on the day of the delivery.

**Syntax**

```text
| What | Why | When to look at it again |
```

**Example**

```text
| App and charts | The decision behind them is what to buy, and a list answers it | After the first month of use |
```

**Caution:** "Later" is not a moment. Write a sign that someone can notice, and tell the client early.

**Learn:** [Scope and Non-goals](../../modules/m01/scope-and-non-goals/README.md) · [Documentation](https://docs.github.com/en/issues/tracking-your-work-with-issues/administering-issues/closing-an-issue)

## Acceptance example

Shows a rule with real numbers: the state before, one action and the expected result. Each example can become a test.

**Syntax**

```text
| Before | Action | Expected |
```

**Example**

```text
| North has 25 lamps | Withdraw 25 | Accepted. North has 0 |
| North has 25 lamps | Withdraw 26 | Refused, and the answer says that 25 are available. North still has 25 |
```

**Caution:** "Refused" is only half of the result. Say also what the refusal leaves unchanged.

**Learn:** [Acceptance Criteria](../../modules/m01/acceptance-criteria/README.md) · [Documentation](https://docs.pytest.org/en/stable/explanation/anatomy.html)

## Risk line

Names something that may happen, what it would cost and what you will do about it. The most expensive one is tried first.

**Syntax**

```text
| Risk | Chance | Loss | Answer |
```

**Example**

```text
| Two simultaneous sales pass through the same units | High: it already happened | High | An experiment in the first week, and the test of Q1 |
```

**Caution:** "Be careful" is not an answer. Write an action and the moment when it happens.

**Learn:** [Risks and Unknowns](../../modules/m01/risks-and-unknowns/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## Vertical slice

Delivers one small thing from the request to the database, so that the client can try it.

**Syntax**

```text
| Order | What can be shown | Requirements | Milestone |
```

**Example**

```text
| 3 | Record an entry and a withdrawal | R3, Q1 | 0.3 |
| 4 | Transfer between warehouses | R4 | 0.3 |
```

**Caution:** "Create all the tables" is a layer, not a slice: nobody can try it.

**Learn:** [Vertical Slices](../../modules/m01/vertical-slices/README.md) · [Documentation](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)

## Issue text

Describes one piece of work so that a person who missed the conversation can start it and know when to stop.

**Syntax**

```text
Title:      the result
Why:        the requirement and one sentence of context
Ready when: checks with yes or no
Not here:   what someone might add, and should not
```

**Example**

```text
Title:      Refuse a withdrawal beyond the available units
Why:        R3. Two sellers sold 12 lamps that did not exist.
Ready when: withdrawing 26 of 25 is refused, the answer says 25, and the history does not change
Not here:   simultaneous sales (Q1)
```

**Caution:** A public issue is open to anyone. Leave out passwords, real names and logs that you did not read.

**Learn:** [Issues and Milestones](../../modules/m01/issues-and-milestones/README.md) · [Documentation](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-an-issue)

## Estimate and replanning note

Keeps the first range beside the real time and the reason for the difference. The next estimate starts from that reason.

**Syntax**

```text
| Slice | First estimate | Real | What we learned |
```

**Example**

```text
Hours, as an example:
| 2 | 6 to 12 | 14 | The index and the check of the history were not in the estimate |
| 3 | 6 to 10 | | Changed to 8 to 14 after slice 2 |
```

**Caution:** Never erase the first number. When the work does not fit, cut scope with the client, and not tests in silence.

**Learn:** [Estimating and Replanning](../../modules/m01/estimating-and-replanning/README.md) · [Documentation](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)

---

[Guide](../../README.md) · [Reference](../README.md) · [Next: Design and Decisions](../design-and-decisions/README.md)
