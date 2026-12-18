import json
import os
import subprocess
import sys
from pathlib import Path

APPLY = Path(__file__).resolve().parent / "apply.py"
ACCEPT = Path(__file__).resolve().parent / "accept.py"


def run(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["AGENT_NATIVE_SKIP_EXTERNAL"] = "1"
    return subprocess.run([sys.executable, str(script), *args], check=False, capture_output=True, text=True, env=env)


def test_dry_run_lists_changes_and_writes_nothing(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("print('hi')\n", encoding="utf-8")
    result = run(
        APPLY,
        "--root",
        str(tmp_path),
        "--prefix",
        "app",
        "--repo-kind",
        "new",
        "--test-command",
        "pytest -q",
        "--forbidden",
        "production database",
    )
    assert result.returncode == 0, result.stderr
    assert "preview: yes" in result.stdout
    assert "repo: new" in result.stdout
    assert "create " in result.stdout
    assert "CLAUDE.md" in result.stdout
    assert "vercel-react-best-practices" not in result.stdout
    assert not (tmp_path / "PLANS.md").exists()
    assert not (tmp_path / "CLAUDE.md").exists()
    assert not (tmp_path / ".cursor").exists()


def test_apply_creates_agent_files_and_python_rules(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("print('hi')\n", encoding="utf-8")
    result = run(
        APPLY,
        "--root",
        str(tmp_path),
        "--prefix",
        "app",
        "--repo-kind",
        "new",
        "--apply",
        "--test-command",
        "pytest -q",
        "--forbidden",
        "production database",
    )
    assert result.returncode == 0, result.stderr
    claude = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "bd prime" in claude
    assert "Plan ID: NNN" in claude
    assert "32 KiB" in agents
    assert "production database" in (tmp_path / "docs" / "solutions" / "patterns" / "critical-patterns.md").read_text()
    rule = (tmp_path / ".cursor" / "rules" / "technologies" / "python.mdc").read_text(encoding="utf-8")
    assert "blocking I/O" in rule
    assert "One change has one outcome" in rule
    accept = run(ACCEPT, "--root", str(tmp_path))
    assert accept.returncode == 0, accept.stdout + accept.stderr


def test_existing_repo_keeps_preamble_and_second_apply_is_stable(tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").write_text("# Stay\n", encoding="utf-8")
    (tmp_path / "PLANS.md").write_text("# Custom plans\n", encoding="utf-8")
    (tmp_path / "src" / "pages" / "api").mkdir(parents=True)
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"next": "15.0.0"}}), encoding="utf-8")
    preview = run(APPLY, "--root", str(tmp_path), "--prefix", "web", "--repo-kind", "existing", "--technology", "nextjs")
    assert preview.returncode == 0, preview.stderr
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8") == "# Stay\n"
    assert "update " in preview.stdout
    assert "nextjs-pages-router:" in preview.stdout
    assert "Recommended decision:" in preview.stdout
    applied = run(
        APPLY,
        "--root",
        str(tmp_path),
        "--prefix",
        "web",
        "--repo-kind",
        "existing",
        "--technology",
        "nextjs",
        "--apply",
    )
    assert applied.returncode == 0, applied.stderr
    text = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert text.startswith("# Stay\n")
    assert "agent-native-bootstrap:start" in text
    assert "getServerSideProps" in text
    assert (tmp_path / "PLANS.md").read_text(encoding="utf-8") == "# Custom plans\n"
    rule = (tmp_path / ".cursor" / "rules" / "technologies" / "nextjs.mdc").read_text(encoding="utf-8")
    assert "One change has one outcome" in rule
    assert "vercel-react-best-practices" in rule
    assert "install .agents/skills/vercel-react-best-practices/SKILL.md" in preview.stdout
    assert "vercel-react-best-practices" in text
    skill = tmp_path / ".agents" / "skills" / "vercel-react-best-practices" / "SKILL.md"
    skill.parent.mkdir(parents=True, exist_ok=True)
    skill.write_text("name: vercel-react-best-practices\n", encoding="utf-8")
    second = run(
        APPLY,
        "--root",
        str(tmp_path),
        "--prefix",
        "web",
        "--repo-kind",
        "existing",
        "--technology",
        "nextjs",
        "--apply",
    )
    assert second.returncode == 0, second.stderr
    assert "install npx" not in second.stdout
    assert "vercel-react-best-practices/SKILL.md" in second.stdout
    assert "\n  create " not in second.stdout
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8") == text


