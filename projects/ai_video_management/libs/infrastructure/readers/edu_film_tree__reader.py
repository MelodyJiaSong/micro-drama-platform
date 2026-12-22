from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode

from libs.common.exposed_tree import ExposedTree, TREE_VISIBLE_EXTENSIONS


class EduFilmTreeReader:
    def __init__(self, exposed: ExposedTree, leaf: Callable[[Path], dict[str, Any]]) -> None:
        self._exposed = exposed
        self._leaf = leaf

    def _read(self, path: Path) -> dict[str, Any]:
        if not self._exposed.is_inside(path.relative_to(self._exposed.root).as_posix()) or not path.is_file() or path.is_symlink():
            return {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def _material(self, path: str, label: str, virtual: str) -> dict[str, Any] | None:
        if not path or not self._exposed.is_inside(path):
            return None
        file = self._exposed.root / path
        if not file.is_file() or file.is_symlink() or file.suffix.lower() not in TREE_VISIBLE_EXTENSIONS:
            return None
        return self._leaf(file) | {"path": virtual, "display_name": label,
                                  "navigation_href": "/file/" + quote(path, safe="")}

    def build(self, topic: Path, virtual: str) -> list[dict[str, Any]]:
        preview = self._read(topic / "preview.json")
        items = preview.get("items", [])
        if not isinstance(items, list) or not items:
            return []
        rel = topic.relative_to(self._exposed.root).as_posix()
        board = self._read(topic / "storyboard/storyboard.json")
        sources = {str(shot.get("id")): shot for scene in board.get("scenes", [])
                   for shot in scene.get("shots", [])}
        timelines = {lang: self._read(topic / f"production_timeline{suffix}.json")
                     for lang, suffix in (("zh", ""), ("en", ".en"))}
        scenes = []
        for scene_index, chapter in enumerate(preview.get("chapters", []), 1):
            scene_id = str(chapter["id"])
            own = [item for item in items if item.get("chapter") == scene_id]
            if not own:
                continue
            scene_path = f"{virtual}/scenes/{scene_id}"
            shots = []
            for shot_index, item in enumerate(own, 1):
                shot_id = f"st{shot_index}"
                shot_path = f"{scene_path}/shots/{shot_id}"
                title = str(item.get("title", ""))
                source_id, separator, description = title.partition("·")
                source = sources.get(source_id.strip(), {})
                materials = []
                paths = [(source.get("image", {}) or {}).get("path", item.get("image", "")),
                         source.get("framePrompt", ""), source.get("packPrompt", "")]
                for key, path, label in zip(("image", "frame", "prompt"), paths, ("首帧", "画面描述", "视频提示词")):
                    if material := self._material(path, label, f"{shot_path}/{key}"):
                        materials.append(material)
                for lang, timeline in timelines.items():
                    rendered = next((shot for shot in timeline.get("shots", [])
                                     if str(shot.get("id")) == source_id.strip()), {})
                    for index, segment in enumerate(rendered.get("segments", []), 1):
                        path = f"{rel}/{segment.get('video', '')}"
                        label = f"{'中文' if lang == 'zh' else '英文'}原生视频 · {index}"
                        if material := self._material(path, label, f"{shot_path}/{lang}/{index}"):
                            materials.append(material)
                internal = [material for material in materials if material["display_name"] in {"画面描述", "视频提示词"}]
                materials = [material for material in materials if material not in internal]
                if internal:
                    materials.append({"type": "directory", "name": "_internal", "display_name": "内部资料（无需阅读）",
                                      "path": f"{shot_path}/_internal", "children": internal})
                shots.append({"type": "directory", "name": shot_id, "path": shot_path,
                              "display_name": f"{shot_id} · {description.strip() if separator else title}",
                              "navigation_href": "/episode-preview?" + urlencode(
                                  {"path": rel, "scene": scene_id, "shot": shot_id}),
                              "children": materials})
            scenes.append({"type": "directory", "name": scene_id, "path": scene_path,
                           "display_name": f"Scene {scene_index} · {chapter.get('title', '')}",
                           "navigation_href": "/episode-preview?" + urlencode({"path": rel, "scene": scene_id}),
                           "children": shots})
        return scenes
