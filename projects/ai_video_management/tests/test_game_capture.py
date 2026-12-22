from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from libs.common.game_capture import CAPTURE_INDEX, LEDGER
from libs.common.origin import BoundOrigin
from libs.common.repo_root import RepoRoot
from tests.conftest import make_app
from tests.game_capture_fixture import API, DRAMA, PNG, PNG_TWO, SCENE, add_batch, install_library, tagged_capture

BASE = "http://127.0.0.1:8766"
PARAMS = {"drama": DRAMA, "scene": SCENE}


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    return install_library(tmp_path)


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    app = make_app(RepoRoot(tmp_path), BoundOrigin(host="127.0.0.1", port=8766))
    return TestClient(app, base_url=BASE, headers={"Origin": BASE})


def read(client: TestClient) -> dict[str, Any]:
    result = client.get(API, params=PARAMS)
    assert result.status_code == 200, result.text
    assert "charset=utf-8" in result.headers["content-type"]
    return result.json()


def change(client: TestClient, action: str, target: str = "", note: str = "", expected: int = 200,
           revision: str = "") -> dict[str, Any]:
    body = {**PARAMS, "action": action, "target": target, "note": note, "revision": revision or read(client)["revision"]}
    result = client.post(API, json=body)
    assert result.status_code == expected, result.text
    return result.json()


def test_empty_scene_and_navigation(folder: Path, client: TestClient) -> None:
    state = read(client)
    assert (state["status"], state["next_batch"], state["items"]) == ("planned", "r01", [])
    assert not state["pending"]
    change(client, "approve", expected=409)
    change(client, "keep", "samples/one.png", expected=409)
    assert not (folder / LEDGER).exists()
    for lazy in (0, 1):
        tree = client.get("/api/tree", params={"lazy": lazy}).text
        assert "/game-capture?drama=ai_videos%2Fdemo" in tree and "游戏素材库" in tree
        assert "plan.json" not in tree
    assert client.get(API, params={**PARAMS, "scene": "G099"}).status_code == 404


def test_optional_adaptation_is_independent_of_receipt_and_review(folder: Path, client: TestClient) -> None:
    add_batch(folder)
    state = change(client, "ingest", "r01")
    original = (folder / LEDGER).read_bytes()
    proof = folder / "continuity.json"
    links = {"episode": "ep01", "preview": "room_v1", "scene": "s1", "links": {"bed": ["st3", "st5"]}}
    record = {"version": 1, "batch": "r01", "adaptation": links}
    proof.write_text(json.dumps(record), "utf-8")
    ready = read(client)
    assert ready["continuity"]["adaptation"] == links
    assert ready["revision"] == state["revision"]
    for change_to in ({"preview": "../old"}, {"links": {"bed": ["../G001"]}}, {"links": {"unknown": ["st3"]}}):
        proof.write_text(json.dumps({**record, "adaptation": {**links, **change_to}}), "utf-8")
        result = read(client)
        assert result["continuity"] is None and result["continuity_issue"]
        assert result["revision"] == state["revision"] and result["status"] == "review"
        assert (folder / LEDGER).read_bytes() == original


@pytest.mark.parametrize(("box", "code"), [([0, 0, 1, 1], 200), ([1, 0, 1, 1], 422), ([0, 0, 1, 2], 422), ([-1, 0, 1, 1], 422)])
def test_focus_checked_against_actual_image(folder: Path, client: TestClient, box: list[int], code: int) -> None:
    add_batch(folder, items=[{"id": "bed", "file": "room.png", "category": "room",
                              "title": "床边", "at_ms": 150, "focus": box}])
    change(client, "ingest", "r01", expected=code)
    assert (folder / LEDGER).exists() == (code == 200)


