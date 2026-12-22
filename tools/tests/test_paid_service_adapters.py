from __future__ import annotations

import ast
import importlib
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class Console(io.StringIO):
    def reconfigure(self, **kwargs):
        pass


def load(name, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(sys, "stdout", Console())
        m.syspath_prepend(str(ROOT))
        return importlib.import_module(name)


def events(path):
    return [json.loads(x) for x in re.findall(r"```json\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S)]






def test_generator_submission_callers_provide_log_scope():
    names = {"create", "create_job", "_dm_submit", "wait"}
    receivers = {"el", "rodin", "gba", "ba"}
    for path in (ROOT / "tools").glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name) and node.func.value.id in receivers and node.func.attr in names:
                    assert any(k.arg == "target" for k in node.keywords), f"{path.name}:{node.lineno}"


def test_unknown_submission_does_not_match_upload_retry(tmp_path, monkeypatch):
    adapter = load("tools.gen_bg_images", monkeypatch)
    for error in ("即梦没回 JSON、list_task 里也按 prompt 找不到（可能已提交扣费）：upload failed",
                  "即梦任务超时（积分已扣）：upload timeout", "即梦生成失败：upload failed", "connection timeout"):
        assert not adapter.RETRYABLE.search(error)
    assert adapter.RETRYABLE.search("upload failed before submission")
