"""The registry defines the same navigation for every drama and project branch."""
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI, HTTPException

from apps.api.routes import router
from apps.api.routes import video_review__route as route
from libs.common.exposed_tree import ExposedTree
from libs.infrastructure.readers.tree__reader import TreeReader
from tools import asset_registry


@pytest.mark.parametrize("workflow", [True, False])
def test_never_project_raw_asset_folders(tmp_path: Path, workflow):
    drama = tmp_path / "ai_videos/demo"
    folders = {"2_世界观人设", "assets", "characters", "background", "props", "equipment", "scenes"}
    for folder in folders:
        orig = drama / folder / "characters/c2"
        orig.mkdir(parents=True)
        (orig / "original.png").write_bytes(b"original")
    if workflow:
        (drama / "workflow.json").write_text('{"workflow":"three-module-v1"}')
    reader = TreeReader(ExposedTree(tmp_path))
    node = reader.branch("ai_videos/demo")
    names = [n["name"] for n in node["children"]]
    assert names.count("asset_library") == 1
    assert not folders & set(names)
    library = next(n for n in node["children"] if n["name"] == "asset_library")
    assert library["navigation_href"] == "/asset-library?drama=demo"
    assert library["path"] == "ai_videos/demo/stages/continuity/library"
    assert "children" not in library
    assert len(list(drama.rglob("original.png"))) == len(folders)


@pytest.mark.parametrize("metadata", [None, "{", "[]", '{"workflow":"retired"}', '{"workflow":"three-module-v1"}'])
def test_project_marker_does_not_select_a_different_workflow_or_hide_registered_assets(tmp_path, metadata):
    from tools.tests.registered_episode import register_episode

    demo = tmp_path / "ai_videos/demo"
    register_episode(demo / "episodes/ep01", [{"id": "ep01_s1", "shots": [{"id": "st1", "duration": 4}]}])
    if metadata is not None:
        (demo / "workflow.json").write_text(metadata, encoding="utf-8")
    other = tmp_path / "ai_videos/other"
    other.mkdir()
    (other / "workflow.json").write_text("broken", encoding="utf-8")
    reader = TreeReader(ExposedTree(tmp_path))
    tree = reader.index()
    assert {"demo", "other"}.issubset({n["name"] for n in tree["children"][0]["children"]})
    node = reader.branch("ai_videos/demo")
    stages = {n["name"]: n for n in node["children"]}
    assert {"story", "filming", "prompts", "edit", "sound", "delivery", "asset_library"} <= stages.keys()
    assert "episodes" not in stages
    assert stages["filming"]["children"][0]["children"][0]["name"] == "ep01_s1"
    assert bool(node.get("workflow_problem")) == (metadata in ("{", "[]"))


def test_retired_asset_endpoints_are_not_registered():
    app = FastAPI()
    app.include_router(router)
    paths = set(app.openapi()["paths"])
    assert {"/api/asset-library", "/api/environment-tree"} <= paths
    assert not {"/api/asset-overview", "/api/character-videos"} & paths


def test_missing_or_outdated_ownership_never_opens_another_library(tmp_path, monkeypatch):
    monkeypatch.setattr(route, "_asset_roots", lambda: {"demo": tmp_path})
    monkeypatch.setattr(asset_registry, "registry", lambda _: SimpleNamespace(schemaVersion="drama-assets/v1"))
    for endpoint in (route.asset_library, route.environment_tree,
                     lambda name: route.environment_home(name, "door"),
                     lambda name: route.environment_file(name, "inn", "other.blend", "x")):
        for name, status in [("missing", 404), ("series/demo", 404), ("demo", 409)]:
            with pytest.raises(HTTPException) as error:
                endpoint(name)
            assert error.value.status_code == status


def test_navigation_response_tracks_both_registry_inputs(tmp_path, monkeypatch):
    owner = tmp_path / "demo"
    manifest = owner / asset_registry.CATALOG
    spaces = owner / asset_registry.SPACES
    manifest.parent.mkdir(parents=True)
    manifest.write_bytes(b"v1")
    calls = []
    def project(drama, folder, navigation):
        calls.append((drama, folder, navigation))
        return {"version": len(calls)}
    monkeypatch.setattr(route, "_asset_roots", lambda: {"demo": owner})
    monkeypatch.setattr(route, "_environment_payload", project)
    first = route.get_environment_tree("demo", navigation=True).body
    assert route.get_environment_tree("demo", navigation=True).body == first
    assert len(calls) == 1
    spaces.write_bytes(b"space")
    second = route.get_environment_tree("demo", navigation=True).body
    assert second != first
    manifest.write_bytes(b"new registry")
    assert route.get_environment_tree("demo", navigation=True).body != second
    assert route.get_environment_tree("demo") != route.get_environment_tree("demo")
    assert [entry[2] for entry in calls] == [True, True, True, False, False]


