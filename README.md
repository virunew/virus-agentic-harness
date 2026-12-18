# Agentic coding methodology (Desk Clerk)

This repository teaches one **agentic coding method**: shared written rules, ExecPlans, test-first work, and durable decisions in `docs/`. The runnable example is **Desk Clerk** — it reads JSON Lines tickets, accepts valid rows idempotently, records failures, and serves a one-page status view. The app is the prop; the method is the subject.

| Topic | Where to read |
| --- | --- |
| How agents work here | [docs/references/agent-operating-policy.md](docs/references/agent-operating-policy.md) |
| Glossary (Desk Clerk) | [docs/references/CONCEPTS.md](docs/references/CONCEPTS.md) |
| How this repo was built | [docs/initial/implementation-spec.md](docs/initial/implementation-spec.md) |
| Bootstrap installer spec | [skills/agent-native-bootstrap/SKILL.md](skills/agent-native-bootstrap/SKILL.md) |
| Standard checklist | [skills/agent-native-bootstrap/references/checklist.md](skills/agent-native-bootstrap/references/checklist.md) |

---

## Set up another repository with this method

Use **agent-native bootstrap** to copy the harness into your own git repo: `PLANS.md`, `docs/`, agent entry files (`AGENTS.md`, `CLAUDE.md`, Copilot instructions), Cursor technology rules, hooks, and `.agent-native/config.json`. Stack-specific rules apply when the repo uses Python, Next.js, Ansible, or React Native / Expo.

### Agent-driven setup (recommended)

You do not need to run the installer by hand. A coding agent that can read skills and run shell commands can do preview → conflict review → apply → acceptance.

#### 1. Give the agent the bootstrap skill

Pick one path:

- **From this repo (no zip):** clone or open `agentic-coding-methodology` and point the agent at  
  `skills/agent-native-bootstrap/SKILL.md`. Scripts live in `skills/agent-native-bootstrap/scripts/`.
- **Packaged skill:** from this repo’s root, build the zip and install it into the agent’s skills directory:

  ```bash
  python -m pytest skills/agent-native-bootstrap/scripts/test_apply.py
  python scripts/package_bootstrap.py
  ```

  Unzip `agent-native-bootstrap.zip` so the skill is available as  
  `~/.cursor/skills/agent-native-bootstrap/` (Cursor),  
  `~/.codex/skills/agent-native-bootstrap/` (Codex), or your Claude Code skills path.

The agent must read `SKILL.md` and follow it: **preview before any write**, show the change list and conflicts, and wait for your confirmation before `--apply`.

#### 2. Open your target project in the agent

Your **target** is the repository you want to bring up to the standard (empty repo or existing app). The methodology repo is only the source of the installer.

#### 3. Paste a starter prompt

Adjust paths, prefix, and test command. Example for **Cursor**, **Codex**, or **Claude Code**:

```text
Use the agent-native-bootstrap skill on my target repository.

Target repo (absolute path): /path/to/my-app
I have not run bootstrap here before: [yes / no — or say "existing" if there is already app code]

Before writing any file:
1. Read skills/agent-native-bootstrap/SKILL.md (or ~/.cursor/skills/agent-native-bootstrap/SKILL.md).
2. Ask me for anything still missing: Beads prefix, fast test command, and production resources agents must not touch.
3. Run apply.py in preview mode only (no --apply) and show me changes:, unchanged:, and conflicts:.
4. If conflicts appear (e.g. Pages vs App Router, existing lint vs Biome), ask how to handle each; prefer backward-compatible options for existing code.
5. Stop until I confirm. Then run the same command with --apply.
6. Run accept.py on the target repo and fix anything it reports.
7. If Beads is new here, tell me to run bd init with the chosen prefix and bd prime.

Technologies: [optional — e.g. react-native, nextjs, python]

Do not commit unless I ask.
```

For a **greenfield** repo, the agent should use `--repo-kind new`. For a repo that already has application code or docs, use `--repo-kind existing`. If `.agent-native/config.json` already exists, treat it as **existing**.

#### 4. What you should see before files are written

The agent runs a preview similar to:

```bash
python3 <path-to-skill>/scripts/apply.py \
  --root "/path/to/my-app" \
  --repo-kind new \
  --prefix "myprefix" \
  --test-command "pytest -q"
```

Add `--technology react-native` (or `nextjs`, `python`, `ansible`) only when detection missed your stack.

You confirm the printed file list and any **conflict** decisions. Only then does the agent add `--apply`.

#### 5. After bootstrap — still agent-friendly

Ask the agent to:

