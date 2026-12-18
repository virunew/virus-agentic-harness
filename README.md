# Desk Clerk

Desk Clerk reads a JSON Lines file of tickets, keeps the valid ones, and records the lines it could not accept. Running the same file again does not store a ticket twice. A one-page status view shows how many tickets are accepted and which failures are still on record.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
source scripts/activate_test_env.sh && pytest
```

Demo, from the repository root, after the install above:

```bash
source .venv/bin/activate
set -a && source env.demo && set +a
python -m deskclerk.batch --input samples/tickets.jsonl
python -m deskclerk.web --port 8765
```

Open `http://127.0.0.1:8765/`. The demo database is `var/demo/`. Tests never use it.

The method lives in [docs/references/agent-operating-policy.md](docs/references/agent-operating-policy.md). The bootstrap spec is [docs/initial/implementation-spec.md](docs/initial/implementation-spec.md).

## Agent-native bootstrap

Edit [the bootstrap skill](skills/agent-native-bootstrap/SKILL.md) under `skills/agent-native-bootstrap/`. It includes React Native and Expo support. A direct `react-native` dependency selects the mobile rules. Preview the install before applying it, even on a first install.

Run these commands from the repository root with the virtual environment active. Include the rebuilt archive with source changes.

```bash
python -m pytest skills/agent-native-bootstrap/scripts/test_apply.py
python scripts/package_bootstrap.py
```

Extract `agent-native-bootstrap.zip` into your agent's skills directory to install the packaged version. Existing projects keep their hook scripts on refresh. Compare those scripts with the new templates when upgrading.

### Verify an existing project after a refresh

Run these checks from the methodology repository with `project` set to the absolute path of the bootstrapped checkout. The preview reads its saved configuration.

```bash
skill=skills/agent-native-bootstrap
python "$skill/scripts/apply.py" --root "$project" --repo-kind existing
python "$skill/scripts/accept.py" --root "$project"
diff -ru "$skill/templates/hooks" "$project/.agent-native/hooks"
```

An empty change list and passing acceptance check can coexist with older hooks. Review the differences before merging them so local customizations survive.

- **Session start** should list ready work once. Native Beads hooks load workflow context.
- **After edits**, check that the project-local Biome binary runs even when Biome is absent from the shell path.
- **On stop**, a cached successful check applies only to the same clean Git revision. A changed working tree must run the check again.
- **Plan tracking** should point agents to `docs/references/execplan-beads.md`. Run `python3 scripts/plan_beads_link.py` from the target checkout.

For React Native projects, also check the [mobile rules](skills/agent-native-bootstrap/references/technologies/react-native.md) and installed `vercel-react-native-skills` against the running app. Verify shared colors, screen behavior and navigation at phone width. Run the project's lint, type and application tests separately. Record required environment variables in the target project's configuration guide, including when none are required.
