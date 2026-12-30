from __future__ import annotations

import json
import copy
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from libs.application.commands.episode_workflow__command import EpisodeWorkflowCommand
from libs.application.queries.episode_workflow__query import EpisodeWorkflowQuery
from libs.common.episode_workflow import MODULES, WORKFLOW_ID, fingerprint
from libs.common.origin import BoundOrigin
from libs.common.repo_root import RepoRoot
from libs.domain.errors.episode_workflow__error import EpisodeWorkflowError
from libs.infrastructure.readers.episode_workflow__reader import EpisodeWorkflowReader
from libs.infrastructure.writers.episode_workflow__writer import EpisodeWorkflowWriter
from tests.conftest import make_app
from tools.tests.registered_episode import register_episode

EPISODE = "ai_videos/demo/episodes/ep01"
STORY = {"brief": "一个普通人的选择", "text": "他把最后一块面包分给陌生人。"}


@pytest.fixture
def workflow(tmp_path: Path):
    (tmp_path / EPISODE).mkdir(parents=True)
    (tmp_path / "ai_videos/demo/workflow.json").write_text(json.dumps({"workflow": WORKFLOW_ID}), encoding="utf-8")
    reader = EpisodeWorkflowReader(tmp_path)
    return tmp_path, EpisodeWorkflowQuery(reader), EpisodeWorkflowCommand(reader, EpisodeWorkflowWriter(tmp_path))


def test_api_wiring_origin_and_scope(workflow):
    root, _, _ = workflow
    client = TestClient(make_app(RepoRoot(path=root), BoundOrigin(host="127.0.0.1", port=8766)), base_url="http://127.0.0.1:8766")
    response = client.get("/api/episode-workflow", params={"episode_path": EPISODE})
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["modules"]] == list(MODULES)
    story = response.json()["modules"][0]
    body = {"episode_path": EPISODE, "module": "story", "operation": "save", "expected": story["etag"], "content": STORY}
    # validation/security.md SEC-ORIGIN-HOST-01/02: a write without Origin, or with a foreign one, is refused.
    assert client.post("/api/episode-workflow", json=body).status_code == 403
    assert client.post("/api/episode-workflow", json=body, headers={"Origin": "https://evil.example"}).status_code == 403
    assert client.post("/api/episode-workflow", json=body, headers={"Origin": "http://127.0.0.1:8766"}).status_code == 200
    assert client.post("/api/episode-workflow", json=body, headers={"Origin": "http://127.0.0.1:8766"}).status_code == 409
    assert client.get("/api/episode-workflow", params={"episode_path": "ai_videos/demo/episodes/../../outside"}).status_code == 404
    with pytest.raises(FileNotFoundError):
        EpisodeWorkflowReader(root).read("ai_videos/demo/episodes/../../outside")
    assert fingerprint(STORY) == fingerprint(dict(reversed(list(STORY.items()))))


def test_invalid_module_file_is_reported_without_overwriting(workflow):
    root, query, command = workflow
    path = root / EPISODE / "story.json"
    path.write_text('{"content": "invalid"}', encoding="utf-8")
    before = path.read_bytes()
    with pytest.raises(EpisodeWorkflowError, match="无效"):
        query.read(EPISODE)
    with pytest.raises(EpisodeWorkflowError, match="无效"):
        command.change(EPISODE, "story", "save", "any", None, STORY)
    assert path.read_bytes() == before


def test_only_story_can_be_changed_and_only_from_the_current_version(workflow):
    root, query, command = workflow
    story = query.read(EPISODE).modules[0]
    with pytest.raises(EpisodeWorkflowError):
        command.change(EPISODE, "story", "approve", story["etag"], None)
    with pytest.raises(EpisodeWorkflowError):
        command.change(EPISODE, "story", "save", story["etag"], None, {**STORY, "extra": True})
    command.change(EPISODE, "story", "save", story["etag"], None, STORY)
    with pytest.raises(EpisodeWorkflowError):
        command.change(EPISODE, "story", "save", story["etag"], None, STORY)
    updated = query.read(EPISODE).modules[0]
    command.change(EPISODE, "story", "approve", updated["etag"], None)
    assert query.read(EPISODE).modules[0]["status"] == "approved"
    for mod, operation in (("filming", "save"), ("filming", "approve"), ("prompts", "compile")):
        with pytest.raises(EpisodeWorkflowError):
            command.change(EPISODE, mod, operation, "", None, STORY)
        assert not (root / EPISODE / f"{mod}.json").exists()


