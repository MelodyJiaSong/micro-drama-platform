from __future__ import annotations

import ast
import importlib
import io
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]


class Console(io.StringIO):
    def reconfigure(self, **kwargs):
        pass


def load(name, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(sys, "stdout", Console())
        m.syspath_prepend(str(ROOT))
        return importlib.import_module(name)


@pytest.fixture(autouse=True)
def reject_remote_service(monkeypatch):
    from tools.media_client import MediaClient
    monkeypatch.setattr(MediaClient, "provider", lambda *a, **kw: pytest.fail("unexpected live service"))


def test_generator_submission_callers_provide_log_scope():
    names = {"create", "create_job", "wait"}
    receivers = {"el", "rodin", "gba", "ba"}
    for path in (ROOT / "tools").glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name) and node.func.value.id in receivers and node.func.attr in names:
                    assert any(k.arg == "target" for k in node.keywords), f"{path.name}:{node.lineno}"


@pytest.mark.parametrize("engine", ["auto", "codex", "elevenlabs"])
@pytest.mark.parametrize("message", ["upload failed", "unknown", "generation failed", "connection timeout"])
def test_image_submission_is_never_replayed_or_switched(tmp_path, monkeypatch, engine, message):
    generator = load("tools.gen_bg_assets", monkeypatch)
    prompt = "原件" * 900 + "\n完整负面词"
    item = SimpleNamespace(key="p1", no_text=True, views=[0], view=lambda i: tmp_path / "view.png",
                           send=lambda i: prompt, prompts=lambda: ["unused"])
    calls = []

    def record(provider):
        def submit(asset, index, text, refs):
            calls.append((provider, text, refs))
            raise TimeoutError(message)
        return submit

    monkeypatch.setattr(generator, "_codex", record("codex"))
    monkeypatch.setattr(generator, "_elevenlabs", record("elevenlabs"))
    with pytest.raises(TimeoutError, match=message):
        generator.do_images(item, engine, False)
    assert calls == [("elevenlabs" if engine == "elevenlabs" else "codex", prompt, [])]


def test_equipment_does_not_repeat_on_unknown_or_overlapping_paths(tmp_path, monkeypatch):
    equipment = load("tools.gen_equipment", monkeypatch)
    assets = load("tools.gen_bg_assets", monkeypatch)
    calls = []
    rows = [SimpleNamespace(key="e1"), SimpleNamespace(key="e2")]
    monkeypatch.setattr(equipment.el, "equipment_root", lambda _: tmp_path)
    monkeypatch.setattr(equipment.el, "registry", lambda _: rows)
    monkeypatch.setattr(equipment.el, "find", lambda root, key: root / key)

    def submit(item, engine, force):
        calls.append((item.key, engine, force))
        if item.key == "e1":
            raise TimeoutError("unknown")

    monkeypatch.setattr(assets, "do_images", submit)
    paths = [str(tmp_path), str(tmp_path / "e1")]
    assert equipment.images(paths, "auto", False, set()) == 1
    assert calls == [("e1", "codex", False), ("e2", "codex", False)]


def test_equipment_requires_current_workflow_style(tmp_path, monkeypatch):
    equipment = load("tools.gen_equipment", monkeypatch)
    root = tmp_path / "equipment"
    root.mkdir()
    (root / "style.md").write_text("# style\n```text\n旧样式\n```", encoding="utf8")
    monkeypatch.setattr(equipment.el, "equipment_root", lambda _: root)
    monkeypatch.setattr(equipment.el, "config", lambda _: SimpleNamespace(meta={"style_guide": "style.md"}))
    monkeypatch.setattr(equipment.el, "registry", lambda _: [])
    monkeypatch.setattr(equipment.el, "loadout_paths", lambda _: [])
    with pytest.raises(SystemExit, match="workflow.json"):
        equipment.Drama(str(root))
    (tmp_path / "workflow.json").write_text('{"prompt":{"style":"当前样式","negatives":"避免重影"}}', encoding="utf8")
    drama = equipment.Drama(str(root))
    assert drama.style == "当前样式" and "避免重影" in drama.neg_base


def test_disabled_image_provider_is_rejected_before_work(tmp_path, monkeypatch):
    props = load("tools.gen_bg_assets", monkeypatch)
    equipment = load("tools.gen_equipment", monkeypatch)
    character = load("tools.gen_char_images", monkeypatch)
    outfits = load("tools.gen_outfit_views", monkeypatch)
    for attempt in (lambda: props.do_images(None, "dreamina", False),
                    lambda: equipment.images([], "dreamina", False, set()),
                    lambda: character.run_one(None, "dreamina", None),
                    lambda: outfits.images("demo", [], "dreamina", False)):
        with pytest.raises(ValueError, match="禁止 Dreamina"):
            attempt()


def test_image_adapter_has_no_separate_cli(tmp_path, monkeypatch):
    from tools import image_fetch, image_engine
    from tools.media_client import MediaClient

    assert not any(hasattr(image_fetch, name) for name in ("main", "run_object", "run_scene", "prompt_blocks"))
    assert image_fetch.DEFAULT_MODEL == image_engine.SCENE_MODEL
    calls = []

    def capture(self, module, operation, args, kwargs):
        calls.append((module, operation, args, kwargs))
        return "image-id"

    monkeypatch.setattr(MediaClient, "provider", capture)
    key = image_fetch.api_key()
    target = tmp_path / "asset.png"
    with pytest.raises(TypeError, match="target"):
        image_fetch.create(key, "prompt")
    assert not calls
    ref = tmp_path / "input.png"
    image_fetch.inline(ref)
    token = image_fetch.create(key, "prompt", target=target, quality="medium")
    image_fetch.wait_download(key, token, target)
    assert calls == [
        ("image_fetch", "inline", (ref,), {}),
        ("image_fetch", "create", (key, "prompt"), {"target": target, "quality": "medium"}),
        ("image_fetch", "wait_download", (key, "image-id", target), {}),
    ]
