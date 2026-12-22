import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from libs.common.game_capture import CaptureDataError
from libs.domain.entities.game_music__entity import GameMusicEntity
from libs.infrastructure.readers.game_capture__reader import GameCaptureReader


class GameMusicReader:
    def __init__(self, capture: GameCaptureReader) -> None:
        self.capture = capture

    @lru_cache(maxsize=256)
    def _digest(self, path: Path, identity: tuple[int, int, int]) -> str:
        return self.capture.media.digest(path)

    def _valid(self, path: Path, expected: str) -> bool:
        try:
            info = self.capture.media.safe(path).stat()
            return self._digest(path, (info.st_ino, info.st_size, info.st_mtime_ns)) == expected
        except (OSError, CaptureDataError):
            return False

    def load(self, drama: str) -> GameMusicEntity:
        self.capture.catalog(drama)
        root = self.capture.root
        media = self.capture.media
        folder = media.safe(root / drama / "_internal/music")
        if not (folder / "catalog.json").is_file():
            raise CaptureDataError("本剧尚未建立实机曲库。", 404)

        def read(path: Path) -> dict[str, Any]:
            return json.loads(media.safe(path).read_text(encoding="utf-8-sig"))

        data = read(folder / "catalog.json")
        levels = folder / "levels.json"
        data["levels"] = read(levels) if levels.is_file() else {}
        choices = folder / "choices.json"
        current = all(not media.issue(root / path, digest) for path, digest in data["inputs"].items())
        navigation = media.safe(root / data["navigation"])
        expected = sorted((s["scene"], s["episode"]) for s in data["scenes"] if "scene" in s)
        actual = sorted((s["id"], s.get("part", "")) for s in read(navigation)["scenePreviews"]
                        if re.fullmatch(r"s\d+", s["id"])) if navigation.is_file() else []
        current = current and actual == expected
        seen: set[str] = set()
        for row in data["tracks"]:
            versions = row["versions"] = {}
            key = f"{row['id']:03}"
            original = folder / "original" / (key + ".wav")
            if original != root / row["file"] or not self._valid(original, row["sha256"]):
                continue
            versions["original"] = dict(file=row["file"], sha256=row["sha256"])
            for version in ("A", "B"):
                base = folder / "arrangements" / key / version
                if not (base / "receipt.json").is_file():
                    continue
                receipt = read(base / "receipt.json")
                audio = base / "music.wav"
                digest = receipt.get("sha256")
                if (receipt.get("track") != row["id"] or receipt.get("version") != version
                        or receipt.get("original") != row["sha256"] or not digest
                        or digest in seen or digest in {t["sha256"] for t in data["tracks"]}
                        or not self._valid(audio, digest)):
                    continue
                seen.add(digest)
                versions[version] = dict(file=audio.relative_to(root).as_posix(), sha256=digest)
        return GameMusicEntity(data, read(choices) if choices.is_file() else {}, current)
