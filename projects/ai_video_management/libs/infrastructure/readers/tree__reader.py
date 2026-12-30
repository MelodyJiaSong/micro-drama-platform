from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from libs.common import asset_link, drama_ref, equipment_key, prop_key, scene_key
from libs.common.drama_layout import EQUIPMENT_DIR_NAME, is_equipment_tool_dir, props_dir
from libs.common.episode_workflow import MODULE_NAV_LABELS, MODULES, PLACEHOLDER_STAGES, WORLD_FACTS_FILE, WORKFLOW_ID, WORKFLOW_MARKER
from libs.common.production_key import BACKGROUND_DIR_NAME, SCENES_DIR_NAME
from libs.common.scene_cut import CUT_FILE_PATTERN, CUT_STAGES, EDIT_DIR, EPISODE_CUT, POST_CUT, POST_DIR, POST_FILE_PATTERN
from urllib.parse import quote, urlencode
from libs.common.exposed_roots import EDU_VIDEOS_DIR
from libs.common.exposed_tree import ExposedTree, TREE_VISIBLE_EXTENSIONS
from libs.common.game_capture import CAPTURE_INDEX, CAPTURE_KEY, CAPTURE_ROUTE
from libs.domain.errors.file__error import FileNotInSandboxError
from libs.domain.errors.media__error import NotUnderAiVideosError
from libs.infrastructure.readers.scene_registry__reader import SceneRegistryReader
from libs.infrastructure.readers.edu_film_tree__reader import EduFilmTreeReader
from libs.common.hotspot_tracking import HOTSPOT_CONFIG_FILE
from libs.infrastructure.readers.hotspot_tree__reader import HotspotTreeReader

_IMAGE_EXTENSIONS: frozenset[str] = frozenset({".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"})
_VIDEO_EXTENSIONS: frozenset[str] = frozenset({".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"})
_AUDIO_EXTENSIONS: frozenset[str] = frozenset({".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"})
_PDF_EXTENSIONS: frozenset[str] = frozenset({".pdf"})
# White-model meshes (image-to-3D output / `tools/whitemodel_normalize.py` input).
# Their own node type so the sidebar marks them and the UI knows to preview them
# in <model-viewer> rather than treat them as an opaque download.
_MODEL_EXTENSIONS: frozenset[str] = frozenset({".glb", ".gltf"})
_CJK_RE = re.compile("[\u4e00-\u9fff]")
_DIGITS_RE = re.compile(r"(\d+)")
# Series-level new-drama development framework (xihuan follow-up 001); the UI route lives in lib/devPreview.ts.
DEV_FRAMEWORK_DIR = "framework"
DEV_DOCS_DIR = "0_开发"
DEV_PREVIEW_ROUTE = "/dev-preview"


def _natural(name: str) -> list[str | int]:
    """Sort key that orders embedded numbers by value (p9 < p10, bg2 < bg10)."""
    return [int(t) if t.isdigit() else t for t in _DIGITS_RE.split(name.lower())]
# Chinese display labels for the shared system folders under `ai_videos/` (they
# carry no README H1 to derive a title from). Each of these is its own
# "library" main page in the UI.
_SYSTEM_FOLDER_LABELS_ZH: dict[str, str] = {
    "_research": "选题调研",
}
# A folder holding this file is marked obsolete (`"obsolete": true`, plus
# `"obsolete_note"` = the marker's path): content made with, or only serving, the
# removed 0–7 stage pipeline, kept for reference until it is redone with the
# six-module workflow (follow-up 233). A drama inherits the mark from its series
# folder — the only `ai_videos/` ancestor a drama root can have — and its own
# marker, if any, wins as the note.
OBSOLETE_MARKER_NAME: str = "OBSOLETE.md"
PROPS_DIR_NAME: str = "props"
# Asset trees whose keyed entries are labelled by their grammar alone
# (`p15 两层石木旅店`, `e12 蓝_维里甘之拳`); an unkeyed name — an equipment
# category / slot folder, `item.toml`, `registry.toml` — keeps its own.
_KEY_LABELS: dict[str, Callable[[str], str | None]] = {
    PROPS_DIR_NAME: prop_key.label,
    EQUIPMENT_DIR_NAME: equipment_key.label,
}
# The asset trees whose entries are labelled `{key} {rest}` (follow-ups 173 / 174).
_KEYED_TREES: frozenset[str] = frozenset({SCENES_DIR_NAME, BACKGROUND_DIR_NAME, *_KEY_LABELS})
# Tool-owned folders inside a scenes tree, labelled because their names say
# nothing to a reader (follow-up 173): a subject's script-built 3D scene, and a
# subject's per-block links into `props/`.
_SCENE_DIR_LABELS_ZH: dict[str, str] = {
    "_blender": "3D 场景",
    "assets": "本场景资产",
}
# A zone's layout input (`scenes/{大陆}/{区}/_plan/plan.toml` + apply report) is
# tool state, not an asset library — never shown (follow-up 174).
_HIDDEN_DIR_NAMES: frozenset[str] = frozenset({"_plan", "_internal"})
_MACHINE_EXTENSIONS: frozenset[str] = frozenset({".json", ".jsonl", ".toml", ".yaml", ".yml", ".txt", ".log", ".err"})

# 教学视频一节（follow-up 357）：系列 → 课程表的季 → 期。课程表格式见 ai_videos/edu_videos/ai_terms/课程表.md。
EDU_SECTION_NAME = "教学视频"
EDU_SYLLABUS_FILE = "课程表.md"
EDU_SYLLABUS_NODE = "syllabus"   # 季与期是虚拟节点，路径挂在系列下这个名字里，不对应真实目录
EDU_TOPIC_DIR_RE = re.compile(r"(t\d+)_.+")
EDU_SEASON_RE = re.compile(r"^###\s*第\s*(\d+)\s*季\s*(.*)$")
EDU_ROW_RE = re.compile(r"^\|\s*(\d+-\d+)\s*\|\s*(t\d+)\s*(✅)?\s*\|\s*([^|]+?)\s*\|")
EDU_TOPIC_LINK_RE = re.compile(r"^\|\s*\[([^\]]+)\]\(([A-Za-z0-9_-]+\.md)\)\s*\|")
EDU_TOPIC_FILE_EXTENSIONS: frozenset[str] = frozenset({".md", ".json"})


