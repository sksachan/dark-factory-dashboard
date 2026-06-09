import json
import os
import re
import tempfile
from pathlib import Path
from typing import Optional


def get_runs_dir() -> Path:
    return Path(os.environ.get("DARK_FACTORY_RUNS_DIR", ".dark_factory/runs"))


def get_issues_dir() -> Path:
    return Path(os.environ.get("DARK_FACTORY_ISSUES_DIR", "examples/issues"))


def slugify(title: str) -> str:
    s = title.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = s.strip("-")
    return s or "issue"


def find_free_path(issues_dir: Path, slug: str) -> Path:
    candidate = issues_dir / f"{slug}.md"
    if not candidate.exists():
        return candidate
    n = 2
    while True:
        candidate = issues_dir / f"{slug}-{n}.md"
        if not candidate.exists():
            return candidate
        n += 1


def write_issue(title: str, description: str, risk: str, out_of_scope: str) -> str:
    issues_dir = get_issues_dir()
    issues_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(title)
    target = find_free_path(issues_dir, slug)
    content = (
        f"# {title}\n\n"
        f"## Description\n{description}\n\n"
        f"## Risk\n{risk}\n\n"
        f"## Out of Scope\n{out_of_scope}\n"
    )

    fd, tmp = tempfile.mkstemp(dir=issues_dir, suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(content)
        os.rename(tmp, target)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise

    return str(target)


def read_state(run_dir: Path) -> Optional[dict]:
    state_file = run_dir / "state.json"
    try:
        with open(state_file) as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def read_artifact(run_dir: Path, filename: str) -> Optional[str]:
    try:
        return (run_dir / filename).read_text()
    except OSError:
        return None


def list_runs() -> list[dict]:
    runs_dir = get_runs_dir()
    if not runs_dir.exists():
        return []

    results: list[dict] = []
    for entry in runs_dir.iterdir():
        if not entry.is_dir():
            continue
        state = read_state(entry)
        if state is None:
            continue
        try:
            results.append(
                {
                    "run_id": state["run_id"],
                    "timestamp": state["timestamp"],
                    "risk_level": state["risk_level"],
                    "release_decision": state.get("release_decision"),
                }
            )
        except KeyError:
            continue

    results.sort(key=lambda r: r["timestamp"], reverse=True)
    return results


def get_run_detail(run_id: str) -> Optional[dict]:
    runs_dir = get_runs_dir()
    run_dir = runs_dir / run_id

    # Prevent path traversal
    try:
        run_dir.resolve().relative_to(runs_dir.resolve())
    except ValueError:
        return None

    if not run_dir.is_dir():
        return None

    state = read_state(run_dir)
    if state is None:
        return None

    user_stories_md = read_artifact(run_dir, "USER_STORIES.md")
    technical_spec_md = read_artifact(run_dir, "TECHNICAL_SPEC.md")

    policy_decision: Optional[dict] = None
    pd_text = read_artifact(run_dir, "POLICY_DECISION.json")
    if pd_text is not None:
        try:
            policy_decision = json.loads(pd_text)
        except json.JSONDecodeError:
            policy_decision = None

    return {
        "run_id": state["run_id"],
        "timestamp": state["timestamp"],
        "risk_level": state["risk_level"],
        "release_decision": state.get("release_decision"),
        "user_stories_md": user_stories_md,
        "technical_spec_md": technical_spec_md,
        "policy_decision": policy_decision,
    }
