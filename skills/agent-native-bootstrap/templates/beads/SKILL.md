---
name: beads
description: Use when this repository tracks work with bd, or when an ExecPlan with a Plan ID is created or its work units change.
---

# Beads

Run `bd prime` only if workflow context is missing or stale. If it prints nothing, run `bd where`. If there is no tracker, stop. Do not create one and do not point `BEADS_DIR` at another repository.

## Everyday commands

```bash
bd ready
bd show <id>
bd update <id> --claim
bd create "Short title" --description="Why it exists and what to do" --type=task --priority=2
bd close <id> --reason="Completed"
bd export -o .beads/issues.jsonl
```

Do not use `bd edit`. Do not use a markdown TODO file as the task list. Do not commit or push unless the user asks.

## ExecPlan sync

Follow `docs/references/execplan-beads.md` for every plan edit.