def test_old_files_are_ignored_and_cannot_be_rewritten_by_post(workflow):
    root, query, _ = workflow
    path = root / EPISODE
    for filename in ["filming.json", "prompts.json"]:
        (path / filename).write_bytes(b"unreadable legacy document")
    assert not query.read(EPISODE).shot_keys
    client = TestClient(make_app(RepoRoot(path=root), BoundOrigin(host="127.0.0.1", port=8766)),
                        base_url="http://127.0.0.1:8766")
    for module, operation in [("filming", "save"), ("prompts", "compile"), ("prompts", "approve")]:
        r = client.post("/api/episode-workflow", headers={"Origin": "http://127.0.0.1:8766"},
                        json={"module": module, "operation": operation, "episode_path": EPISODE, "expected": ""})
        assert r.status_code in {400, 422}
        assert (path / f"{module}.json").read_bytes() == b"unreadable legacy document"


def test_same_local_number_in_two_parts_keeps_distinct_frames_and_takes(workflow):
    root, query, _ = workflow
    ep = root / EPISODE
    parts = ["ep01_s1", "ep02_s1", "part_with_underscore_s1"]
    register_episode(ep, [dict(id=sid, shots=[dict(id="st1", duration=4, detail=sid)]) for sid in parts])
    for sid in parts:
        folder = ep / "scenes" / sid / "shots/st1"
        (folder / "planning").mkdir(parents=True)
        (folder / "planning/st1_first_frame.png").write_bytes(b"abc")
        (folder / "renders/t1").mkdir(parents=True)
        (folder / "renders/t1/movie.mp4").write_bytes(b"abc")
    result = query.read(EPISODE)
    assert list(result.shot_keys) == parts
    assert [sc["shots"][0]["action"] for sc in result.modules[1]["content"]["scenes"]] == parts
    assert result.modules[2]["status"] == "blocked"
    for sid in parts:
        key = sid + "_st1"
        assert result.shot_keys[sid]["st1"] == key
        assert f"scenes/{sid}/" in result.first_frames[key]["path"]
        assert f"scenes/{sid}/" in result.renders[key][0]["videos"][0]
    (ep / "_internal/scene_shots/ep02_s1.json").write_text("{}")
    with pytest.raises(EpisodeWorkflowError, match="分镜变更"):
        query.read(EPISODE)


def test_only_the_bound_source_can_populate_prompt_and_references(workflow):
    import hashlib
    root, query, _ = workflow
    ep = root / EPISODE
    register_episode(ep, [dict(id="ep01_s1", shots=[dict(id="st1", duration=4)])])
    folder = ep / "previews/s1"
    folder.mkdir(parents=True)
    prompt, source = folder / "prompt.txt", folder / "preview.json"
    prompt.write_bytes("真实原文".encode())
    binding = ep / "_internal/scene_reviews/ep01_s1/shot_inputs.json"
    binding.parent.mkdir(parents=True)
    group = dict(id="ep01_s1_st1", seconds=4, shots=[dict(part="ep01", item=1)], inputs=[],
                 promptPath=prompt.relative_to(root).as_posix(), promptSha256=hashlib.sha256(prompt.read_bytes()).hexdigest(),
                 promptSpec=dict(shots=[dict(positions="门口", beats=[], camera="前", light="暖", dialogue=[])]))
    source.write_text(json.dumps(dict(seedance=dict(groups=[group]), items=[dict(chapter="s1", shot="st1")])))
    binding.write_text(json.dumps(dict(source=source.relative_to(root).as_posix(),
                                       sha256=hashlib.sha256(source.read_bytes()).hexdigest())))
    (ep / "prompts.json").write_text("ignore this")
    doc = query.read(EPISODE).modules[2]
    assert doc["status"] == "registered" and not doc["can_edit"]
    assert doc["content"]["scenes"][0]["shots"][0]["text"] == "真实原文"
    prompt.write_text("changed")
    stale = query.read(EPISODE).modules[2]
    assert stale["status"] == "stale"
    assert stale["content"]["scenes"][0]["shots"][0]["text"] == ""
