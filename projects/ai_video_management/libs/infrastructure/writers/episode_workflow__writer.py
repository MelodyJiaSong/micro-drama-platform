from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from threading import RLock
from typing import Any

from libs.common.safe_resolve import SafeResolver


class EpisodeWorkflowWriter:
    def __init__(self, repo_root: Path) -> None:
        self.resolver = SafeResolver(repo_root)
        self.lock = RLock()

    def write_story(self, episode_path: str, document: dict[str, Any]) -> None:
        path = self.resolver.resolve(f"{episode_path}/story.json")
        if path is None or not path.parent.is_dir():
            raise FileNotFoundError("无效故事路径")
        self._atomic_write(path, json.dumps(document, ensure_ascii=False, indent=2) + "\n")

    @staticmethod
    def _atomic_write(path: Path, text: str) -> None:
        fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".workflow-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
                stream.write(text)
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
