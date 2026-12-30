from __future__ import annotations

import json
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import quote

from libs.common.exposed_tree import ExposedTree, TREE_VISIBLE_EXTENSIONS
from libs.common.hotspot_tracking import (
    HOTSPOT_CONFIG_FILE, HOTSPOT_MODULES, HOTSPOT_RESEARCH_FILES, HOTSPOT_UNDATED, HOTSPOT_WORKFLOW,
)


class HotspotTreeReader:
    def __init__(self, exposed: ExposedTree, leaf: Callable[[Path], dict[str, Any]],
                 episode: Callable[[str, str, Path | None], dict[str, Any]]) -> None:
        self._exposed = exposed
        self._leaf = leaf
        self._episode = episode

    @staticmethod
    def _date(value: object) -> str | None:
        if not isinstance(value, str):
            return None
        try:
            return value if date.fromisoformat(value).isoformat() == value else None
        except ValueError:
            return None

    def _rel(self, path: Path) -> str:
        return path.relative_to(self._exposed.root).as_posix()

    def allowed(self, path: Path) -> bool:
        return self._exposed.is_inside(self._rel(path)) and not any(
            part.is_symlink() for part in (path, *path.parents))

    def _file(self, path: Path) -> dict[str, Any]:
        return self._leaf(path) | {"navigation_href": "/file/" + quote(self._rel(path), safe="")}

    def subtree(self, path: Path, depth: int | None = 1) -> dict[str, Any]:
        return self._folder(path, None if depth is None else depth - 1)

    def _stub(self, folder: Path) -> dict[str, Any]:
        node: dict[str, Any] = {"type": "directory", "name": folder.name, "path": self._rel(folder),
                                "children": [], "lazy": True}
        if folder.name.startswith("_"):
            node["display_name"] = f"{folder.name} · 内部资料（无需阅读）"
        return node

    def _folder(self, path: Path, depth: int | None = None) -> dict[str, Any]:
        children = []
        for child in sorted(path.iterdir(), key=lambda item: (item.name.startswith("_"), item.name)):
            if child.name.startswith(".") or not self.allowed(child):
                continue
            if child.is_dir():
                if depth is not None and depth <= 0:
                    children.append(self._stub(child))
                else:
                    children.append(self._folder(child, None if depth is None else depth - 1))
            elif child.is_file() and child.suffix.lower() in TREE_VISIBLE_EXTENSIONS:
                children.append(self._file(child))
        node = {"type": "directory", "name": path.name, "path": self._rel(path), "children": children}
        if path.name.startswith("_"):
            node["display_name"] = f"{path.name} · 内部资料（无需阅读）"
        if path.parent.name == "03_production" and (path / "production" / "state.json").is_file():
            runtime = [child for child in children if child["name"] in {"audio", "reviews", "storyboard", "request_log.md"}
                       or child["type"] != "directory" and Path(child["name"]).suffix.lower() in {".json", ".jsonl", ".toml", ".yaml", ".yml", ".txt"}]
            if runtime:
                node["children"] = [child for child in children if child not in runtime]
                internal = next((child for child in node["children"] if child["name"] == "_internal"), None)
                if internal is None:
                    internal = {"type": "directory", "name": "_internal", "display_name": "_internal · 内部资料（无需阅读）",
                                "path": self._rel(path) + "/_internal", "children": []}
                    node["children"].append(internal)
                internal["children"].insert(0, {"type": "directory", "name": "_runtime", "display_name": "工具数据（无需阅读）",
                                                "path": self._rel(path) + "/_internal/_runtime", "children": runtime})
        machine = [child for child in node["children"] if child["type"] == "file"
                   and Path(child["name"]).suffix.lower() in {".json", ".jsonl", ".toml", ".yaml", ".yml", ".txt", ".log", ".err"}]
        if machine and path.name != "_internal":
            node["children"] = [child for child in node["children"] if child not in machine]
            internal = next((child for child in node["children"] if child["name"] == "_internal"), None)
            if internal is None:
                internal = {"type": "directory", "name": "_internal", "display_name": "_internal · 内部资料（无需阅读）",
                            "path": self._rel(path) + "/_internal", "children": []}
                node["children"].append(internal)
            internal["children"] = machine + internal["children"]
        return node

    def _topic(self, topic: Path, virtual: str, module: str) -> dict[str, Any]:
        if module == HOTSPOT_MODULES[1][0]:
            children = [self._file(topic / name) for name in sorted(HOTSPOT_RESEARCH_FILES)
                        if (topic / name).is_file() and self.allowed(topic / name)]
            for folder in (topic / "research", topic / "assets" / "source"):
                if folder.is_dir() and self.allowed(folder):
                    children.append(self._stub(folder))
            machine = [child for child in children if child["type"] == "file"
                       and Path(child["name"]).suffix.lower() in {".json", ".jsonl", ".toml", ".yaml", ".yml", ".txt", ".log", ".err"}]
            children = [child for child in children if child not in machine]
            if machine:
                children.append({"type": "directory", "name": "_internal", "display_name": "_internal · 内部资料（无需阅读）",
                                 "path": self._rel(topic) + "/_internal", "children": machine})
            return {"type": "directory", "name": topic.name, "path": virtual,
                    "display_name": topic.name, "children": children}
        node = self._episode(virtual, topic.name, topic)
        node["children"] = [child for child in node["children"] if child["name"] not in HOTSPOT_RESEARCH_FILES]
        for child in node["children"]:
            if child["type"] != "directory" and not child.get("navigation_href"):
                child["navigation_href"] = "/file/" + quote(child["path"], safe="")
        for folder in sorted(topic.iterdir()):
            if folder.is_dir() and folder.name not in {"research", "assets"} and self.allowed(folder):
                # Merge physical internal files with runtime files projected by the episode.
                node["children"].append(self._folder(folder, 0) if folder.name == "_internal" else self._stub(folder))
        machine = [child for child in node["children"] if child["type"] == "file"
                   and Path(child["name"]).suffix.lower() in {".json", ".jsonl", ".toml", ".yaml", ".yml", ".txt", ".log", ".err"}]
        if machine:
            node["children"] = [child for child in node["children"] if child not in machine]
            internal = next((child for child in node["children"] if child["name"] == "_internal"), None)
            if internal is None:
                internal = {"type": "directory", "name": "_internal", "display_name": "_internal · 内部资料（无需阅读）",
                            "path": self._rel(topic) + "/_internal", "children": []}
                node["children"].append(internal)
            internal["children"] = machine + internal["children"]
        internals = [child for child in node["children"] if child["name"] == "_internal"]
        if len(internals) > 1:
            merged = {"type": "directory", "name": "_internal", "display_name": "_internal · 内部资料（无需阅读）",
                      "path": self._rel(topic) + "/_internal",
                      "children": [grandchild for child in internals for grandchild in child["children"]]}
            node["children"] = [child for child in node["children"] if child["name"] != "_internal"] + [merged]
        return node

    def build(self, series: Path, title: str, topics: dict[str, Path]) -> dict[str, Any] | None:
        config_file = series / HOTSPOT_CONFIG_FILE
        if not config_file.is_file() or not self.allowed(config_file):
            return None
        try:
            config = json.loads(config_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if not isinstance(config, dict) or config.get("workflow") != HOTSPOT_WORKFLOW:
            return None
        assignments = config.get("episode_dates", {})
        assignments = assignments if isinstance(assignments, dict) else {}
        dated_topics: dict[str, list[Path]] = {}
        for topic in topics.values():
            day = self._date(assignments.get(topic.name)) or HOTSPOT_UNDATED
            dated_topics.setdefault(day, []).append(topic)
        days = set(dated_topics)
        days.update(child.name for child in series.iterdir()
                    if child.is_dir() and self.allowed(child) and self._date(child.name))
        rel = self._rel(series)
        children = []
        for day in sorted(days - {HOTSPOT_UNDATED}, reverse=True) + ([HOTSPOT_UNDATED] if HOTSPOT_UNDATED in days else []):
            modules = []
            for module, label in HOTSPOT_MODULES:
                folder = series / day / module
                contents = self._folder(folder, 1)["children"] if folder.is_dir() and self.allowed(folder) else []
                if module != HOTSPOT_MODULES[0][0]:
                    contents.extend(self._topic(topic, f"{rel}/{day}/{module}/{topic.name}", module)
                                    for topic in sorted(dated_topics.get(day, [])))
                modules.append({"type": "directory", "name": module, "display_name": label,
                                "path": f"{rel}/{day}/{module}", "children": contents})
            children.append({"type": "directory", "name": day,
                             "display_name": "日期未登记" if day == HOTSPOT_UNDATED else day,
                             "path": f"{rel}/{day}", "children": modules})
        node = {"type": "directory", "name": series.name, "display_name": title, "path": rel, "children": children}
        readme = series / "README.md"
        if readme.is_file() and self.allowed(readme):
            node["navigation_href"] = "/file/" + quote(self._rel(readme), safe="")
        return node