def test_batch_retake_replace_and_approval(folder: Path, client: TestClient) -> None:
    first = add_batch(folder)
    before = read(client)
    assert before["pending"]
    state = change(client, "ingest", "r01")
    assert state["status"] == "review" and state["checks"][1]["skip"]
    asset_path = state["folder"] + "/" + state["items"][0]["file"]
    assert client.get("/api/media", params={"path": asset_path}).content == PNG
    change(client, "ingest", "r01", expected=409)
    change(client, "approve", expected=409, revision=before["revision"])
    change(client, "retake", "r01/bed", expected=422)
    change(client, "retake", "r01/bed", "床脚被挡住")
    assert read(client)["blocked"] == ["r01/bed"]
    change(client, "approve", expected=409)
    add_batch(folder, "r02", items=[{"id": "new", "file": "room.png", "category": "room",
                                    "title": "床脚", "at_ms": 220, "replaces": "r01/bed"}])
    state = change(client, "ingest", "r02")
    assert state["items"][0]["superseded"] and state["status"] == "review"
    change(client, "keep", "r01/bed", expected=409)
    change(client, "keep", "r02/new")
    state = change(client, "approve", note="已看过")
    assert state["status"] == "approved" and state["history"][0]["note"] == "床脚被挡住"
    assert (first / "room.png").read_bytes() == PNG
    assert len(state["scenes"]) == 1 and read(client)["status"] == "approved"
    change(client, "retake", note="还要窗侧")
    assert read(client)["scene_note"] == "还要窗侧"


def test_changes_and_missing_media_invalidate_approval(folder: Path, client: TestClient) -> None:
    batch = add_batch(folder)
    change(client, "ingest", "r01")
    change(client, "approve")
    (batch / "room.png").write_bytes(PNG + b"changed")
    assert read(client)["status"] == "retake"
    change(client, "approve", expected=409)
    (batch / "room.png").unlink()
    assert read(client)["items"][0]["issue"]
    change(client, "keep", "r01/bed", expected=422)
    (batch / "room.png").write_bytes(PNG)
    assert read(client)["status"] == "approved"
    plan = folder / "plan.json"
    plan.write_text(plan.read_text("utf-8").replace('"min_count": 1', '"min_count": 2'), "utf-8")
    assert read(client)["status"] == "collecting"


def test_dialogue_requires_proof_and_keeps_order(folder: Path, client: TestClient) -> None:
    line: dict[str, Any] = {"id": "page01", "title": "问候", "file": "room.png", "category": "lines", "at_ms": 25}
    add_batch(folder, skipped={}, items=[line])
    change(client, "ingest", "r01", expected=422)
    assert not (folder / LEDGER).exists()
    add_batch(folder, skipped={}, items=[{**line, "speaker": "未署名", "text": "好久不见。"}])
    state = change(client, "ingest", "r01")
    assert state["status"] == "collecting" and state["gaps"] == ["房间"]
    assert state["items"][0]["text"] == "好久不见。"
    change(client, "approve", expected=409)


def test_person_views_stay_separate_and_obliques_need_a_reason(folder: Path, client: TestClient) -> None:
    plan = folder / "plan.json"
    raw = json.loads(plan.read_text("utf-8"))
    raw["checks"][0]["subjects"] = ["主角", "店主"]
    plan.write_text(json.dumps(raw), "utf-8")
    person = {"category": "room", "title": "人物", "id": "role", "file": "room.png", "at_ms": 100}
    add_batch(folder, items=[person])
    change(client, "ingest", "r01", expected=422)
    add_batch(folder, items=[{**person, "subject": "主角", "view": "左前"}])
    state = change(client, "ingest", "r01")
    assert state["status"] == "collecting"
    assert state["checks"][0]["views"][0]["missing"] == ["正面", "侧面", "背面"]
    assert state["checks"][0]["views"][0]["seen"] == ["左前"]
    add_batch(folder, "r02", items=[{**person, "subject": "店主", "view": "右侧"}],
              view_limits={"主角": "只能看到斜向", "店主": "只显示侧面"})
    second = folder / "r02" / "room.png"
    second.write_bytes(PNG_TWO)
    state = change(client, "ingest", "r02")
    assert state["status"] == "review"
    assert state["checks"][0]["views"][1]["missing"] == ["正面", "背面"]
    assert state["checks"][0]["views"][0]["reason"] == "只能看到斜向"


