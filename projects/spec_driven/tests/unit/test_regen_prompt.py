"""
Group 6 — regen_prompt (header verbatim, contract verbatim, size policy).

Spec anchors: FR-10, FR-11, FR-12, FR-37, FR-38, AC-16..19.
"""

from __future__ import annotations

import pytest

from libs.application.build_regen_prompt__query import BuildRegenPromptQuery
from libs.common.exposed_tree import ExposedTree
from libs.common.safe_resolve import SafeResolver


def _sandbox_prompt(tmp_path, stage="interview"):
    query = BuildRegenPromptQuery(ExposedTree(tmp_path), SafeResolver(root=tmp_path))
    return query.execute(
        project_type="development", project_name="demo", stages=[stage], modules={}, autonomous=False
    )


def _post(client, headers, **overrides):
    body = dict(
        project_type="development",
        project_name="spec_driven",
        stages=["interview"],
        modules={},
        autonomous=False,
    )
    body.update(overrides)
    return client.post("/api/regen-prompt", headers=headers, json=body)


# ---------------------------------------------------------------------------
# Headers verbatim (FR-11a, AC-16, AC-17)
# ---------------------------------------------------------------------------


def test_interactive_header_first_line(client, good_headers):
    r = _post(client, good_headers, autonomous=False)
    assert r.status_code == 200
    prompt = r.json()["prompt"]
    first_line = prompt.split("\n", 1)[0]
    assert first_line == "# EXECUTION MODE: INTERACTIVE"


def test_autonomous_header_first_line(client, good_headers):
    r = _post(client, good_headers, autonomous=True)
    assert r.status_code == 200
    prompt = r.json()["prompt"]
    first_line = prompt.split("\n", 1)[0]
    assert first_line == "# EXECUTION MODE: AUTONOMOUS"


def test_autonomous_imperative_present_only_when_autonomous(client, good_headers):
    on = _post(client, good_headers, autonomous=True).json()["prompt"]
    off = _post(client, good_headers, autonomous=False).json()["prompt"]
    # one of these phrasings MUST appear in autonomous mode
    on_lower = on.lower()
    assert "do not ask the user or call any user-input tool" in on_lower
    assert "do not ask the user or call any user-input tool" not in off.lower()
    assert "`AGENTS.md`" in off and "`CONVENTIONS.md`" in off


# ---------------------------------------------------------------------------
# Revised prompt + follow-ups inlined (FR-11b, FR-11c)
# ---------------------------------------------------------------------------


def test_revised_prompt_inlined(client, good_headers, repo_root):
    revised = (
        repo_root.path
        / "specs"
        / "development"
        / "spec_driven"
        / "user_input"
        / "revised_prompt.md"
    )
    if not revised.is_file():
        pytest.skip("revised_prompt.md not present in test repo")
    body = revised.read_text(encoding="utf-8")
    # Pull a meaningful sentinel substring from the revised prompt and assert
    # it appears verbatim in the assembled prompt.
    sentinel = body.strip().splitlines()[0] if body.strip() else None
    if not sentinel:
        pytest.skip("revised prompt has no content")
    r = _post(client, good_headers, autonomous=False)
    prompt = r.json()["prompt"]
    assert sentinel in prompt or sentinel.replace("# ", "") in prompt


def test_follow_ups_in_numerical_order(client, good_headers, repo_root):
    """If follow_ups exist, their filenames appear in numerical order."""
    fu_dir = (
        repo_root.path
        / "specs"
        / "development"
        / "spec_driven"
        / "user_input"
        / "follow_ups"
    )
    if not fu_dir.is_dir():
        pytest.skip("follow_ups dir not present")
    files = sorted(fu_dir.glob("*.md"), key=lambda p: int(p.stem.split("-", 1)[0]))
    if len(files) < 1:
        pytest.skip("no follow_ups present")
    r = _post(client, good_headers, autonomous=False)
    prompt = r.json()["prompt"]
    headers = [f"### Follow-up: `{f.name}`" for f in files]
    indices = [prompt.index(header) for header in headers]
    assert indices == sorted(indices)


@pytest.mark.parametrize("revised", [True, False])
def test_monthly_input_is_included_once_and_preserves_missing_months(tmp_path, revised):
    folder = tmp_path / "specs/development/demo/user_input"
    months = folder / "follow_ups"
    months.mkdir(parents=True)
    first = "## 001 — 2026-11-16 14:30:00 — scope\n\n首条补充"
    second = "## 002 — 2026-12-02 14:30:00 — correction\n\n修正范围"
    (folder / "raw_prompt.md").write_text("最初要求\n", encoding="utf-8")
    (months / "202612.md").write_text(second + "\n", encoding="utf-8")
    (months / "202611.md").write_text(first + "\n", encoding="utf-8")
    if revised:
        (folder / "revised_prompt.md").write_text("最初要求\n\n" + first + "\n", encoding="utf-8")
    result = _sandbox_prompt(tmp_path)
    assert result.follow_ups_count == 2
    assert result.prompt.count(first) == result.prompt.count(second) == 1
    assert result.prompt.index("202611.md") < result.prompt.index("202612.md")
    assert result.prompt.index(first) < result.prompt.index(second)
    assert result.prompt.count("最初要求") == 1


