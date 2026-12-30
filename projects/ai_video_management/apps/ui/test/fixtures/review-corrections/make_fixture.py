"""从当前审查工具生成修复页测试数据。仅使用临时测试剧和模拟报告。

从仓库根运行 python projects/ai_video_management/apps/ui/test/fixtures/review-corrections/make_fixture.py
"""

from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[7]
sys.path.insert(0, str(REPO))

from tools import review_run as rr  # noqa: E402
from tools.tests import test_review_run as examples  # noqa: E402


class FixtureDate(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 1, 9, 0, 0, tzinfo=tz)


def export(path: Path, root: Path) -> str:
    raw = path.read_text(encoding="utf-8")
    for form in (rr.rel(root), root.as_posix(), str(root).replace("\\", "\\\\"), str(root)):
        raw = raw.replace(form, "ai_videos")
    data = json.loads(raw)
    if path.name == "checklist.json":
        if not rr.current_review(data):
            raise ValueError("测试样本必须符合当前审查单格式")
        # The link tests need the result, never a duplicate set of review instructions.
        data["materials"] = {}
        for item in data["items"]:
            item.update(checks="", how="")
            for field in ("method", "must", "must_result", "rubric", "model_why", "what", "problem"):
                item.pop(field, None)
    else:
        for shot in data["shots"]:
            for stage in ("before", "after"):
                image = shot["frame"].get(stage)
                if image:
                    image["mtime"] = FixtureDate.now().isoformat()
                    image.pop("mtime_ms", None)
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def generate() -> dict[str, str]:
    clock = SimpleNamespace(datetime=FixtureDate, timedelta=dt.timedelta)
    session = {"CODEX_THREAD_ID": "fixture", "KIMI_CODE_SESSION_ID": ""}
    with tempfile.TemporaryDirectory(prefix="review-test-") as temp, \
            patch.dict(os.environ, session), patch.object(rr, "dt", clock):
        root = Path(temp).resolve()
        episode, r1 = examples.corrections_chain(root)
        if rr.main(["new", str(episode), "--after", str(r1)]) != 0:
            raise RuntimeError("无法生成第二轮样本")
        r2 = examples.runs(episode)[-1]
        examples.tick_r2(r2, root)
        if rr.main(["corrections", str(r1)]) != 0:
            raise RuntimeError("无法生成修复记录")
        return {
            "r1_corrections.json": export(r1 / "corrections.json", root),
            "r1_checklist.json": export(r1 / "checklist.json", root),
            "r2_checklist.json": export(r2 / "checklist.json", root),
        }


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("此脚本只更新同目录的三份修复页测试样本")
    for name, content in generate().items():
        Path(__file__).with_name(name).write_text(content, encoding="utf-8", newline="\n")