def test_navigation_uses_only_current_packages_and_spatial_registry(tmp_path, monkeypatch):
    package = SimpleNamespace(characterId="c1", character="甲", id="c1_base", costume="常服", stage="青年", version="01")
    reg = SimpleNamespace(schemaVersion="drama-assets/v2", drama="demo", packages=[package],
                          assets=[SimpleNamespace(category="角色", subject="c1", title="素材标题")],
                          _spatial=SimpleNamespace(model_dump=lambda **kw: {"nodes":{"world":{}}}))
    monkeypatch.setattr(route, "_asset_roots", lambda: {"demo": tmp_path})
    monkeypatch.setattr(asset_registry, "registry", lambda _: reg)
    monkeypatch.setattr(route, "project_sites", lambda registry: [{"id":"inn"}])
    result = route.environment_tree("demo")
    assert result["categories"]["角色"] == [{"id":"c1", "title":"甲", "packages":[
        {"id":"c1_base", "costume":"常服", "stage":"青年", "version":"01"}]}]
    assert result["sites"] == [{"id":"inn"}] and "world" in result["tree"]["nodes"]


def test_sidebar_does_not_verify_or_advertise_media(tmp_path, monkeypatch):
    home = SimpleNamespace(area="hall", areaTitle="大堂", deck="inn",
                           select=lambda _: SimpleNamespace(title="门前"))
    reg = SimpleNamespace(schemaVersion="drama-assets/v2", drama="demo", packages=[], assets=[],
                          buildings={"rain": SimpleNamespace(site="inn", title="客栈", state="雨天", cameras=["door"])},
                          environments={"door": home}, _spatial=None)
    monkeypatch.setattr(route, "_asset_roots", lambda: {"demo": tmp_path})
    monkeypatch.setattr(asset_registry, "navigation_registry", lambda _: reg)
    monkeypatch.setattr(asset_registry, "registry", lambda _: pytest.fail("full scan"))
    monkeypatch.setattr(route, "_file_state", lambda *a, **kw: pytest.fail("file read"))
    data = route.environment_tree("demo", navigation=True)
    assert data["navigationOnly"]
    instance = data["sites"][0]["instances"][0]
    assert instance["areas"][0]["cards"] == [{"id": "door", "deck": "inn", "title": "门前"}]
    assert "project" not in instance


def test_library_checks_only_requested_files(tmp_path, monkeypatch):
    def item(key, category):
        return SimpleNamespace(id=key, category=category, photo=None, model_dump=lambda **kw: {"id": key})
    reg = SimpleNamespace(schemaVersion="drama-assets/v2", packages=[],
                          assets=[item("a", "角色"), item("b", "背景")], model_dump=lambda **kw: {})
    monkeypatch.setattr(route, "_asset_roots", lambda: {"demo": tmp_path})
    monkeypatch.setattr(asset_registry, "navigation_registry", lambda _: reg)
    checked = []
    def check(asset, **kwargs):
        checked.append(asset.id)
        return "ready"
    monkeypatch.setattr(route, "_file_state", check)
    data = route.asset_library("demo", category="角色")
    assert data["categories"] == ["角色", "背景"]
    assert data["assets"] == [{"id": "a", "fileState": "ready"}]
    assert checked == ["a"]
    assert route.asset_library("demo", asset="unknown")["assets"] == []
    assert checked == ["a"]
    reg.assets = [item(key, "镜头") for key in ("one", "two")]
    for row in reg.assets:
        row.subject = row.title = row.path = row.id
    result = route.asset_library("demo", category="镜头", subject="two")
    assert [row["subject"] for row in result["shotIndex"]] == ["one", "two"]
    assert checked == ["a", "two"]
    assert route.asset_library("demo", category="镜头", subject="")["assets"][0]["id"] == "one"
    assert route.asset_library("demo", category="镜头", subject="unknown")["assets"] == []
    assert checked == ["a", "two", "one"]


def test_manifest_read_limit_is_bounded_and_does_not_extend_to_other_files(tmp_path):
    from libs.common.safe_resolve import SafeResolver
    from libs.domain.errors.file__error import FileTooLargeError
    from libs.infrastructure.readers.file__reader import FileReader
    reader = FileReader(ExposedTree(tmp_path), SafeResolver(tmp_path))
    owner = tmp_path / "ai_videos/demo"
    owner.mkdir(parents=True)
    for name in ("storyboard.json", "audio_preview.json", "other.json"):
        path = owner / name
        rel = path.relative_to(tmp_path).as_posix()
        path.write_bytes(b" " * (1024 * 1024 + 1))
        if name != "other.json":
            assert reader.read(rel).size_bytes == path.stat().st_size
            path.write_bytes(b" " * (8 * 1024 * 1024 + 1))
        with pytest.raises(FileTooLargeError):
            reader.read(rel)

@pytest.mark.parametrize("navigation", [True, False])
def test_invalid_registry_reports_version_before_looking_at_files(tmp_path, monkeypatch, navigation):
    drama = tmp_path / "demo"
    registry_file = drama / asset_registry.CATALOG
    registry_file.parent.mkdir(parents=True)
    registry_file.write_text('{"schemaVersion":"drama-assets/v1","drama":"demo","packages":[],"assets":[]}')
    monkeypatch.setattr(route, "_asset_roots", lambda: {"demo": drama})
    with pytest.raises(HTTPException) as failure:
        route.environment_tree("demo", navigation=navigation)
    assert failure.value.status_code == 409
    assert "drama-assets/v2" in failure.value.detail