def test_replacing_a_page_keeps_its_original_place(folder: Path, client: TestClient) -> None:
    one = {"category": "lines", "id": "l1", "title": "第一句", "speaker": "甲", "text": "在吗", "at_ms": 30, "file": "room.png"}
    two = {**one, "id": "l2", "speaker": "乙", "title": "第二句", "text": "在", "at_ms": 1200, "file": "two.png"}
    path = add_batch(folder, skipped={}, items=[one, two])
    (path / "two.png").write_bytes(PNG_TWO)
    change(client, "ingest", "r01")
    add_batch(folder, "r02", skipped={}, items=[{**one, "text": "在吗？", "replaces": "r01/l1"}])
    state = change(client, "ingest", "r02")
    assert [i["text"] for i in state["items"] if not i["superseded"]] == ["在吗？", "在"]
    extra = add_batch(folder, "r03", skipped={}, items=[{**one, "text": "谁呀", "before": "r01/l1"}])
    (extra / "room.png").write_bytes(tagged_capture("Missing page"))
    change(client, "ingest", "r03", expected=422)
    add_batch(folder, "r03", skipped={}, items=[{**one, "text": "谁呀", "before": "r01/l2"}])
    (extra / "room.png").write_bytes(tagged_capture("Missing page"))
    state = change(client, "ingest", "r03")
    assert [i["text"] for i in state["items"] if not i["superseded"]] == ["在吗？", "谁呀", "在"]


def test_addendum_cannot_fake_first_recording_or_resolve_a_flagged_item(folder: Path, client: TestClient) -> None:
    add_batch(folder, items=[])
    change(client, "ingest", "r01", expected=422)
    add_batch(folder, skipped={})
    assert change(client, "ingest", "r01")["gaps"] == ["对白"]
    change(client, "retake", "r01/bed", "还需要床头")
    add_batch(folder, "r02", skipped={}, items=[])
    change(client, "ingest", "r02", expected=422)
    add_batch(folder, "r02", items=[])
    state = change(client, "ingest", "r02")
    assert state["blocked"] == ["r01/bed"] and state["gaps"] == ["房间"]
    assert len(state["items"]) == 1 and state["checks"][1]["skip"] == "没有人说话"


def test_rejects_wrong_container_and_bad_time_range(folder: Path, client: TestClient) -> None:
    plan = folder / "plan.json"
    cfg = json.loads(plan.read_text("utf-8"))
    cfg["checks"][0]["kind"] = "video"
    plan.write_text(json.dumps(cfg), "utf-8")
    movie = {"id": "one", "title": "片段", "file": "room.mp4", "category": "room", "at_ms": 100}
    path = add_batch(folder, items=[movie])
    (path / "room.mp4").write_bytes(PNG)
    change(client, "ingest", "r01", expected=422)
    assert not (folder / LEDGER).exists()
    cfg["checks"][0]["kind"] = "image"
    plan.write_text(json.dumps(cfg), "utf-8")
    add_batch(folder, items=[{**movie, "file": "room.png", "end_ms": 50}])
    change(client, "ingest", "r01", expected=422)
    assert not (folder / LEDGER).exists()


def test_next_scene_requires_previous_review(folder: Path, client: TestClient, tmp_path: Path) -> None:
    add_batch(folder)
    change(client, "ingest", "r01")
    path = tmp_path / DRAMA / CAPTURE_INDEX
    index = json.loads(path.read_text("utf-8"))
    index["scenes"].append({"id": "G002", "title": "走廊"})
    path.write_text(json.dumps(index), "utf-8")
    second = folder.parent / "G002"
    second.mkdir()
    shutil.copy(folder / "plan.json", second)
    query = {**PARAMS, "scene": "G002"}
    assert client.get(API, params=query).status_code == 409
    assert client.get(API, params={"drama": DRAMA}).json()["scene"]["id"] == "G001"
    change(client, "approve")
    assert client.get(API, params=query).json()["status"] == "planned"
    assert client.get(API, params={"drama": DRAMA}).json()["scene"]["id"] == "G002"
    change(client, "retake", note="不能误改上一场", expected=409)


