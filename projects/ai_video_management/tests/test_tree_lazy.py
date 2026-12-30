"""Only the navigation index, selected branch and requested folder are projected."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from libs.common.exposed_tree import ExposedTree
from libs.common.origin import BoundOrigin
from libs.common.repo_root import RepoRoot
from libs.infrastructure.readers.tree__reader import OBSOLETE_MARKER_NAME, TreeReader
from tests.conftest import make_app


def _write(path: Path, text: str = "# x\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _find(node: dict, path: str) -> dict | None:
    if node.get("path") == path:
        return node
    for child in node.get("children", []):
        hit = _find(child, path)
        if hit is not None:
            return hit
    return None


def _drama(tmp_path: Path) -> Path:
    drama = tmp_path / "ai_videos/old_drama"
    _write(drama / "README.md")
    _write(drama / "research/characters/c1_hero/c1_hero.md")
    _write(drama / "research/characters/c1_hero/views/front.png", "png")
    _write(drama / "research/characters/c2_empty/notes.bin", "x")   # nothing visible inside
    return drama


def test_branch_stops_before_entering_unopened_folders(tmp_path: Path) -> None:
    _drama(tmp_path)
    reader = TreeReader(ExposedTree(tmp_path))
    tree = reader.branch("ai_videos/old_drama")
    research = _find(tree, "ai_videos/old_drama/research")
    assert research["lazy"] and not research["children"]
    characters = reader.subtree("ai_videos/old_drama/research/characters")
    hero = _find(characters, "ai_videos/old_drama/research/characters/c1_hero")
    assert hero["lazy"] and not hero["children"]
    assert _find(characters, "ai_videos/old_drama/research/characters/c2_empty") is None
    files = reader.subtree(hero["path"], depth=None)
    assert _find(files, hero["path"] + "/views/front.png")["type"] == "image"


def test_machine_files_are_grouped_under_internal(tmp_path: Path) -> None:
    drama = _drama(tmp_path)
    _write(drama / "story.json", "{}")
    _write(drama / "_internal/reviews/old/checklist.json", "{}")
    node = TreeReader(ExposedTree(tmp_path)).branch("ai_videos/old_drama")
    assert [c["name"] for c in node["children"]] == ["asset_library", "research", "README.md", "_internal"]
    internal = node["children"][-1]
    assert internal["display_name"] == "内部资料（无需阅读）"
    assert [c["path"] for c in internal["children"]] == ["ai_videos/old_drama/story.json"]


def test_stub_carries_its_obsolete_marker(tmp_path: Path) -> None:
    drama = _drama(tmp_path)
    _write(drama / "research/characters/c1_hero" / OBSOLETE_MARKER_NAME)
    characters = TreeReader(ExposedTree(tmp_path)).subtree("ai_videos/old_drama/research/characters")
    hero = _find(characters, "ai_videos/old_drama/research/characters/c1_hero")
    assert hero["obsolete"] is True
    assert hero["obsolete_note"] == f"ai_videos/old_drama/research/characters/c1_hero/{OBSOLETE_MARKER_NAME}"


def test_subtree_lists_one_level_with_stubs_below(tmp_path: Path) -> None:
    _drama(tmp_path)
    reader = TreeReader(ExposedTree(tmp_path))
    hero = reader.subtree("ai_videos/old_drama/research/characters/c1_hero")
    names = {c["name"]: c for c in hero["children"]}
    assert names["c1_hero.md"]["type"] == "file"
    assert names["views"]["lazy"] is True and names["views"]["children"] == []
    full = reader.subtree("ai_videos/old_drama/research/characters/c1_hero", depth=None)
    views = next(c for c in full["children"] if c["name"] == "views")
    assert "lazy" not in views and views["children"][0]["name"] == "front.png"


def test_lazy_workflow_lists_render_folders_without_expanding_takes(tmp_path: Path) -> None:
    drama = tmp_path / "ai_videos/demo"
    _write(drama / "workflow.json", '{"workflow":"three-module-v1"}')
    from tools.tests.registered_episode import register_episode
    register_episode(drama / "episodes/ep01", [{"id": "ep01_s1", "shots": [{"id": "st1", "duration": 4}]}])
    renders = "ai_videos/demo/episodes/ep01/scenes/ep01_s1/shots/st1/renders"
    _write(tmp_path / renders / "take1/movie.mp4", "video")
    reader = TreeReader(ExposedTree(tmp_path))
    branch = reader.branch("ai_videos/demo")
    shot = _find(branch, "ai_videos/demo/episodes/ep01/filming/scenes/ep01_s1/shots/st1")
    assert shot["lazy"] and not shot["children"]
    tree = reader.subtree(shot["lazy_path"], shallow=True)
    assert _find(tree, renders)["lazy"] is True
    assert _find(tree, f"{renders}/take1") is None
    opened = reader.subtree(renders, depth=None)
    assert _find(opened, f"{renders}/take1/movie.mp4")["type"] == "video"


def test_subtree_api_and_path_guard(tmp_path: Path) -> None:
    _drama(tmp_path)
    _write(tmp_path / "ai_videos/edu_videos/demo/t01_topic/materials/deep/image.png", "png")
    app = make_app(RepoRoot(path=tmp_path), BoundOrigin(host="127.0.0.1", port=8766), serve_static=False)
    with TestClient(app) as client:
        for root in ("ai_videos", "ai_videos/old_drama", "ai_videos/edu_videos", "ai_videos/edu_videos/demo"):
            assert client.get("/api/tree/subtree", params={"path": root, "depth": 0}).status_code in (400, 404)
        branch = client.get("/api/tree/branch", params={"path": "ai_videos/old_drama"}).json()
        assert _find(branch, "ai_videos/old_drama/research")["lazy"] is True
        ok = client.get("/api/tree/subtree", params={"path": "ai_videos/old_drama/research/characters/c1_hero"})
        assert ok.status_code == 200 and {c["name"] for c in ok.json()["children"]} == {"c1_hero.md", "views"}
        deep = client.get("/api/tree/subtree", params={"path": "ai_videos/old_drama/research", "depth": 0}).json()
        assert _find(deep, "ai_videos/old_drama/research/characters/c1_hero/views/front.png") is not None
        assert client.get("/api/tree/subtree", params={"path": "ai_videos/../secrets"}).status_code == 400
        assert client.get("/api/tree/subtree", params={"path": "projects"}).status_code == 400
        assert client.get("/api/tree/subtree", params={"path": "ai_videos/nope"}).status_code == 404
        edu = client.get("/api/tree/subtree", params={"path": "ai_videos/edu_videos/demo/t01_topic"})
        assert edu.status_code == 200
        assert edu.json()["children"][0]["lazy"] is True
        full_edu = client.get("/api/tree/subtree", params={"path": "ai_videos/edu_videos/demo/t01_topic", "depth": 0})
        assert _find(full_edu.json(), "ai_videos/edu_videos/demo/t01_topic/materials/deep/image.png") is not None
        for path in ["ai_videos/edu_videos/../private", "ai_videos/edu_videos/demo/../../private", "ai_videos/edu_videos/demo\\t01_topic"]:
            assert client.get("/api/tree/subtree", params={"path": path}).status_code == 400


def test_sidebar_index_and_branch_only_walk_requested_levels(tmp_path: Path, monkeypatch) -> None:
    drama = tmp_path / "ai_videos/demo"
    _write(drama / "README.md", "# 《示例剧》")
    _write(drama / "workflow.json", '{"workflow":"three-module-v1"}')
    from tools.tests.registered_episode import register_episode
    register_episode(drama / "episodes/ep01", [{"id": "ep01_s1", "shots": [{"id": "st1", "duration": 4}]}])
    shot = "ai_videos/demo/episodes/ep01/scenes/ep01_s1/shots/st1"
    _write(tmp_path / shot / "renders/v1/take.mp4")
    _write(tmp_path / "ai_videos/unopened/workflow.json", "broken unopened project")
    _write(tmp_path / "ai_videos/edu_videos/course/t01_topic/script.md")
    _write(tmp_path / "ai_videos/s/series.json", '{"name_zh":"系列"}')
    _write(tmp_path / "ai_videos/s/member/README.md")
    _write(tmp_path / "ai_videos/s/OBSOLETE.md")
    _write(tmp_path / "ai_videos/s/other/workflow.json", "broken unopened project")

    def unexpected(*args, **kwargs):
        raise AssertionError("unrequested directory traversal")

    monkeypatch.setattr(TreeReader, "_has_visible", unexpected)
    monkeypatch.setattr(TreeReader, "_edu_series", unexpected)
    app = make_app(RepoRoot(path=tmp_path), BoundOrigin(host="127.0.0.1", port=8766), serve_static=False)
    with TestClient(app) as client:
        index = client.get("/api/tree/index").json()
        demo = _find(index, "ai_videos/demo")
        assert demo["display_name"] == "示例剧" and demo["is_drama"] and demo["branch"] and not demo["children"]
        assert demo["workflow"] == "three-module-v1"
        assert [section["name"] for section in index["children"]] == ["AI Videos"]
        education = _find(index, "ai_videos/edu_videos")
        assert education["type"] == "section" and not education.get("is_drama")
        assert _find(education, "ai_videos/edu_videos/course")["lazy"]
        assert _find(index, "ai_videos/s/member")["obsolete"]
        series = client.get("/api/tree/branch", params={"path": "ai_videos/s"}).json()
        assert _find(series, "ai_videos/s/other")["branch"]
        member = client.get("/api/tree/branch", params={"path": "ai_videos/s/member"}).json()
        assert member["obsolete"] and member["is_drama"] and not member.get("lazy")
        assert client.get("/api/tree/subtree", params={"path": member["path"]}).status_code in (400, 404)
        project = client.get("/api/tree/branch", params={"path": "ai_videos/demo"}).json()
        assert project["workflow"] == "three-module-v1"
        virtual = _find(project, "ai_videos/demo/episodes/ep01/filming/scenes/ep01_s1/shots/st1")
        assert virtual["lazy_path"] == shot and virtual["lazy"] and not virtual["children"]
        level = client.get("/api/tree/subtree", params={"path": shot, "shallow": 1}).json()
        assert _find(level, shot + "/renders")["lazy"] and not _find(level, shot + "/renders/v1")
        for path in ("ai_videos/../private", "ai_videos/demo/episodes", "ai_videos/s/..", "projects/demo",
                     "ai_videos/demo/episodes/ep01", "ai_videos/edu_videos/course/t01_topic"):
            assert client.get("/api/tree/branch", params={"path": path}).status_code in (400, 404)


def test_teaching_series_branch_is_not_a_drama(tmp_path: Path) -> None:
    _write(tmp_path / "ai_videos/edu_videos/course/t01_topic/script.md")
    app = make_app(RepoRoot(path=tmp_path), BoundOrigin(host="127.0.0.1", port=8766), serve_static=False)
    with TestClient(app) as client:
        course = client.get("/api/tree/branch", params={"path": "ai_videos/edu_videos/course"})
        assert course.status_code == 200 and not course.json().get("is_drama")
        assert course.json()["path"] == "ai_videos/edu_videos/course"
        assert client.get("/api/tree/branch", params={"path": "edu_videos/course"}).status_code in (400, 404)
        _write(tmp_path / "ai_videos/edu_videos/course/t01_topic/frame.png", "png")
        for endpoint, name in (("file", "script.md"), ("media", "frame.png")):
            path = f"edu_videos/course/t01_topic/{name}"
            assert client.get(f"/api/{endpoint}", params={"path": "ai_videos/" + path}).status_code == 200
            assert client.get(f"/api/{endpoint}", params={"path": path}).status_code in (400, 404)
