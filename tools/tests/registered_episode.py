"""Write a minimal registered timeline for tests of consumers of the shared drama schema."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def register_episode(ep: Path, scenes: list[dict]) -> None:
    folder = ep / "_internal/scene_shots"
    folder.mkdir(parents=True, exist_ok=True)
    table, index = {}, []
    stage = {"id": "room", "version": "1", "sha256": "b" * 64}
    master = {"id": "master", "version": "1", "sha256": "a" * 64}
    for scene in scenes:
        sid = scene["id"]
        part, local = sid.rsplit("_", 1)
        path = folder / (sid + ".json")
        path.write_text(json.dumps({**scene, "id": local, "part": part}), encoding="utf8")
        index.append({"part": part, "id": local, "count": len(scene["shots"])})
        selection = []
        for row in scene["shots"]:
            key = sid + "_" + row["id"]
            plate = {"id": "plate_" + key, "version": "1", "sha256": hashlib.sha256(key.encode()).hexdigest()}
            selection.append(dict(id=row["id"], productionKey=key, title=row.get("title") or key,
                                  actionType="普通", environment=dict(home="room", master=master, plate=plate,
                                                                  source=None, method="直接"),
                                  speakers=[], characterPackages={}, references=[plate], unresolved=[]))
        table[sid] = dict(part=part, title=scene.get("location") or scene.get("title") or sid,
                          sheet=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                          stage=dict(instance="room", blender=stage), shots=selection)
    (folder / "index.json").write_text(json.dumps(dict(numbering="local-v1", scenes=index)), encoding="utf8")
    (ep / "_internal/scene_assets.json").write_text(
        json.dumps(dict(assetStandard="drama-assets/v2", numbering="local-v1",
                        drama=ep.parent.parent.name, episode=ep.name, scenes=table)), encoding="utf8")