def test_follow_ups_count_in_response(client, good_headers, repo_root):
    fu_dir = (
        repo_root.path
        / "specs"
        / "development"
        / "spec_driven"
        / "user_input"
        / "follow_ups"
    )
    expected = (
        len(list(fu_dir.glob("*.md"))) if fu_dir.is_dir() else 0
    )
    r = _post(client, good_headers)
    body = r.json()
    assert body["follow_ups_count"] == expected


# ---------------------------------------------------------------------------
# Per-stage modules + promoted.md inlined (FR-11d)
# ---------------------------------------------------------------------------


def test_promoted_md_inlined_when_present(tmp_path):
    promoted = tmp_path / "specs/development/demo/validation/promoted.md"
    promoted.parent.mkdir(parents=True)
    initial = "PINNED-ITEM-FIXTURE-XYZZY-12345\n"
    promoted.write_text(initial, encoding="utf-8")
    prompt = _sandbox_prompt(tmp_path, stage="validation").prompt
    assert initial in prompt
    assert "Pinned items (MUST survive regeneration)" in prompt
    assert promoted.read_text(encoding="utf-8") == initial


# ---------------------------------------------------------------------------
# Constraints section (FR-11e, FR-37, FR-38, AC-18)
# ---------------------------------------------------------------------------


def test_constraints_section_present(client, good_headers):
    r = _post(client, good_headers)
    prompt = r.json()["prompt"]
    assert "### Constraints" in prompt


def test_current_instructions_are_scoped_and_protect_existing_work(client, good_headers):
    result = _post(client, good_headers, stages=["research", "validation", "execution"])
    assert result.status_code == 200
    prompt = result.json()["prompt"]
    constraints = prompt.rsplit("### Constraints", 1)[1]
    assert "Update only the selected development outputs" in constraints
    assert "Preserve user edits" in constraints
    assert "projects/spec_driven/" in prompt
    generated = prompt.rsplit("## Stage ", 3)[-3:]
    for part in (constraints, *(s.split("### Pinned items")[0] for s in generated)):
        for obsolete in ("delete prior outputs", "read-zero", "rm -rf", "regen.delete.",
                         "spawn researcher workers", "spawn level-specialist workers"):
            assert obsolete not in part.lower()


@pytest.mark.parametrize("project_type", ["ai_video", "edu_video", "other"])
def test_no_development_workflow_for_other_projects(client, good_headers, project_type):
    stages = client.get("/api/stages", params={"project_type": project_type, "project_name": "demo"})
    assert stages.json() == {"stages": []}
    response = _post(client, good_headers, project_type=project_type)
    assert response.status_code == 422
    assert response.json()["detail"]["kind"] == "development_project_required"


@pytest.mark.parametrize("bad", [
    {"project_name": "../ai_video/a"}, {"stages": []}, {"stages": ["retired"]},
    {"modules": {"interview": ["unknown"]}}, {"modules": {"interview": []}},
    {"modules": {"spec": ["spec"]}},
])
def test_invalid_selection_never_expands_to_other_work(client, good_headers, bad):
    assert _post(client, good_headers, **bad).status_code == 422


def test_size_under_50kb_warning_null(tmp_path):
    project = tmp_path / "specs/development/demo/user_input"
    project.mkdir(parents=True)
    (project / "raw_prompt.md").write_text("小项目\n", encoding="utf-8")
    result = _sandbox_prompt(tmp_path)
    assert len(result.prompt.encode("utf-8")) < 50 * 1024
    assert result.warning is None


def test_response_shape(client, good_headers):
    r = _post(client, good_headers)
    body = r.json()
    expected = {"prompt", "warning", "selected_stages_count", "follow_ups_count", "autonomous", "bytes"}
    assert set(body.keys()) == expected
    assert isinstance(body["prompt"], str)
    assert body["warning"] is None or isinstance(body["warning"], dict)
    assert isinstance(body["selected_stages_count"], int)
    assert isinstance(body["follow_ups_count"], int)
    assert isinstance(body["autonomous"], bool)
    assert isinstance(body["bytes"], int)
    assert body["bytes"] == len(body["prompt"].encode("utf-8"))


def test_selected_stages_count_matches_input(client, good_headers):
    r = _post(client, good_headers, stages=["interview", "research"])
    assert r.json()["selected_stages_count"] == 2


def test_autonomous_flag_echoed_in_response(client, good_headers):
    r_off = _post(client, good_headers, autonomous=False)
    r_on = _post(client, good_headers, autonomous=True)
    assert r_off.json()["autonomous"] is False
    assert r_on.json()["autonomous"] is True


def test_warning_shape_when_present_is_approaching_ceiling(client, good_headers):
    """If the assembled prompt is naturally between 50KB and 1MB, the warning
    shape must match the documented approaching_ceiling kind."""
    r = _post(
        client,
        good_headers,
        stages=["intake", "interview", "research", "spec", "validation", "execution"],
        modules={},
    )
    body = r.json()
    if body.get("warning") is not None:
        w = body["warning"]
        assert w["kind"] == "approaching_ceiling"
        assert w["bytes"] == body["bytes"]
        assert w["soft_limit"] == 51200