def test_requested_scene_batch_keeps_human_review_in_order(
    folder: Path, client: TestClient, tmp_path: Path,
) -> None:
    path = tmp_path / DRAMA / CAPTURE_INDEX
    index = json.loads(path.read_text("utf-8"))
    index["preview_scenes"] = ["G002", "G003", "G004"]
    for key in index["preview_scenes"]:
        index["scenes"].append({"id": key, "title": key})
        dest = folder.parent / key
        dest.mkdir()
        shutil.copy(folder / "plan.json", dest)
        add_batch(dest)
    path.write_text(json.dumps(index), "utf-8")
    add_batch(folder)
    change(client, "ingest", "r01")
    original = (folder / LEDGER).read_bytes()
    for key in index["preview_scenes"]:
        query = {**PARAMS, "scene": key}
        state = client.get(API, params=query).json()
        assert state["review_after"] == "G001"
        result = client.post(API, json={**query, "revision": state["revision"], "action": "ingest", "target": "r01"})
        assert result.status_code == 200 and result.json()["status"] == "review"
        approve = {**query, "revision": result.json()["revision"], "action": "approve", "target": ""}
        assert client.post(API, json=approve).status_code == 409
    assert (folder / LEDGER).read_bytes() == original
    assert client.get(API, params={"drama": DRAMA}).json()["scene"]["id"] == "G001"
    index["preview_scenes"].remove("G003")
    path.write_text(json.dumps(index), "utf-8")
    assert client.get(API, params={**PARAMS, "scene": "G004"}).status_code == 409


def test_adjacent_preview_is_explicit_and_does_not_approve_either_scene(
    folder: Path, client: TestClient, tmp_path: Path,
) -> None:
    path = tmp_path / DRAMA / CAPTURE_INDEX
    index = json.loads(path.read_text("utf-8"))
    index["scenes"].append({"id": "G002", "title": "走廊"})
    index["preview_scene"] = "G002"
    path.write_text(json.dumps(index), "utf-8")
    second = folder.parent / "G002"
    second.mkdir()
    shutil.copy(folder / "plan.json", second)
    query = {**PARAMS, "scene": "G002"}
    assert client.get(API, params=query).status_code == 409
    add_batch(folder)
    change(client, "ingest", "r01")
    before = (folder / LEDGER).read_bytes()
    add_batch(second)
    state = client.get(API, params=query).json()
    assert state["review_after"] == "G001"
    result = client.post(API, json={**query, "revision": state["revision"], "action": "ingest", "target": "r01"})
    assert result.status_code == 200
    state = result.json()
    assert state["review_after"] == "G001" and state["status"] == "review"
    approve = {**query, "revision": state["revision"], "action": "approve", "target": ""}
    assert client.post(API, json=approve).status_code == 409
    assert client.get(API, params={"drama": DRAMA}).json()["scene"]["id"] == "G001"
    assert (folder / LEDGER).read_bytes() == before
    index["scenes"].append({"id": "G003", "title": "门外"})
    index["preview_scene"] = "G003"
    path.write_text(json.dumps(index), "utf-8")
    assert client.get(API, params={**PARAMS, "scene": "G003"}).status_code == 409
    change(client, "approve")
    assert not client.get(API, params=query).json()["review_after"]
    assert client.post(API, json=approve).json()["status"] == "approved"


@pytest.mark.parametrize("bad", ["../media.png", "D:/clip.png", "../room.png", "dir\\room.png", "CON.png", "room.mov", "room.txt"])
def test_bad_files_cannot_enter_register(folder: Path, client: TestClient, bad: str) -> None:
    add_batch(folder, items=[{"id": "one", "title": "场景", "file": bad, "category": "room", "at_ms": 0}])
    response = client.post(API, json={**PARAMS, "action": "ingest", "target": "r01", "revision": read(client)["revision"]})
    assert response.status_code in {404, 422}
    assert not (folder / LEDGER).exists()


