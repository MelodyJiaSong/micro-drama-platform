"""Codex 审稿的任务级权限：工具目录只读，当前审查目录可写；不改用户配置。"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sys
import tomllib


def task_permissions(repo: Path, run: Path, work: Path, audit: Path | None = None) -> tuple[list[str], dict]:
    config = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "config.toml"
    data = tomllib.loads(config.read_text(encoding="utf-8")) if config.is_file() else {}
    if data.get("model_provider", "openai") != "openai":
        raise RuntimeError("自定义模型provider不能安全地仅迁移非权限配置；请显式配置审稿运行时")
    retained = {k: data[k] for k in ("model", "model_reasoning_effort", "service_tier") if k in data}
    paths = {":minimal": "read", repo.resolve().as_posix(): "read", run.resolve().as_posix(): "write",
             work.resolve().as_posix(): "write", Path(sys.executable).resolve().parent.as_posix(): "read"}
    for tool in ("ffmpeg", "ffprobe"):
        if path := shutil.which(tool):
            paths[Path(path).resolve().parent.as_posix()] = "read"
    if audit is not None:
        paths[audit.resolve().as_posix()] = "write"
    inline = "{" + ",".join(json.dumps(k) + "=" + json.dumps(v) for k, v in paths.items()) + "}"
    args = ["--ignore-user-config", "-c", 'default_permissions="independent_review"',
            "-c", "permissions.independent_review.filesystem=" + inline,
            "-c", "permissions.independent_review.network.enabled=false"]
    if os.name == "nt":
        args += ["-c", 'windows.sandbox="mxc"']
        args += ["-c", "shell_environment_policy.set.SYSTEMROOT=" + json.dumps(os.environ.get("SYSTEMROOT", "C:\\Windows"))]
    for key, value in retained.items():
        args += ["-c", key + "=" + json.dumps(value)]
    evidence = {"profile": "independent_review", "filesystem": paths, "network": False,
                "windows_sandbox": "mxc" if os.name == "nt" else None,
                "retained_user_options": retained,
                "compatibility_reason": "仅本次调用忽略用户层，避免旧sandbox_mode覆盖最小profile；原样保留模型/推理强度/服务档，auth仍经原CODEX_HOME；不修改用户文件"}
    return args, evidence


def session_from_log(text: str) -> str | None:
    for line in text.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "thread.started":
            return event.get("thread_id")
    return None
