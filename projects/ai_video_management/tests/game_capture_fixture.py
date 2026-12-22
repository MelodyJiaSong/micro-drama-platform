"""Minimal temporary game reference library, with no access to real recordings."""
import base64
import json
import struct
import zlib
from pathlib import Path

from libs.common.episode_workflow import WORKFLOW_ID
from libs.common.game_capture import CAPTURE_INDEX, CAPTURE_KEY

DRAMA = "ai_videos/demo"
SCENE = "G001"
API = "/api/game-capture"
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")


def tagged_capture(tag: str) -> bytes:
    text = b"tEXtComment\x00" + tag.encode("ascii")
    return PNG[:-12] + struct.pack(">I", len(text) - 4) + text + struct.pack(">I", zlib.crc32(text)) + PNG[-12:]


PNG_TWO = tagged_capture("Second capture")


def install_library(root: Path, *, rooms: int = 1) -> Path:
    base = root / DRAMA
    index = base / CAPTURE_INDEX
    folder = index.parent / SCENE
    folder.mkdir(parents=True, exist_ok=True)
    (base / "workflow.json").write_text(json.dumps({"workflow": WORKFLOW_ID, CAPTURE_KEY: CAPTURE_INDEX}), encoding="utf-8")
    index.write_text(json.dumps({"version": 1, "game": "测试", "edition": "测试版",
                                "scenes": [{"id": SCENE, "title": "卧房"}]}), encoding="utf-8")
    for filename in ("README.md", "采集提示词.md"):
        (index.parent.parent / filename).write_text("test", encoding="utf-8")
    plan = {"start": "醒来", "stop": "门内", "place": "客栈", "checks": [
        {"id": "room", "label": "房间", "kind": "image", "hint": "全景", "min_count": rooms},
        {"id": "lines", "label": "对白", "kind": "dialogue", "hint": "逐页", "conditional": True},
    ]}
    (folder / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    return folder


def add_batch(folder: Path, batch: str = "r01", **kwargs: object) -> Path:
    path = folder / batch
    path.mkdir(exist_ok=True)
    (path / "room.png").write_bytes(PNG)
    manifest = {"scene": folder.name, "source": "实机", "resume": "停门内", "skipped": {"lines": "没有人说话"},
                "items": [{"category": "room", "id": "bed", "file": "room.png", "title": "床边", "at_ms": 150}], **kwargs}
    (path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8-sig")
    return path