def test_react_native_repo_is_detected_on_a_first_install(tmp_path: Path) -> None:
    # A first agent-native install (--repo-kind new) on an app that already
    # has screens must still report layout and navigation conflicts.
    (tmp_path / "package.json").write_text(
        json.dumps(
            {
                "dependencies": {
                    "expo": "~48.0.18",
                    "react-native": "0.71.14",
                    "@react-navigation/native": "6.1.9",
                }
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "src" / "screens").mkdir(parents=True)
    (tmp_path / "src" / "components").mkdir()
    (tmp_path / "App.js").write_text("export default function App() { return null }\n", encoding="utf-8")
    preview = run(
        APPLY,
        "--root",
        str(tmp_path),
        "--prefix",
        "roommate",
        "--repo-kind",
        "new",
        "--test-command",
        "npx tsc --noEmit",
    )
    assert preview.returncode == 0, preview.stderr + preview.stdout
    assert "technologies: react-native" in preview.stdout
    assert "react-native-layout:" in preview.stdout
    assert "react-native-navigation:" in preview.stdout
    assert "react-native-formatter:" in preview.stdout
    assert "Recommended decision:" in preview.stdout
    assert "vercel-react-best-practices" not in preview.stdout
    assert "install .agents/skills/vercel-react-native-skills/SKILL.md" in preview.stdout
    assert "getServerSideProps" not in preview.stdout
    assert not (tmp_path / "CLAUDE.md").exists()

    result = run(APPLY, "--root", str(tmp_path), "--prefix", "roommate", "--repo-kind", "new",
                 "--test-command", "npx tsc --noEmit", "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    rule = (tmp_path / ".cursor/rules/technologies/react-native.mdc").read_text()
    assert "@react-navigation" in rule and "vercel-react-native-skills" in rule
    assert "getServerSideProps" not in rule
    assert not (tmp_path / ".agents/skills/vercel-react-best-practices").exists()
    (tmp_path / ".agents/skills/beads/SKILL.md").write_text("Beads managed")
    native_skill = tmp_path / ".agents/skills/vercel-react-native-skills/SKILL.md"
    native_skill.parent.mkdir(parents=True, exist_ok=True)
    native_skill.write_text("name: vercel-react-native-skills\n", encoding="utf-8")
    refresh = run(APPLY, "--root", str(tmp_path), "--repo-kind", "existing", "--apply")
    assert refresh.returncode == 0, refresh.stdout + refresh.stderr
    sync = tmp_path / "docs/references/execplan-beads.md"
    assert "One epic per plan" in sync.read_text()
    assert run(ACCEPT, "--root", str(tmp_path)).returncode == 0
    sync.unlink()
    assert run(ACCEPT, "--root", str(tmp_path)).returncode == 1


def test_web_only_does_not_select_mobile(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"react-native-web": "*"}}))
    result = run(APPLY, "--root", str(tmp_path), "--prefix", "web", "--repo-kind", "new",
                 "--test-command", "npm test")
    assert result.returncode == 0
    assert "react-native" not in result.stdout


def test_plain_react_requires_skill_for_all_hosts(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"react": "*"}}))
    result = run(APPLY, "--root", str(tmp_path), "--prefix", "web", "--repo-kind", "new", "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    name = "vercel-react-best-practices"
    canonical = tmp_path / ".agents" / "skills" / name / "SKILL.md"
    claude = tmp_path / ".claude" / "skills" / name / "SKILL.md"
    for entry in ("AGENTS.md", "CLAUDE.md", ".cursor/rules/core-rules/agent-native-policy-always.mdc"):
        policy = (tmp_path / entry).read_text()
        assert all(token in policy for token in (name, "ce-plan", "ce-work", "ce-code-review"))
        assert "vercel-react-native-skills" not in policy
    missing = run(ACCEPT, "--root", str(tmp_path))
    assert missing.returncode == 1
    assert str(canonical.relative_to(tmp_path)) in missing.stdout
    canonical.parent.mkdir(parents=True)
    canonical.write_text(f"name: {name}\n", encoding="utf-8")
    missing_link = run(ACCEPT, "--root", str(tmp_path))
    assert missing_link.returncode == 1
    assert str(claude.relative_to(tmp_path)) in missing_link.stdout
    refresh = run(APPLY, "--root", str(tmp_path), "--repo-kind", "existing", "--apply")
    assert refresh.returncode == 0, refresh.stdout + refresh.stderr
    assert claude.resolve(strict=True) == canonical
    assert run(ACCEPT, "--root", str(tmp_path)).returncode == 0


def test_project_biome_failure_blocks_edit(tmp_path: Path) -> None:
    import shutil

    if not shutil.which("jq"):
        import pytest
        pytest.skip("hook requires jq")
    biome = tmp_path / "node_modules/.bin/biome"
    biome.parent.mkdir(parents=True)
    biome.write_text('#!/bin/sh\necho "$@" >&2\nexit 1\n')
    biome.chmod(0o755)
    (tmp_path / "App.js").touch()
    hook = APPLY.parents[1] / "templates/hooks/post_tool_use.sh"
    result = subprocess.run(["sh", str(hook)], cwd=tmp_path, text=True, capture_output=True,
                            input=json.dumps({"tool_input": {"file_path": "App.js"}}))
    assert result.returncode == 2
    assert "check --write App.js" in result.stderr


def test_stop_cache_tracks_clean_revision(tmp_path: Path) -> None:
    def git(*args: str) -> None:
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                       cwd=tmp_path, check=True)

    hook = APPLY.parents[1] / "templates/hooks/stop_check.sh"
    state = tmp_path / ".agent-native"
    state.mkdir()
    (state / "test-command").write_text("echo checked >> .git/checks")
    (tmp_path / ".gitignore").write_text(".agent-native/last-test-ok\n")
    git("init")
    git("add", ".")
    git("commit", "-m", "first")
    for step in range(4):
        if step == 2:
            (tmp_path / "App.js").touch()
        if step == 3:
            git("add", "App.js")
            git("commit", "-m", "second")
        subprocess.run(["sh", str(hook)], cwd=tmp_path, input=b"{}", check=True)
    assert (tmp_path / ".git/checks").read_text().splitlines() == ["checked"] * 3


def test_session_start_leaves_priming_to_beads(tmp_path: Path) -> None:
    bd = tmp_path / "bd"
    bd.write_text('#!/bin/sh\necho "$@" >> calls\n')
    bd.chmod(0o755)
    hook = APPLY.parents[1] / "templates/hooks/session_start.sh"
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"}
    subprocess.run(["sh", str(hook)], cwd=tmp_path, env=env, check=True)
    assert (tmp_path / "calls").read_text().splitlines() == ["ready"]
