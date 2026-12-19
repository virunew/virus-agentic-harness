---
name: grill-me
description: Interview the user relentlessly about a plan or design until intent and existing code are reconciled — not just stated intent. Ground in codebase and docs before asking. Use when the user wants to stress-test a plan, get grilled on their design, mentions "grill me", or before drafting an ExecPlan.
---

Interview the user relentlessly about every aspect of a plan until we reach shared understanding. Reconcile **user intent** with **code reality** — not just what the user says they want.

If a question can be answered by exploring the codebase or docs, explore instead of asking.

## Procedure

### 1. Ground before asking

Before the first question, scan the target repo:

- Entry points and the module/area the plan touches
- Related tests and existing patterns/conventions
- Prior art in `docs/` — especially:
  - `docs/plans/` — active ExecPlans and decision logs
  - `docs/solutions/` — past incidents, fixes, patterns (compound-engineering learnings)
  - `docs/architecture/` — architectural decisions and domain context
  - `docs/references/` — operating policy, testing structure, configuration
  - `docs/critical/` — non-negotiable constraints
- Any obviously conflicting files or sibling plans

**Evidence rule:** Every question grounded in code or docs must cite `path:line` (or plan section + evidence). Every answer captured into the plan must record the evidence that settled it.

### 2. Two parallel tracks

Grill on both tracks simultaneously:

**(a) User intent** — problem, scope, success criteria, non-goals, ordering/dependencies between related work.

**(b) Code reality** — how the existing system already handles the things the plan touches.

Surface conflicts between (a) and (b) as **highest-priority questions**.

### 3. Question types (in order of preference)

1. **Contradictions:** "Your plan says X, but `path/to/file.py:42` already does Y. Reconcile?"
2. **Cross-plan conflicts:** "Plan A says X; Plan B says Y. Which is authoritative?"
3. **Reuse opportunities:** "There's an existing `Foo` in `path/foo.py`. Extend, wrap, or replace?"
4. **Missing pieces:** tests, error paths, migrations, rollback, observability, idempotency, embedding refresh — anything the user hasn't named.
5. **Conventions:** naming, file layout, helper extraction, dependency choice — does the plan match repo house style?

### 4. Question discipline

- Ask one blocking question at a time (or a tightly related cluster).
- For each answer, check: did it open new branches? Drill those next.
- Do not ask what you can read from code or docs.
- Capture resolved decisions in working notes for the plan's `Decision Log` and `Surprises & Discoveries`.

### 5. Stop when

- At least **3 consecutive rounds** produce no new branches, **AND**
- Every claim in the plan has either been verified against code/docs or marked as an **explicit assumption**.

OR the user explicitly says "stop grilling / draft the plan."

### 6. Minimum coverage before stopping

Confirm or explicitly assume:

- Problem frame and scope boundaries
- At least one explicit non-goal
- Success criteria and validation command(s)
- Rollback / recovery story for data or operational changes
- Relationship to sibling plans (if any)
- Whether ingestion-time, retrieval-time, or migration-time changes are in scope

## Working notes template

As decisions land, record:

```
- Decision: …
  Rationale: …
  Evidence: `path:line` or `docs/plans/…` section …
  Date/Author: …
```

## Integration with ce:plan

When grilling before an ExecPlan, fold working notes into the plan's `Decision Log`, `Surprises & Discoveries`, and `Context and Orientation`. Flag any plan claim that contradicts code as `[NEEDS RECONCILIATION]` until settled.