def _obsolete_note(children: list[dict[str, Any]]) -> str | None:
    """Path of the folder's own `OBSOLETE.md` among its walked children, else None."""
    return next((c["path"] for c in children
                 if c["type"] == "file" and c["name"] == OBSOLETE_MARKER_NAME and not c.get("is_link")), None)


def _mark_obsolete(node: dict[str, Any], note: str | None) -> None:
    if note:
        node["obsolete"] = True
        node["obsolete_note"] = note


class TreeReader:
    """List project names, open a single branch, then expand individual folders."""

    def __init__(self, exposed: ExposedTree, scene_registry: SceneRegistryReader | None = None) -> None:
        self._exposed = exposed
        self._root = exposed.root
        self._root_prefix = str(self._root).rstrip(os.sep) + os.sep
        self._scene_registry = scene_registry or SceneRegistryReader()

    def _folders(self, root: Path) -> list[Path]:
        if not root.is_dir() or root.is_symlink() or getattr(root, "is_junction", lambda: False)():
            return []
        excluded = self._exposed.excluded_dirs()
        with os.scandir(root) as entries:
            return sorted(Path(e.path) for e in entries if e.name not in excluded and not e.name.startswith(".")
                          and e.is_dir(follow_symlinks=False) and not getattr(e, "is_junction", lambda: False)())

    def _marker(self, folder: Path) -> str | None:
        marker = folder / OBSOLETE_MARKER_NAME
        return self._rel(marker) if marker.is_file() and not marker.is_symlink() else None

    @staticmethod
    def _has_capture(folder: Path, config: dict) -> bool:
        catalog = folder / CAPTURE_INDEX
        return (config.get(CAPTURE_KEY) == CAPTURE_INDEX and catalog.is_file()
                and not any(p.is_symlink() or getattr(p, "is_junction", lambda: False)()
                            for p in [catalog, *catalog.parents]))

    @staticmethod
    def _workflow_options(folder: Path, node: dict[str, Any]) -> dict[str, Any]:
        """Workflow metadata can declare extra resources, never select another layout."""
        marker = folder / WORKFLOW_MARKER
        episodes = folder / "episodes"
        if not node.get("is_drama") or not (marker.is_file() or episodes.is_dir()):
            return {}
        node["workflow"] = WORKFLOW_ID
        if not marker.is_file():
            return {}
        try:
            if not marker.is_symlink():
                config = json.loads(marker.read_text(encoding="utf-8"))
                if isinstance(config, dict):
                    return config
        except (OSError, ValueError):
            pass
        node["workflow_problem"] = "workflow.json 无法读取，请检查配置。资产和分集仍按各自的登记表显示。"
        return {}

    def _project_stub(self, folder: Path, series_note: str | None = None) -> dict[str, Any]:
        node: dict[str, Any] = {"type": "directory", "name": folder.name, "path": self._rel(folder),
                                "lazy": True, "branch": True, "children": []}
        if not folder.name.startswith("_"):
            node["is_drama"] = True
        config = self._workflow_options(folder, node)
        if self._has_capture(folder, config):
            node["review_hint"] = True
        title = _SYSTEM_FOLDER_LABELS_ZH.get(folder.name) or self._project_zh_title(folder)
        if title:
            node["display_name"] = title
        _mark_obsolete(node, self._marker(folder) or series_note)
        return node

    def index(self) -> dict[str, Any]:
        """Names for the sidebar, home and drama picker. No episodes, asset trees or teaching topics."""
        projects = []
        for folder in self._folders(self._root / "ai_videos"):
            if self._rel(folder) == EDU_VIDEOS_DIR:
                continue
            if drama_ref.is_series_dir(folder):
                note = self._marker(folder)
                members = [self._project_stub(m, note) for m in self._folders(folder)
                           if not m.name.startswith("_") and m.name != DEV_FRAMEWORK_DIR]
                node = {"type": "series", "name": folder.name, "path": self._rel(folder),
                        "display_name": self._series_zh_title(folder), "lazy": True, "branch": True,
                        "children": members}
                _mark_obsolete(node, note)
            else:
                node = self._project_stub(folder)
            projects.append(node)
        projects.sort(key=lambda n: n["name"] == "_deleted")
        sections = [{"type": "section", "name": "AI Videos", "path": "", "children": projects}]
        edu = []
        for folder in self._folders(self._root / EDU_VIDEOS_DIR):
            if folder.name.startswith("_") or folder.name == "edu_videos":
                continue
            readme = folder / "README.md"
            node = {"type": "directory", "name": folder.name, "path": self._rel(folder), "children": [],
                    "display_name": self._edu_title(readme) or folder.name, "lazy": True, "branch": True}
            landing = readme if (folder / HOTSPOT_CONFIG_FILE).is_file() else folder / EDU_SYLLABUS_FILE
            if landing.is_file() and not landing.is_symlink():
                node["navigation_href"] = "/file/" + quote(self._rel(landing), safe="")
            edu.append(node)
        if edu:
            projects.insert(0, {"type": "section", "name": EDU_SECTION_NAME, "path": EDU_VIDEOS_DIR, "children": edu})
        return {"type": "section", "name": "root", "path": "", "children": sections}

    def branch(self, path: str) -> dict[str, Any]:
        """Open one projected root. Match real directory names, never arbitrary user-supplied paths."""
        parts = path.split("/")
        if len(parts) not in (2, 3) or parts[0] != "ai_videos":
            raise NotUnderAiVideosError(path)
        folder = next((d for d in self._folders(self._root / parts[0]) if d.name == parts[1]), None)
        if folder is None or not self._exposed.is_inside(self._rel(folder)):
            raise FileNotInSandboxError(path)
        if self._rel(folder) == EDU_VIDEOS_DIR:
            if len(parts) != 3 or parts[2].startswith("_") or parts[2] == folder.name:
                raise FileNotInSandboxError(path)
            folder = next((d for d in self._folders(folder) if d.name == parts[2]), None)
            if folder is None:
                raise FileNotInSandboxError(path)
            return self._edu_series(folder)
        series = drama_ref.is_series_dir(folder)
        if len(parts) == 3:
            if not series:
                raise FileNotInSandboxError(path)
            member = next((d for d in self._folders(folder) if d.name == parts[2]), None)
            if member is None:
                raise FileNotInSandboxError(path)
            node = self._walk_project(member, self._marker(folder))
        elif series:
            node = self._walk_series(folder)
        else:
            node = self._walk_project(folder)
        return node

    def _world_rules(self, project: Path) -> dict[str, Any] | None:
        world = project / "2_世界观人设" / WORLD_FACTS_FILE
        if (world.is_file() and not world.is_symlink() and not world.parent.is_symlink()
                and not getattr(world.parent, "is_junction", lambda: False)()):
            return dict(self._leaf_for(world), display_name="世界规则")
        return None

    def subtree(self, rel_path: str, depth: int | None = 1, *, shallow: bool = False) -> dict[str, Any]:
        """One real folder under `ai_videos/` for a lazy stub: its children,
        `depth` folder levels deep (None = everything below). Only `children`
        is meant to replace the stub's; the stub keeps its own labels."""
        rel = rel_path.strip().strip("/")
        parts = rel.split("/") if rel else []
        if not parts or parts[0] != "ai_videos" or any(part in {"", ".", ".."} for part in parts) or "\\" in rel:
            raise NotUnderAiVideosError(rel_path)
        # A project root must go through branch(), never a raw recursive folder scan.
        if len(parts) < 3 or (len(parts) == 3 and rel.startswith(EDU_VIDEOS_DIR + "/")):
            raise FileNotInSandboxError(rel_path)
        target = self._root.joinpath(*parts)
        if rel.startswith(EDU_VIDEOS_DIR + "/"):
            reader = HotspotTreeReader(self._exposed, self._leaf_for, self._edu_episode)
            if not target.is_dir() or not reader.allowed(target):
                raise FileNotInSandboxError(rel_path)
            return reader.subtree(target, depth)
        if (not self._exposed.is_inside(rel) or not target.is_dir()
                or any(p.is_symlink() or getattr(p, "is_junction", lambda: False)()
                       for p in [target, *target.parents][:len(parts)])
                or any(part in self._exposed.excluded_dirs() for part in parts)):
            raise FileNotInSandboxError(rel_path)
        if len(parts) == 3 and drama_ref.is_series_dir(target.parent):
            raise NotUnderAiVideosError(rel_path)
        children = self._walk_filtered(target, self._is_allowed_leaf, depth=None if depth is None else depth - 1, shallow=shallow)
        if target.name == "0_research" and (world := self._world_rules(target.parent)):
            children.insert(0, world)
        node: dict[str, Any] = {"type": "directory", "name": target.name, "path": self._rel(target), "children": children}
        _mark_obsolete(node, _obsolete_note(children))
        return node

    def _edu_series(self, series_dir: Path) -> dict[str, Any]:
        rel = self._rel(series_dir)
        topics = {m.group(1): d for d in series_dir.iterdir()
                  if d.is_dir() and not d.is_symlink() and (m := EDU_TOPIC_DIR_RE.fullmatch(d.name))}
        readme, syllabus = series_dir / "README.md", series_dir / EDU_SYLLABUS_FILE
        title = self._edu_title(readme) or series_dir.name
        hotspot = HotspotTreeReader(self._exposed, self._leaf_for, self._edu_episode).build(series_dir, title, topics)
        if hotspot is not None:
            return hotspot
        children: list[dict[str, Any]] = []
        node: dict[str, Any] = {"type": "directory", "name": series_dir.name, "display_name": title,
                                "path": rel, "children": children}
        seasons = self._edu_seasons(syllabus) if syllabus.is_file() and not syllabus.is_symlink() else []
        standalone = self._edu_standalone_topics(syllabus) if not seasons else []
        if syllabus.is_file() and not syllabus.is_symlink():
            node["navigation_href"] = "/file/" + quote(self._rel(syllabus), safe="")
            children.append({"type": "file", "name": syllabus.name,
                             "display_name": "主题列表" if standalone else "课程表", "path": self._rel(syllabus)})
        if readme.is_file() and not readme.is_symlink():
            children.append({"type": "file", "name": readme.name, "display_name": "系列说明", "path": self._rel(readme)})
        children.extend(standalone)
        listed: set[str] = set()
        for number, season_title, rows in seasons:
            episodes = []
            for code, topic_id, word in rows:
                listed.add(topic_id)
                episodes.append(self._edu_episode(f"{rel}/{EDU_SYLLABUS_NODE}/{code}", f"{code} {word}", topics.get(topic_id),
                                                   syllabus_href=node["navigation_href"] + "?" + urlencode({"ep": code})))
            children.append({"type": "directory", "name": f"s{number}", "display_name": season_title,
                             "path": f"{rel}/{EDU_SYLLABUS_NODE}/s{number}", "children": episodes})
        standalone_paths = {child["path"] for child in standalone}
        rest = sorted((t for t in topics if t not in listed and self._rel(topics[t]) not in standalone_paths), key=_natural)
        if rest and seasons:
            children.append({"type": "directory", "name": "_unlisted", "display_name": "未排进课程表",
                             "path": f"{rel}/{EDU_SYLLABUS_NODE}/_unlisted",
                             "children": [self._edu_episode(self._rel(topics[t]), topics[t].name, topics[t]) for t in rest]})
        elif rest:
            children.extend(self._edu_episode(self._rel(topics[t]), topics[t].name, topics[t]) for t in rest)
        return node

    def _edu_standalone_topics(self, syllabus: Path) -> list[dict[str, Any]]:
        if not syllabus.is_file() or syllabus.is_symlink():
            return []
        nodes = []
        for line in syllabus.read_text(encoding="utf-8").splitlines():
            if not (match := EDU_TOPIC_LINK_RE.match(line)):
                continue
            topic = syllabus.parent / match.group(2)
            if topic.is_file() and not topic.is_symlink():
                folder = topic.with_suffix("")
                title = match.group(1).strip()
                if EDU_TOPIC_DIR_RE.fullmatch(folder.name) and folder.is_dir() and not folder.is_symlink():
                    node = self._edu_episode(self._rel(folder), title, folder)
                    node["display_name"] = title
                    node.setdefault("navigation_href", "/file/" + quote(self._rel(topic), safe=""))
                else:
                    node = self._leaf_for(topic)
                    node["display_name"] = title
                nodes.append(node)
        return nodes

    @staticmethod
    def _edu_title(readme: Path) -> str | None:
        if not readme.is_file() or readme.is_symlink():
            return None
        for line in readme.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return re.sub(r"[（(][^）)]*[）)]\s*$", "", line[2:]).strip() or None
        return None

    @staticmethod
    def _edu_seasons(syllabus: Path) -> list[tuple[str, str, list[tuple[str, str, str]]]]:
        """`### 第 N 季 · 名（M 期）` 起一季，其下 `| 季-集 | tNN ✅ | 词 | …` 每行一期。"""
        seasons: list[tuple[str, str, list[tuple[str, str, str]]]] = []
        for line in syllabus.read_text(encoding="utf-8").splitlines():
            if (m := EDU_SEASON_RE.match(line)):
                seasons.append((m.group(1), f"第 {m.group(1)} 季 {m.group(2).strip()}".strip(), []))
            elif seasons and (m := EDU_ROW_RE.match(line)):
                seasons[-1][2].append((m.group(1), m.group(2), m.group(4).strip()))
        return seasons

    def _edu_episode(self, path: str, label: str, topic: Path | None, syllabus_href: str | None = None) -> dict[str, Any]:
        if topic is None:   # 还没目录：点开课程表（带 ?ep= 只为高亮这一行，阅读页不看它）
            node = {"type": "directory", "name": label, "display_name": f"{label} · 规划", "path": path, "children": []}
            if syllabus_href:
                node["navigation_href"] = syllabus_href
            return node
        topic_files = [f for f in sorted(topic.iterdir(), key=lambda f: _natural(f.name))
                       if f.is_file() and not f.is_symlink() and f.suffix.lower() in EDU_TOPIC_FILE_EXTENSIONS]
        files = [self._leaf_for(f) for f in topic_files if f.suffix.lower() == ".md"]
        internal = [self._leaf_for(f) for f in topic_files if f.suffix.lower() != ".md"]
        storyboard = topic / "storyboard" / "storyboard.json"
        if storyboard.is_file() and not storyboard.is_symlink():
            files.insert(0, {"type": "file", "name": "storyboard", "display_name": "故事板",
                             "path": f"{path}/storyboard",
                             "navigation_href": "/storyboard-preview?" + urlencode({"path": self._rel(topic)})})
        files[1:1] = EduFilmTreeReader(self._exposed, self._leaf_for).build(topic, path)
        if internal:
            files.append({"type": "directory", "name": "_internal", "display_name": "内部资料（无需阅读）",
                          "path": self._rel(topic / "_internal"), "children": internal})
        done = any((topic / "final").glob("*.mp4")) if (topic / "final").is_dir() else False
        node: dict[str, Any] = {"type": "directory", "name": topic.name,
                                "display_name": label + (" ✅" if done else " · 制作中"),
                                "path": path, "children": files}
        if (topic / "preview.json").is_file():
            node["navigation_href"] = "/episode-preview?" + urlencode({"path": self._rel(topic)})
        return node

    def _walk_project(self, project_dir: Path, series_note: str | None = None) -> dict[str, Any]:
        # Source files remain addressable in the reader, never as an alternative asset navigator.
        drama = not project_dir.name.startswith("_")
        sub = self._walk_filtered(project_dir, self._is_allowed_leaf, depth=0, shallow=True,
                                  project_root=drama or project_dir.name == drama_ref.SERIES_SHARED_DIR_NAME)
        node: dict[str, Any] = {
            "type": "directory",
            "name": project_dir.name,
            "path": self._rel(project_dir),
            "children": sub,
        }
        # Read before the six-module branch below narrows `children`.
        _mark_obsolete(node, _obsolete_note(sub) or series_note)
        # `is_drama` is the UI's only way to know where a drama root sits — a flat
        # drama is 2 segments, a series member 3. Nothing downstream may re-derive
        # that from path depth.
        if drama:
            node["is_drama"] = True
            library = {
                "type": "file", "name": "asset_library", "display_name": "1_资产库",
                "path": f"{node['path']}/stages/continuity/library", "lifetime": "persistent",
                "navigation_href": "/asset-library?" + urlencode({"drama": node["path"].removeprefix("ai_videos/")}),
            }
            node["children"] = [library, *sub]
            # World rules are a production document, not an alternate asset directory.
            world = self._world_rules(project_dir)
            if world:
                research = next((c for c in sub if c["name"] == "0_research"), None)
                if not research:
                    research = {"type": "directory", "name": "0_research", "children": [],
                                "path": f"{node['path']}/stages/research"}
                    sub.insert(0, research)
                    node["children"].insert(0, research)
                research.setdefault("children", []).insert(0, world)
        config = self._workflow_options(project_dir, node)
        if node.get("workflow"):
            node["children"] = [dict(child, display_name="0_research", lifetime="persistent")
                                for child in sub if child["name"] == "0_research"]
            node["children"].append(library)
            if not node.get("obsolete") and self._has_capture(project_dir, config):
                node["children"].insert(0, {
                    "type": "file", "name": CAPTURE_KEY, "display_name": "游戏素材库",
                    "path": f"{node['path']}/stages/{CAPTURE_KEY}",
                    "navigation_href": CAPTURE_ROUTE + "?" + urlencode({"drama": node["path"]}),
                })
            episodes_root = project_dir / "episodes"
            episodes = sorted((p for p in self._folders(episodes_root) if re.fullmatch(r"ep\d{2,}", p.name)),
                              key=lambda p: _natural(p.name))
            node["children"].append({
                "type": "directory", "name": "storyboards", "display_name": "故事板（按集）",
                "path": f"{node['path']}/stages/storyboards",
                "children": [{"type": "file", "name": episode.name, "display_name": f"EP{int(episode.name[2:])}",
                              "path": f"{node['path']}/episodes/{episode.name}/storyboard",
                              "navigation_href": self._workflow_url(node["path"], episode.name, "filming")}
                             for episode in episodes],
            })
            scene_lists = {ep: self._registered_scenes(ep) for ep in episodes}
            for module in MODULES:
                outputs = []
                for episode in episodes:
                    output = {"type": "workflow", "name": episode.name,
                              "display_name": f"EP{int(episode.name[2:])}",
                              "path": f"{node['path']}/episodes/{episode.name}/{module}",
                              "drama_path": node["path"], "workflow_module": module,
                              "workflow_episode": episode.name}
                    if module != "story" and scene_lists[episode]:
                        output["type"] = "directory"
                        output["navigation_href"] = self._workflow_url(node["path"], episode.name, module)
                        output["children"] = self._workflow_scenes(
                            node["path"], episode.name, module, scene_lists[episode])
                    # Episode-level decision record (follow-up 225): why these scenes / sequences, which guideline.
                    decision = episode / "decisions" / f"{module}.md"
                    if decision.is_file() and not decision.is_symlink():
                        output["type"] = "directory"
                        output["navigation_href"] = self._workflow_url(node["path"], episode.name, module)
                        output["children"] = [{"type": "file", "name": decision.name, "display_name": "决策记录（本集）",
                                               "path": self._rel(decision)}, *output.get("children", [])]
                    outputs.append(output)
                node["children"].append({
                    "type": "directory", "name": module, "display_name": MODULE_NAV_LABELS[module],
                    "path": f"{node['path']}/stages/{module}",
                    "children": outputs,
                })
            for stage in PLACEHOLDER_STAGES:
                stage_outputs = []
                for episode in episodes:
                    output = {"type": "workflow", "name": episode.name, "display_name": f"EP{int(episode.name[2:])}",
                              "path": f"{node['path']}/episodes/{episode.name}/{stage}",
                              "drama_path": node["path"], "workflow_module": stage, "workflow_episode": episode.name}
                    cut_scenes = self._edit_scenes(node["path"], episode, scene_lists[episode]) if stage == "edit" else []
                    if cut_scenes:   # 剪辑（follow-up 269）：列出已有剪辑的场次，每场分草稿剪辑 / 正片剪辑
                        output.update(type="directory", navigation_href=self._workflow_url(node["path"], episode.name, stage),
                                      children=cut_scenes)
                    stage_outputs.append(output)
                node["children"].append({
                    "type": "directory", "name": stage, "display_name": MODULE_NAV_LABELS[stage],
                    "path": f"{node['path']}/stages/{stage}",
                    "children": stage_outputs,
                })
            shop = props_dir(project_dir) / "shop_items.json"
            if shop.is_file() and not any(part.is_symlink() for part in [shop, *shop.parents]):
                node["children"].insert(2, {
                    "type": "file", "name": "shop_items", "display_name": "商店货单",
                    "path": f"{node['path']}/stages/shop_items",
                    "navigation_href": "/shop-items?" + urlencode({"drama": node["path"]}),
                })
            for key, title, route in [("base_layout", "基地布局", "/base-layout"), ("map_regions", "地图资产", "/map-regions")]:
                layout = config.get(key)
                if isinstance(layout, str) and layout.endswith(".json") and "\\" not in layout and ":" not in layout:
                    parts = layout.split("/")
                    if all(part not in {"", ".", ".."} for part in parts):
                        target = project_dir.joinpath(*parts)
                        if target.is_file() and not any(p.is_symlink() for p in [target, *target.parents]):
                            node["children"].insert(2, {
                                "type": "file", "name": key, "display_name": title,
                                "path": f"{node['path']}/stages/{key}", "navigation_href": route + "?" + urlencode({"path": self._rel(target)}),
                            })
        zh_title = _SYSTEM_FOLDER_LABELS_ZH.get(project_dir.name) or self._project_zh_title(project_dir)
        if zh_title:
            node["display_name"] = zh_title
        return node

    @staticmethod
    def _workflow_url(drama: str, episode: str, module: str, scene: str = "", shot: str = "", cut: str = "") -> str:
        params = {"drama": drama, "episode": episode, "module": module}
        if scene:
            params["scene"] = scene
        if shot:
            params["shot"] = shot
        if cut:
            params["cut"] = cut
        return "/drama?" + urlencode(params)

    @staticmethod
    def _registered_scenes(episode: Path) -> list[dict]:
        """Render only the indexed order. A broken timeline cannot hide the asset library."""
        from tools.episode_shots import scene_index

        if not (episode / "_internal/scene_assets.json").is_file():
            return []
        try:
            doc = scene_index(episode)
        except (ValueError, OSError, KeyError, TypeError, AttributeError):
            # The detail API surfaces the validation error. No inferred navigation.
            return []
        return [dict(id=sid, title=scene.title,
                     shots=[dict(id=sh.id, key=sh.productionKey) for sh in scene.shots])
                for sid, scene in doc.scenes.items()]

    def _edit_scenes(self, drama: str, episode: Path, scenes: list[dict]) -> list[dict]:
        """剪辑决定按分集主版顺序展示。"""
        located = {scene["id"]: scene["title"] for scene in scenes}
        scenes_root = episode / "scenes"
        nodes = []
        whole = []   # 集级剪辑（follow-up 278）：`{集}/edit/{阶段}/cut_v{N}.json` 把各场接起来，导航里排在各场前面
        for stage in CUT_STAGES:
            folder = episode / EDIT_DIR / stage
            versions = [int(m.group(1)) for f in folder.iterdir() if (m := re.fullmatch(CUT_FILE_PATTERN, f.name)) and f.is_file()]                 if folder.is_dir() and not folder.is_symlink() else []
            if versions:
                whole.append({"type": "directory", "name": stage,
                              "display_name": f"{'草稿剪辑' if stage == 'draft' else '正片剪辑'} · v{max(versions)}",
                              "path": f"{drama}/episodes/{episode.name}/edit/episode/{stage}",
                              "navigation_href": self._workflow_url(drama, episode.name, "edit", EPISODE_CUT, cut=stage), "children": []})
        if whole:
            nodes.append({"type": "directory", "name": EPISODE_CUT, "display_name": "整集（场与场接起来、转场）",
                          "path": f"{drama}/episodes/{episode.name}/edit/episode",
                          "navigation_href": self._workflow_url(drama, episode.name, "edit", EPISODE_CUT), "children": whole})
        post = episode / POST_DIR   # 后期试做（follow-up 290）：排在整集后面
        posts = [int(m.group(1)) for f in post.iterdir() if (m := re.fullmatch(POST_FILE_PATTERN, f.name)) and f.is_file()]             if post.is_dir() and not post.is_symlink() else []
        if posts:
            nodes.append({"type": "directory", "name": POST_CUT, "display_name": f"后期试做（声音、字幕、字卡） · v{max(posts)}",
                          "path": f"{drama}/episodes/{episode.name}/edit/post",
                          "navigation_href": self._workflow_url(drama, episode.name, "edit", POST_CUT), "children": []})
        for sid in located:
            stages = []
            for stage in CUT_STAGES:
                folder = scenes_root / sid / EDIT_DIR / stage
                versions = [int(m.group(1)) for f in folder.iterdir() if (m := re.fullmatch(CUT_FILE_PATTERN, f.name)) and f.is_file()] \
                    if folder.is_dir() and not folder.is_symlink() else []
                if versions:
                    stages.append({"type": "directory", "name": stage,
                                   "display_name": f"{'草稿剪辑' if stage == 'draft' else '正片剪辑'} · v{max(versions)}",
                                   "path": f"{drama}/episodes/{episode.name}/edit/scenes/{sid}/{stage}",
                                   "navigation_href": self._workflow_url(drama, episode.name, "edit", sid, cut=stage), "children": []})
            if stages:
                nodes.append({"type": "directory", "name": sid, "display_name": f"{sid} · {located.get(sid) or '场次'}",
                              "path": f"{drama}/episodes/{episode.name}/edit/scenes/{sid}",
                              "navigation_href": self._workflow_url(drama, episode.name, "edit", sid), "children": stages})
        return nodes

    def _workflow_scenes(self, drama: str, episode: str, module: str,
                         scenes: list[dict]) -> list[dict]:
        nodes = []
        base = f"{drama}/episodes/{episode}"
        for scene in scenes:
            path = f"{base}/{module}/scenes/{scene['id']}"
            children = []
            for shot in scene["shots"]:
                folder = self._root / base / "scenes" / scene["id"] / "shots" / shot["id"]
                node = {"type": "directory", "name": shot["id"], "display_name": shot["key"],
                        "path": f"{path}/shots/{shot['id']}",
                        "navigation_href": self._workflow_url(drama, episode, module, scene["id"], shot["key"]),
                        "children": []}
                if folder.is_dir() and not folder.is_symlink() and folder.resolve().is_relative_to((self._root / base).resolve()):
                    node.update(lazy=True, lazy_path=self._rel(folder))
                children.append(node)
            # Scene-level decision record (follow-up 225): purpose, coverage, why each shot, cited guidelines.
            decision = self._root / base / "scenes" / scene["id"] / "decisions.md"
            if module == "filming" and decision.is_file() and not decision.is_symlink():
                children.insert(0, {"type": "file", "name": decision.name, "display_name": "决策记录", "path": self._rel(decision)})
            nodes.append({"type": "directory", "name": scene["id"],
                          "display_name": f"{scene['id']} · {scene['title']}", "path": path,
                          "navigation_href": self._workflow_url(drama, episode, module, scene["id"]), "children": children})
        return nodes

    def _walk_series(self, series_dir: Path) -> dict[str, Any]:
        """A series folder (`series.json`) renders as one collapsible node whose
        children are its member dramas, plus any `_`-prefixed shared folder
        (`_series/` — the series bible and cross-episode locked assets)."""
        members: list[dict[str, Any]] = []
        shared: list[dict[str, Any]] = []
        loose = self._walk_filtered(series_dir, self._is_allowed_leaf, dirs=False)
        note = _obsolete_note(loose)
        for entry in self._folders(series_dir):
            if entry.name in self._exposed.excluded_dirs():
                continue
            if entry.name == DEV_FRAMEWORK_DIR and (entry / "README.md").is_file() and (entry / "templates").is_dir():
                shared.append(self._dev_framework_node(entry))
                continue
            node = self._project_stub(entry, note)
            if entry.name.startswith("_"):
                node.pop("is_drama", None)
                if entry.name == drama_ref.SERIES_SHARED_DIR_NAME:
                    node["display_name"] = "系列共用"
                shared.append(node)
            else:
                members.append(node)
        series: dict[str, Any] = {
            "type": "series",
            "name": series_dir.name,
            "display_name": self._series_zh_title(series_dir),
            "path": self._rel(series_dir),
            "children": shared + members + loose,
        }
        _mark_obsolete(series, note)
        return series

    def _dev_framework_node(self, framework: Path) -> dict[str, Any]:
        """Series-level new-drama development framework (xihuan follow-up 001): the framework page
        plus one entry per dev-doc folder (worked examples, and each member drama's `0_开发`)."""
        folders = sorted(p for p in (framework / "examples").glob("*") if (p / "01_主题.md").is_file())
        folders += sorted(p / DEV_DOCS_DIR for p in framework.parent.iterdir()
                          if p.is_dir() and (p / DEV_DOCS_DIR / "01_主题.md").is_file())
        children = [{"type": "directory", "name": f.name if f.name != DEV_DOCS_DIR else f.parent.name,
                     "display_name": (f"试套 · {self._h1_zh(f / '01_主题.md') or f.name}" if f.parent.name == "examples"
                                      else f"开发稿 · {self._project_zh_title(f.parent) or f.parent.name}"),
                     "path": self._rel(f), "navigation_href": DEV_PREVIEW_ROUTE + "?" + urlencode({"path": self._rel(f)}),
                     "children": []} for f in folders]
        return {"type": "directory", "name": framework.name, "display_name": "新剧开发框架", "path": self._rel(framework),
                "navigation_href": DEV_PREVIEW_ROUTE + "?" + urlencode({"path": self._rel(framework)}), "children": children}

    def _series_zh_title(self, series_dir: Path) -> str:
        try:
            data = json.loads((series_dir / drama_ref.SERIES_MARKER_NAME).read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return series_dir.name
        name = data.get("name_zh")
        return name if isinstance(name, str) and name else series_dir.name

    def _project_zh_title(self, project_dir: Path) -> str | None:
        """Chinese display title for a drama folder (pinyin / English on disk):
        the first H1 of `ai_videos/{name}/README.md`, e.g. `# 《<title>》— …`."""
        return self._h1_zh(project_dir / "README.md")

    def _h1_zh(self, md_path: Path) -> str | None:
        """Extract a Chinese display title from a markdown file's first H1.
        Priority: 《…》 → （…） → text after a middle-dot separator (· / ・) →
        the whole H1 text. None when the file is missing or has no H1.

        The （…） rule only fires when the text before the parenthesis has no
        CJK — `pinyin（中文）` means the parenthetical IS the title, but
        `热血高校（预告片）` means it is a qualifier, so it is dropped and the
        head keeps flowing through the middle-dot rule.
        """
        if not md_path.is_file():
            return None
        try:
            with md_path.open(encoding="utf-8") as fh:
                for line in fh:
                    stripped = line.strip()
                    if stripped.startswith("# "):
                        head = stripped[2:].strip()
                        m = re.search(r"《([^》]+)》", head)
                        if m:
                            return m.group(1)
                        m = re.search(r"[（(]([^）)]+)[）)]", head)
                        if m:
                            before = head[: m.start()].strip()
                            if _CJK_RE.search(before):
                                head = before
                            else:
                                return m.group(1)
                        tail = re.split(r"\s*[·・]\s*", head)[-1].strip()
                        return tail or head or None
        except OSError:
            return None
        return None

    def _sidecar_zh_label(self, directory: Path) -> str | None:
        """Chinese display label for a nested pinyin-named directory.

        Anything under `scenes/` / `background/` — key-prefixed label, see
        `_scene_dir_label` (an unkeyed pinyin folder still reads its `{pinyin}.md`
        H1 `# zhenbei_wangfu_zhengting（镇北王府正厅）` → the `（中文）` group).
        A keyed folder under `props/` / `equipment/` likewise:
        `p15_两层石木旅店` → `p15 两层石木旅店`, `e12_蓝_维里甘之拳` → `e12 蓝_维里甘之拳`.
        None when no recognizable sidecar.
        """
        tree = self._keyed_tree(directory)
        if tree is not None:
            kind, tree_root, inner = tree
            label = (self._scene_dir_label(directory, tree_root) if kind in {SCENES_DIR_NAME, BACKGROUND_DIR_NAME}
                     else self._key_label(kind, directory.name, inner))
            if label:
                return label
        return None

    def _keyed_tree(self, p: Path) -> tuple[str, Path, tuple[str, ...]] | None:
        """(`scenes` | `props` | `equipment`, that folder, the folder names
        between it and `p`) for the nearest such folder above `p`, or None
        outside all of them."""
        parts = self._rel(p).split("/")[:-1]
        for i in range(len(parts) - 1, -1, -1):
            if parts[i] in _KEYED_TREES:
                if parts[i] == SCENES_DIR_NAME and "episodes" in parts[:i]:
                    continue
                return parts[i], self._root.joinpath(*parts[: i + 1]), tuple(parts[i + 1:])
        return None

    @staticmethod
    def _key_label(kind: str, name: str, inner: tuple[str, ...]) -> str | None:
        """`{key} {rest}` for a keyed name under `props/` / `equipment/`. An
        equipment item is found by its name at any depth (`equipment/板甲/胸/e79_…`
        or `equipment/主手/e12_…`), so nesting never matters — except that nothing
        inside a tool-owned folder (`loadouts/`, `_*`, `.*`) is an item, a card or
        a view."""
        if kind == EQUIPMENT_DIR_NAME and any(map(is_equipment_tool_dir, inner)):
            return None
        return _KEY_LABELS[kind](name)

    def _scene_dir_label(self, directory: Path, scenes_root: Path) -> str | None:
        """Every scenes-tree label opens with its routing key (follow-up 173).

        A keyed name is labelled from the name itself — `bg1-1 谷心_北望修道院` —
        never from its md's H1: a subject H1 reads `广场 · Seedance 主体` and a
        view H1 is a prompt title, so the name is the only label that is always
        right. An unkeyed folder (continent / zone / legacy pinyin scene) keeps
        its `{dir}.md` H1; a zone gets its zone-level subject's key in front.
        """
        name = directory.name
        fixed = _SCENE_DIR_LABELS_ZH.get(name)
        if fixed:
            return fixed
        keyed = scene_key.label(name)
        if keyed:
            return keyed
        h1 = self._h1_zh(directory / f"{name}.md")
        if h1 is None:
            return None
        zone = self._scene_registry.zone_key(scenes_root, directory)
        return scene_key.prefixed(zone, h1) if zone else h1

    def _walk_filtered(
        self, directory: Path, leaf_predicate: Any, dirs: bool = True, depth: int | None = None,
        *, shallow: bool = False, project_root: bool = False
    ) -> list[dict[str, Any]]:
        """`dirs=False` emits only the directory's own files — used for a series
        folder, whose sub-directories are walked as drama nodes instead.

        `depth` (follow-up 280) is how many sub-folder levels to expand; a folder
        past it becomes a `lazy` stub — listed only when something visible lies
        inside, labelled as usual, with no children. None walks everything."""
        children: list[dict[str, Any]] = []
        internal: list[dict[str, Any]] = []
        excluded = self._exposed.excluded_dirs()
        # `os.scandir` rather than `Path.iterdir`: on Windows the directory
        # enumeration already carries is_dir / is_file / is_symlink, so reading
        # them off the DirEntry costs nothing, while the `Path` form issued five
        # separate `nt.stat` calls per entry — 106,926 of them (5.1s) across this
        # tree. `is_dir` is asked once here and passed down as a plain bool.
        try:
            with os.scandir(directory) as it:
                scanned = [(Path(e.path), e.name, e.is_dir(follow_symlinks=False),
                            e.is_file(follow_symlinks=False), e.is_symlink())
                           for e in it if not (e.is_file(follow_symlinks=False)
                                               and e.name.lower().endswith(asset_link.LINK_SUFFIX))]
        except OSError:
            return children
        names = {row[1] for row in scanned}
        scanned.extend((path, path.name, False, True, False)
                       for path in asset_link.links_in_directory(self._root, directory)
                       if path.name not in names)
        # 数字按数值排：p9 在 p10 前、bg2 在 bg10 前（p1–p463 / bg1–bg804 按字面排会乱成 p1, p10, p100 …）
        scanned.sort(key=lambda row: (not row[2], _natural(row[1])))
        for entry, name, is_dir, is_file, is_symlink in scanned:
            if is_symlink:
                continue
            if name in excluded:
                continue
            if is_dir and project_root and name.lower() in {"2_世界观人设", "1_资产库", "assets", "asset_library", "characters", "background", "props", "equipment", "scenes", "episodes"}:
                continue
            if is_dir and directory == self._root / "ai_videos" / "_shared" and name in {"xianxia", "xihuan"}:
                continue
            if is_dir and (not dirs or name in _HIDDEN_DIR_NAMES):
                continue
            if is_dir and depth is not None and depth <= 0:
                # Interactive expansion must never probe grandchildren, even for empty folders.
                if shallow or self._has_visible(entry, leaf_predicate):
                    stub: dict[str, Any] = {"type": "directory", "name": name, "path": self._rel(entry),
                                            "children": [], "lazy": True}
                    zh_label = self._sidecar_zh_label(entry)
                    if zh_label:
                        stub["display_name"] = zh_label
                    marker = entry / OBSOLETE_MARKER_NAME
                    if marker.is_file() and not marker.is_symlink():
                        _mark_obsolete(stub, self._rel(marker))
                    children.append(stub)
            elif is_dir:
                sub = self._walk_filtered(entry, leaf_predicate, depth=None if depth is None else depth - 1)
                if sub:
                    dir_node: dict[str, Any] = {
                        "type": "directory",
                        "name": name,
                        "path": self._rel(entry),
                        "children": sub,
                    }
                    zh_label = self._sidecar_zh_label(entry)
                    if zh_label:
                        dir_node["display_name"] = zh_label
                    _mark_obsolete(dir_node, _obsolete_note(sub))
                    children.append(dir_node)
            elif is_file:
                if asset_link.is_link_file(entry):
                    link_node = self._link_leaf(entry)
                    if link_node is not None:
                        children.append(link_node)
                        continue
                    # 失效目标保留可读记录，修正时更新所属剧索引。
                if leaf_predicate(entry):
                    leaf = self._leaf_for(entry)
                    if entry.suffix.lower() in _MACHINE_EXTENSIONS and directory.name != "_internal":
                        internal.append(leaf)
                    else:
                        children.append(leaf)
        if internal:
            children.append({"type": "directory", "name": "_internal", "display_name": "内部资料（无需阅读）",
                             "path": self._rel(directory / "_internal"), "children": internal})
        return children

    def _has_visible(self, directory: Path, leaf_predicate: Any) -> bool:
        """Whether a full walk would list this folder: something visible lies
        somewhere inside (same skips as `_walk_filtered`). Stops at the first hit."""
        if asset_link.links_in_directory(self._root, directory):
            return True
        excluded = self._exposed.excluded_dirs()
        try:
            with os.scandir(directory) as it:
                entries = list(it)
        except OSError:
            return False
        later: list[Path] = []
        for e in entries:
            if e.is_symlink() or e.name in excluded:
                continue
            if e.is_dir(follow_symlinks=False):
                if e.name not in _HIDDEN_DIR_NAMES:
                    later.append(Path(e.path))
            elif e.is_file(follow_symlinks=False):
                entry = Path(e.path)
                if not asset_link.is_link_file(entry) and leaf_predicate(entry):
                    return True
        return any(self._has_visible(sub, leaf_predicate) for sub in later)

    def _link_leaf(self, link_file: Path) -> dict[str, Any] | None:
        """An indexed link renders as its target, with the logical path
        retained in `link_at` and the target path used for media and preview."""
        link = asset_link.read(self._root, link_file)
        if link is None:
            return None
        node = self._leaf_for(self._root / link.target_rel)
        node["name"] = link.display_name
        node["is_link"] = True
        node["link_at"] = self._rel(link_file)
        if link.note:
            node["link_note"] = link.note
        return node

    def _is_allowed_leaf(self, p: Path) -> bool:
        return p.suffix.lower() in TREE_VISIBLE_EXTENSIONS

    def _leaf_for(self, f: Path) -> dict[str, Any]:
        ext = f.suffix.lower()
        if ext in _VIDEO_EXTENSIONS:
            node_type = "video"
        elif ext in _IMAGE_EXTENSIONS:
            node_type = "image"
        elif ext in _AUDIO_EXTENSIONS:
            node_type = "audio"
        elif ext in _PDF_EXTENSIONS:
            node_type = "pdf"
        elif ext in _MODEL_EXTENSIONS:
            node_type = "model"
        else:
            node_type = "file"
        node: dict[str, Any] = {"type": node_type, "name": f.name, "path": self._rel(f)}
        # Scenes / props / equipment leaves: a keyed file shows `{key} {rest}`
        # (`bg1-1 谷心.png`, `p15-1 正面.png`, `e12-1 正面.png`); in a scenes
        # tree an unkeyed folder's main sidecar `.md` mirrors its folder's
        # label. Only the label changes —
        # `name`/`path` stay as on disk, so import routing / download / open are
        # unaffected.
        tree = self._keyed_tree(f)
        if tree is not None:
            kind, tree_root, inner = tree
            if kind in {SCENES_DIR_NAME, BACKGROUND_DIR_NAME}:
                label = scene_key.label(f.name)
                if label is None and ext == ".md" and f.stem == f.parent.name:
                    label = self._scene_dir_label(f.parent, tree_root)
            else:
                label = self._key_label(kind, f.name, inner)
            if label:
                node["display_name"] = label
        return node

    def _rel(self, p: Path) -> str:
        """Path relative to the exposed root, POSIX-separated.

        Sliced off the string rather than computed with `resolve()` +
        `relative_to()`. The two are equivalent here — `ExposedTree` resolves the
        root in its constructor, and every path reaching this method was built by
        descending from that root with symlinks skipped, so there is nothing left
        for `resolve()` to normalize. They are not equivalent in cost: profiling
        the 20,573-node tree put `_rel` at 68% of the whole walk (42,034
        `nt._getfinalpathname` calls for 9.5s, plus 8.3s inside `relative_to`),
        which would otherwise slow each branch traversal on Windows.

        The resolve-based form stays as the fallback for a path that is not under
        the root, which is the only case where slicing cannot answer.
        """
        s = str(p)
        if s.startswith(self._root_prefix):
            return s[len(self._root_prefix):].replace(os.sep, "/")
        try:
            return p.resolve().relative_to(self._root).as_posix()
        except ValueError:
            return p.as_posix()
