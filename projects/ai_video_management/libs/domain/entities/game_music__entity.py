import hashlib
import json
from typing import Any

from libs.common.game_capture import CaptureDataError


class GameMusicEntity:
    def __init__(self, catalog: dict[str, Any], choices: dict[str, Any], current: bool) -> None:
        self.catalog = catalog
        self.choices = choices
        self.current = current

    def view(self) -> dict[str, Any]:
        data = {**self.catalog, "current": self.current}
        for t in data["tracks"]:
            choice = self.choices.get(str(t["id"]))
            t["selected"] = next((k for k, v in t["versions"].items() if choice == {
                "version": k, "sha256": v["sha256"], "original": t["sha256"]}), None)
            t["stale"] = bool(choice and not t["selected"])
        data["revision"] = hashlib.sha256(json.dumps([data, self.choices], sort_keys=True).encode()).hexdigest()
        return data

    def choose(self, track: int, version: str | None, revision: str) -> None:
        if revision != self.view()["revision"]:
            raise CaptureDataError("曲库或选择已更新，请重新加载。", 409)
        row = next((t for t in self.catalog["tracks"] if t["id"] == track), None)
        if not row or (version and version not in row["versions"]):
            raise CaptureDataError("该曲没有可选的此版本。")
        if version:
            self.choices[str(track)] = dict(version=version, sha256=row["versions"][version]["sha256"],
                                             original=row["sha256"])
        else:
            self.choices.pop(str(track), None)

    def edit(self, episode: str, scene: str) -> dict[str, Any]:
        view = self.view()
        matches = [s for s in view["scenes"] if s.get("episode") == episode and s.get("scene") == scene]
        if not self.current or len(matches) != 1:
            raise CaptureDataError("当前分集与场次没有唯一有效的配乐对应。", 409)
        row, = matches
        tracks = {t["id"]: t for t in view["tracks"]}
        cues = []
        for cue in row["cues"]:
            entry = dict(cue, batch=cue.get("batch", row["batch"]))
            if cue["track"]:
                track = tracks[cue["track"]]
                version = track["selected"]
                if not version:
                    raise CaptureDataError(f"曲号 {cue['track']:03} 尚未选择或文件已变更。", 409)
                entry.update(track["versions"][version], version=version, original=track["sha256"])
            cues.append(entry)
        return {**row, "cues": cues, "clock": "game_capture_ms", "revision": view["revision"]}
