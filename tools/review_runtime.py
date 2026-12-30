"""独立审稿只选当前会话的一种运行时；识别失败不猜测、不回退。"""
from __future__ import annotations

import copy
import os
from pathlib import Path
import shutil
from typing import Mapping

RUNNERS = ("auto", "kimi", "codex")


def resolve(requested: str = "auto", environ: Mapping[str, str] | None = None) -> str:
    if requested in ("kimi", "codex"):
        return requested
    if requested not in ("auto", ""):
        raise ValueError(f"不支持的审稿运行时：{requested}；只可选 kimi / codex")
    env = os.environ if environ is None else environ
    found = []
    if env.get("CODEX_THREAD_ID") or env.get("CODEX_SESSION_ID"):
        found.append("codex")
    if env.get("KIMI_CODE_SESSION_ID"):
        found.append("kimi")
    if len(found) != 1:
        raise ValueError("无法唯一识别当前会话的审稿运行时（" + ("、".join(found) or "没有会话标识")
                         + "）；请显式指定 --runner kimi|codex 或 --reviewer kimi|codex")
    return found[0]


def single_roster(roster: dict, runner: str) -> dict:
    result = copy.deepcopy(roster)
    for law in result.get("laws", {}).values():
        law["reviewers"] = [{"slot": "a", "runner": runner, "model": runner}]
        law.pop("prefer_model", None)
    result.pop("adjudicator", None)
    for key in ("disagreement", "audit"):
        result.get("scoring", {}).pop(key, None)
    return result


def executable(runner: str) -> str:
    # Windows 的 Codex PowerShell 入口是桌面 CLI 的函数包装；subprocess 不加载该函数。
    if runner == "codex" and os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        root = Path(os.environ["LOCALAPPDATA"]) / "OpenAI/Codex/bin"
        candidates = list(root.glob("*/codex.exe"))
        if candidates:
            return str(max(candidates, key=lambda p: p.stat().st_mtime))
    found = shutil.which(runner)
    if not found:
        raise RuntimeError(f"找不到 {runner} CLI；不自动切换其他审稿运行时")
    return found
