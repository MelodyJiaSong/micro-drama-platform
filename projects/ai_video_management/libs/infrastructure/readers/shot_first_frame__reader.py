"""逐镜读取当前首帧及其提示词，不从历史版本目录推测。"""
from __future__ import annotations

from pathlib import Path
from typing import Any


PLANNING = "planning"


def first_frame_name(shot: str) -> str:
    return f"{shot}_first_frame.png"


class ShotFirstFrameReader:
    def __init__(self, repo_root: Path) -> None:
        self.root = repo_root

    def read(self, episode_path: str, filming: dict[str, Any]) -> dict[str, dict[str, Any]]:
        """完整镜头 key → {path, mtime, prompt}；图还没出时 path 为空串、mtime 为 0。"""
        episode = self.root / episode_path
        episode_id = episode.name
        out: dict[str, dict[str, Any]] = {}
        for scene in filming.get("scenes", []):
            for shot in scene.get("shots", []):
                key = shot["productionKey"]
                planning = episode / "scenes" / scene["id"] / "shots" / shot["id"] / PLANNING
                if not planning.is_dir() or not planning.resolve().is_relative_to(episode.resolve()):
                    continue
                image = planning / first_frame_name(shot["id"])
                prompt = planning / f"{shot['id']}_first_frame_prompt.txt"
                found = image.is_file() and not image.is_symlink()
                out[key] = {
                    "path": self._rel(image) if found else "",
                    "mtime": int(image.stat().st_mtime_ns // 1_000_000) if found else 0,
                    "prompt": self._rel(prompt) if prompt.is_file() and not prompt.is_symlink() else "",
                }
        return out

    def _rel(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()
