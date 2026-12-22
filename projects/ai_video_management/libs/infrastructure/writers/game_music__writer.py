import json
from pathlib import Path
from threading import RLock
from typing import Any
from uuid import uuid4

from libs.infrastructure.readers.capture_media__reader import CaptureMediaReader


class GameMusicWriter:
    def __init__(self, repo_root: Path) -> None:
        self.root = repo_root.resolve()
        self.media = CaptureMediaReader(self.root)
        self.lock = RLock()

    def save(self, drama: str, choices: dict[str, Any]) -> None:
        path = self.media.safe(self.root / drama / "_internal/music/choices.json")
        tmp = path.with_suffix(f".{uuid4().hex}.tmp")
        try:
            tmp.write_text(json.dumps(choices, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