def test_invalid_batch_and_repeated_bytes_fail_atomically(folder: Path, client: TestClient) -> None:
    add_batch(folder, scene="G002")
    change(client, "ingest", "r01", expected=422)
    add_batch(folder, skipped={"room": "漏拍"})
    change(client, "ingest", "r01", expected=422)
    path = add_batch(folder)
    (path / "room.png").write_bytes(b"truncated")
    change(client, "ingest", "r01", expected=422)
    assert not (folder / LEDGER).exists()
    add_batch(folder)
    change(client, "ingest", "r01")
    original = (folder / LEDGER).read_bytes()
    add_batch(folder, "r02")
    change(client, "ingest", "r02", expected=422)
    assert (folder / LEDGER).read_bytes() == original


def test_casting_is_optional_and_never_changes_review(folder: Path, tmp_path: Path, client: TestClient) -> None:
    before = read(client)
    assert before["casting"] is None
    assert client.get(API + "/casting", params=PARAMS).status_code == 404
    chars = tmp_path / DRAMA / "2_世界观人设" / "characters"
    base = chars / "_internal" / "casting" / SCENE
    gallery = base / "v1"
    gallery.mkdir(parents=True)
    (gallery / "X1.png").write_bytes(PNG)
    (gallery / "G001-cast.zip").write_bytes(b"archive")
    (chars / "c1_伙计").mkdir()
    (chars / "c1_伙计" / "c1_伙计.png").write_bytes(PNG_TWO)
    item = {"code": "X1", "trait": "笑", "note": "看向门外", "sha256": hashlib.sha256(PNG).hexdigest()}
    role = {"name": "伙计", "subject": "伙计", "caption": "客栈", "character": "c1_伙计", "options": [item]}
    new = {"version": 1, "scene": SCENE, "edition": "v1", "roles": [role]}
    def present(index: dict[str, Any]) -> dict[str, Any]:
        (base / "index.json").write_text(json.dumps(index), encoding="utf-8")
        state = read(client)
        for field in ("revision", "status", "items", "history"):
            assert state[field] == before[field]
        return state
    good = present(new)
    standalone = client.get(API + "/casting", params=PARAMS)
    assert standalone.status_code == 200
    assert set(standalone.json()) == {"scene", "casting"}
    assert standalone.json()["casting"] == good["casting"]
    assert client.get(API + "/casting", params={**PARAMS, "scene": "G999"}).status_code == 404
    assert good["casting"]["folder"].endswith("/casting/G001/v1")
    assert good["casting"]["download"] == "G001-cast.zip"
    assert good["casting"]["originals"]["c1_伙计"] == hashlib.sha256(PNG_TWO).hexdigest()
    assert good["casting"]["roles"] == [role]
    rounds = [{**item, "code": f"X{n}"} for n in range(1, 42)]
    for option in rounds[1:]:
        (gallery / (option["code"] + ".png")).write_bytes(PNG)
    expanded = present({**new, "roles": [{**role, "options": rounds}]})
    assert expanded["casting"]["roles"][0]["options"] == rounds
    for bad in [
        {**new, "scene": "G002"}, {**new, "edition": "../v1"},
        {**new, "roles": [{**role, "character": "c1_../escape"}]},
        {**new, "roles": [{**role, "options": [item, item]}]},
        {**new, "roles": [{**role, "options": [{**item, "code": "../X1"}]}]},
    ]:
        failed = present(bad)
        assert failed["casting"] is None and "试镜" in failed["casting_issue"]
    (gallery / "X1.png").write_bytes(PNG_TWO)
    assert "X1" in present(new)["casting_issue"]
    assert "X1" in client.get(API + "/casting", params=PARAMS).text
    assert not (folder / LEDGER).exists()


def test_path_scope_and_foreign_origin(folder: Path, client: TestClient) -> None:
    for drama in ("../demo", "ai_videos/_shared", "ai_videos/demo/..", DRAMA + "/r01", "edu_videos/demo"):
        assert client.get(API, params={"drama": drama}).status_code == 404
    rev = read(client)["revision"]
    change = {**PARAMS, "action": "retake", "note": "外部请求", "revision": rev}
    assert client.post(API, json=change, headers={"Origin": "https://example.org"}).status_code == 403
    assert not (folder / LEDGER).exists()
