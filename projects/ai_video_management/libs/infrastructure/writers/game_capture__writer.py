import os
from pathlib import Path
from threading import RLock
from uuid import uuid4

from libs.common.game_capture import LEDGER, Register
from libs.infrastructure.readers.capture_media__reader import CaptureMediaReader


class GameCaptureWriter:
    def __init__(self, repo_root: Path) -> None:
        self.lock = RLock()
        self._paths = CaptureMediaReader(repo_root)

    def save(self, folder: Path, register: Register) -> None:
        target = self._paths.safe(folder / LEDGER)
        temp = target.with_name(f".{uuid4().hex}.tmp")
        try:
            with temp.open("x", encoding="utf-8") as stream:
                stream.write(register.model_dump_json(indent=2) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