- Run `accept.py` until it passes.
- Record your real fast test command in `.agent-native/config.json` if you change it later.
- Use **`ce-plan`** for the next feature (one goal → `docs/plans/YYYY-MM-DD-NNN-slug-plan.md`) and **`ce-work`** to implement against the plan.

Optional companion skills (install on the machine, not vendored into the repo): `ce-brainstorm`, `grill-me`, `ce-code-review`, `ce-compound`, `learnings-researcher`, `vet-reviews`. See [agent skill map](skills/agent-native-bootstrap/templates/docs/references/agent-skill-map.md).

**React Native / Expo:** a direct `react-native` dependency selects [mobile rules](skills/agent-native-bootstrap/references/technologies/react-native.md) and installs `vercel-react-native-skills` after you confirm apply. **Next.js / React web:** installs `vercel-react-best-practices`. Verify the running app at phone width for mobile UI changes.

---

### Manual setup

Use this when you prefer the shell or when no agent is available.

#### A. Install the bootstrap skill on your machine

From a clone of **this** repository:

```bash
cd /path/to/agentic-coding-methodology
python3 -m venv .venv && source .venv/bin/activate   # optional; tests only need pytest
python -m pytest skills/agent-native-bootstrap/scripts/test_apply.py
python scripts/package_bootstrap.py
```

Extract `agent-native-bootstrap.zip` into your skills directory, or call scripts directly:

```bash
skill=/path/to/agentic-coding-methodology/skills/agent-native-bootstrap
```

#### B. Choose parameters

| Parameter | Example | Notes |
| --- | --- | --- |
| `--root` | `/path/to/my-app` | Git root of the target repo |
| `--repo-kind` | `new` or `existing` | Existing = already has code or prior bootstrap |
| `--prefix` | `dc` | Beads prefix; stored in `.agent-native/config.json` |
| `--test-command` | `source scripts/activate_test_env.sh && pytest` | Must match how you run fast checks |
| `--technology` | `react-native` | Only if auto-detection misses your stack |

#### C. Preview (writes nothing)

```bash
python3 "$skill/scripts/apply.py" \
  --root "/path/to/my-app" \
  --repo-kind new \
  --prefix "myprefix" \
  --test-command "pytest -q"
```

Read `changes:`, `unchanged:`, and `conflicts:`. Resolve conflicts before continuing.

#### D. Apply (after you are satisfied)

Same command with `--apply` appended.

#### E. Acceptance

```bash
python3 "$skill/scripts/apply.py" --root "/path/to/my-app" --repo-kind existing   # optional refresh preview
python3 "$skill/scripts/accept.py" --root "/path/to/my-app"
```

Fix anything `accept.py` reports, then re-run until clean.

#### F. Beads (optional)

If the checklist expects issue tracking:

```bash
cd /path/to/my-app
bd init    # use the prefix you chose
bd prime
```

Plan ↔ epic sync is documented in the target repo’s `docs/references/execplan-beads.md` after bootstrap.

#### G. Verify a refresh on an already bootstrapped project

From this methodology repo, with `project` set to the target checkout:

```bash
skill=skills/agent-native-bootstrap
python "$skill/scripts/apply.py" --root "$project" --repo-kind existing
python "$skill/scripts/accept.py" --root "$project"
diff -ru "$skill/templates/hooks" "$project/.agent-native/hooks"
```

An empty change list and a passing acceptance check can still differ from the latest hook templates. Review `diff` before overwriting local hook customizations.

Hook behavior to spot-check:

- **Session start** lists ready work once; native Beads hooks load workflow context.
- **After edits**, formatting uses project-local Biome or Prettier when installed.
- **On stop**, a cached successful test run applies only at the same clean git revision.
- **Plans** point at `docs/references/execplan-beads.md`; run `python3 scripts/plan_beads_link.py` from the target repo when linking plans to epics.

---

## Desk Clerk — run the training app

Install and test (tests load **`env.test` only**, never the demo database):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
source scripts/activate_test_env.sh && pytest
```

Demo (uses `env.demo` and `var/demo/`):

```bash
source .venv/bin/activate
set -a && source env.demo && set +a
python -m deskclerk.batch --input samples/tickets.jsonl
python -m deskclerk.web --port 8765
```

Open `http://127.0.0.1:8765/`.

---

## Contribute to the bootstrap skill in this repo

Edit [skills/agent-native-bootstrap/SKILL.md](skills/agent-native-bootstrap/SKILL.md) and technology files under `skills/agent-native-bootstrap/references/technologies/`. Re-run `test_apply.py` and `package_bootstrap.py` before sharing the zip.

Add a new stack by following [skills/agent-native-bootstrap/references/technologies/README.md](skills/agent-native-bootstrap/references/technologies/README.md) and registering it in `scripts/apply.py`.