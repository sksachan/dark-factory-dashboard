import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _make_state(
    run_id: str,
    timestamp: str,
    risk_level: str = "low",
    release_decision: object = None,
) -> dict:
    return {
        "run_id": run_id,
        "timestamp": timestamp,
        "risk_level": risk_level,
        "release_decision": release_decision,
        "current_node": "policy_release_gate",
        "completed_nodes": [],
        "issue_source": "example.md",
        "artifacts": {},
        "secrets": {"api_key": "should-never-appear"},
    }


def _write_state(run_dir: Path, state: dict) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "state.json").write_text(json.dumps(state))


# ---------------------------------------------------------------------------
# GET /health
# ---------------------------------------------------------------------------


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ---------------------------------------------------------------------------
# GET /api/runs
# ---------------------------------------------------------------------------


def test_get_runs_empty(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    runs_dir = tmp_path / "runs"
    runs_dir.mkdir()
    monkeypatch.setenv("DARK_FACTORY_RUNS_DIR", str(runs_dir))

    response = client.get("/api/runs")
    assert response.status_code == 200
    assert response.json() == {"runs": []}


def test_get_runs_populated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    runs_dir = tmp_path / "runs"
    _write_state(runs_dir / "run_001", _make_state("run_001", "2026-06-08T10:00:00Z"))
    _write_state(runs_dir / "run_002", _make_state("run_002", "2026-06-09T10:00:00Z"))
    monkeypatch.setenv("DARK_FACTORY_RUNS_DIR", str(runs_dir))

    response = client.get("/api/runs")
    assert response.status_code == 200
    data = response.json()
    assert len(data["runs"]) == 2
    # newest-first
    assert data["runs"][0]["run_id"] == "run_002"
    assert data["runs"][1]["run_id"] == "run_001"
    # secrets must never appear
    for run in data["runs"]:
        assert "secrets" not in run


def test_get_runs_skips_corrupt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs_dir = tmp_path / "runs"
    _write_state(runs_dir / "run_good", _make_state("run_good", "2026-06-09T10:00:00Z"))
    (runs_dir / "run_bad").mkdir()  # no state.json
    monkeypatch.setenv("DARK_FACTORY_RUNS_DIR", str(runs_dir))

    response = client.get("/api/runs")
    assert response.status_code == 200
    data = response.json()
    assert len(data["runs"]) == 1
    assert data["runs"][0]["run_id"] == "run_good"


# ---------------------------------------------------------------------------
# GET /api/runs/{run_id}
# ---------------------------------------------------------------------------


def test_get_run_detail_valid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs_dir = tmp_path / "runs"
    run_dir = runs_dir / "run_001"
    state = _make_state(
        "run_001", "2026-06-09T10:00:00Z", risk_level="high",
        release_decision="AUTO_MERGE_ALLOWED",
    )
    _write_state(run_dir, state)
    (run_dir / "USER_STORIES.md").write_text("# Stories")
    (run_dir / "TECHNICAL_SPEC.md").write_text("# Spec")
    (run_dir / "POLICY_DECISION.json").write_text(
        json.dumps({"decision": "AUTO_MERGE_ALLOWED"})
    )
    monkeypatch.setenv("DARK_FACTORY_RUNS_DIR", str(runs_dir))

    response = client.get("/api/runs/run_001")
    assert response.status_code == 200
    data = response.json()
    assert data["run_id"] == "run_001"
    assert data["user_stories_md"] == "# Stories"
    assert data["technical_spec_md"] == "# Spec"
    assert data["policy_decision"] == {"decision": "AUTO_MERGE_ALLOWED"}
    assert "secrets" not in data


def test_get_run_detail_missing_artifact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs_dir = tmp_path / "runs"
    run_dir = runs_dir / "run_001"
    _write_state(run_dir, _make_state("run_001", "2026-06-09T10:00:00Z"))
    (run_dir / "USER_STORIES.md").write_text("# Stories")
    # TECHNICAL_SPEC.md intentionally absent
    monkeypatch.setenv("DARK_FACTORY_RUNS_DIR", str(runs_dir))

    response = client.get("/api/runs/run_001")
    assert response.status_code == 200
    assert response.json()["technical_spec_md"] is None


def test_get_run_detail_404(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    runs_dir = tmp_path / "runs"
    runs_dir.mkdir()
    monkeypatch.setenv("DARK_FACTORY_RUNS_DIR", str(runs_dir))

    response = client.get("/api/runs/nonexistent")
    assert response.status_code == 404
    assert response.json()["detail"] == "Run not found"


# ---------------------------------------------------------------------------
# POST /api/issues
# ---------------------------------------------------------------------------


def test_post_issue_valid(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    issues_dir = tmp_path / "issues"
    monkeypatch.setenv("DARK_FACTORY_ISSUES_DIR", str(issues_dir))

    payload = {
        "title": "My Feature",
        "description": "Do something useful",
        "risk": "medium",
        "out_of_scope": "No auth",
    }
    response = client.post("/api/issues", json=payload)
    assert response.status_code == 201

    file_path = Path(response.json()["file_path"])
    assert file_path.exists()
    content = file_path.read_text()
    assert "# My Feature" in content
    assert "Do something useful" in content
    assert "medium" in content
    assert "No auth" in content


def test_post_issue_required_fields_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    issues_dir = tmp_path / "issues"
    monkeypatch.setenv("DARK_FACTORY_ISSUES_DIR", str(issues_dir))

    response = client.post(
        "/api/issues",
        json={"title": "Simple Idea", "description": "Just a description"},
    )
    assert response.status_code == 201

    content = Path(response.json()["file_path"]).read_text()
    assert "## Out of Scope" in content


def test_post_issue_missing_title(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DARK_FACTORY_ISSUES_DIR", str(tmp_path / "issues"))
    response = client.post("/api/issues", json={"description": "desc"})
    assert response.status_code == 422


def test_post_issue_empty_title(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DARK_FACTORY_ISSUES_DIR", str(tmp_path / "issues"))
    response = client.post("/api/issues", json={"title": "", "description": "desc"})
    assert response.status_code == 422


def test_post_issue_invalid_risk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DARK_FACTORY_ISSUES_DIR", str(tmp_path / "issues"))
    response = client.post(
        "/api/issues",
        json={"title": "T", "description": "D", "risk": "extreme"},
    )
    assert response.status_code == 422


def test_post_issue_collision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    issues_dir = tmp_path / "issues"
    issues_dir.mkdir()
    (issues_dir / "my-feature.md").write_text("existing")
    monkeypatch.setenv("DARK_FACTORY_ISSUES_DIR", str(issues_dir))

    response = client.post(
        "/api/issues", json={"title": "My Feature", "description": "desc"}
    )
    assert response.status_code == 201
    assert response.json()["file_path"].endswith("my-feature-2.md")


def test_post_issue_slugify(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DARK_FACTORY_ISSUES_DIR", str(tmp_path / "issues"))
    response = client.post(
        "/api/issues",
        json={"title": "Hello, World! (v2)", "description": "desc"},
    )
    assert response.status_code == 201
    assert "hello-world-v2" in response.json()["file_path"]
