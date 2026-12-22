"""Cross-episode asset shortcuts stored in one index per drama/series.

The logical link path still looks like ``path/to/asset.png.link.json``, but its
``{target, note}`` record lives in ``ai_videos/{name}/_internal/asset_links.json``.
The tree reader projects each record back into that logical folder, with the
real target as its media path. Legacy sidecar files remain readable.
"""
from __future__ import annotations

import json
import os
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path, PurePosixPath
from typing import Any

LINK_SUFFIX: str = ".link.json"
AI_VIDEOS_DIR_NAME: str = "ai_videos"
INDEX_NAME: str = "asset_links.json"


@dataclass(frozen=True)
class AssetLink:
    """A resolved shortcut. `target_rel` is repo-relative and known to exist."""
    target_rel: str
    display_name: str
    note: str | None


def is_link_file(path: Path) -> bool:
    return path.name.endswith(LINK_SUFFIX)


@lru_cache(maxsize=8)
def _resolved_root(root: Path) -> Path:
    return root.resolve(strict=False)


def _relative(root: Path, path: Path) -> str | None:
    resolved_root = _resolved_root(root)
    prefix = str(resolved_root).rstrip(os.sep) + os.sep
    native = str(path)
    if native.startswith(prefix):
        return native[len(prefix):].replace(os.sep, "/")
    try:
        return path.relative_to(resolved_root).as_posix()
    except ValueError:
        try:
            return path.resolve(strict=False).relative_to(resolved_root).as_posix()
        except ValueError:
            return None


def _index_file(root: Path, path: Path) -> Path | None:
    rel = _relative(root, path)
    parts = PurePosixPath(rel).parts if rel else ()
    if len(parts) < 3 or parts[0] != AI_VIDEOS_DIR_NAME or parts[1].startswith("_"):
        return None
    return _resolved_root(root) / parts[0] / parts[1] / "_internal" / INDEX_NAME


@lru_cache(maxsize=8)
def _cached_index(index_file: Path, mtime_ns: int, size: int) -> dict[str, dict[str, Any]]:
    try:
        data = json.loads(index_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return {}
    links = data.get("links") if isinstance(data, dict) else None
    if not isinstance(links, dict):
        return {}
    return {key: value for key, value in links.items() if isinstance(key, str) and isinstance(value, dict)}


def _index(root: Path, path: Path) -> dict[str, dict[str, Any]]:
    index_file = _index_file(root, path)
    if index_file is None:
        return {}
    try:
        stat = index_file.stat()
    except OSError:
        return {}
    return _cached_index(index_file, stat.st_mtime_ns, stat.st_size)


@lru_cache(maxsize=8)
def _cached_by_directory(index_file: Path, mtime_ns: int, size: int) -> dict[str, tuple[str, ...]]:
    grouped: dict[str, list[str]] = {}
    for key in _cached_index(index_file, mtime_ns, size):
        path = PurePosixPath(key)
        if ".." not in path.parts:
            grouped.setdefault(path.parent.as_posix(), []).append(key)
    return {parent: tuple(keys) for parent, keys in grouped.items()}


def _record(root: Path, link_file: Path) -> dict[str, Any] | None:
    if link_file.is_file() and not link_file.is_symlink():
        try:
            data = json.loads(link_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            return None
        return data if isinstance(data, dict) else None
    rel = _relative(root, link_file)
    return _index(root, link_file).get(rel) if rel else None


def links_in_directory(root: Path, directory: Path, include_legacy: bool = True) -> list[Path]:
    """Logical link paths directly inside one real directory, indexed or legacy."""
    rel = _relative(root, directory)
    if rel is None:
        return []
    paths = ({p for p in directory.glob(f"*{LINK_SUFFIX}") if p.is_file() and not p.is_symlink()}
             if include_legacy else set())
    index_file = _index_file(root, directory)
    if index_file is not None:
        try:
            stat = index_file.stat()
        except OSError:
            pass
        else:
            for key in _cached_by_directory(index_file, stat.st_mtime_ns, stat.st_size).get(rel, ()):
                paths.add(_resolved_root(root) / key)
    return sorted(paths)


def _write_index(index_file: Path, links: dict[str, dict[str, Any]]) -> None:
    body = {"schema_version": 1, "links": dict(sorted(links.items()))}
    index_file.parent.mkdir(parents=True, exist_ok=True)
    temporary = index_file.with_suffix(index_file.suffix + ".tmp")
    temporary.write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(index_file)


def update(root: Path, links: Mapping[Path, Mapping[str, str]], remove_under: Iterable[Path] = ()) -> None:
    """Batch-upsert links and optionally replace all indexed links below folders."""
    root = _resolved_root(root)
    desired: dict[Path, dict[str, dict[str, Any]]] = {}
    for link_file, record in links.items():
        rel = _relative(root, link_file)
        index_file = _index_file(root, link_file)
        target = record.get("target")
        if rel is None or index_file is None or not is_link_file(link_file) or not isinstance(target, str) or not target:
            raise ValueError(f"无效资产链接：{link_file}")
        item: dict[str, Any] = {"target": target}
        note = record.get("note")
        if isinstance(note, str) and note:
            item["note"] = note
        desired.setdefault(index_file, {})[rel] = item
    scopes: dict[Path, list[str]] = {}
    for folder in remove_under:
        rel = _relative(root, folder)
        index_file = _index_file(root, folder / ("x" + LINK_SUFFIX))
        if rel is None or index_file is None:
            raise ValueError(f"无效资产链接范围：{folder}")
        scopes.setdefault(index_file, []).append(rel.rstrip("/") + "/")

    removed: list[Path] = []
    for index_file in set(desired) | set(scopes):
        if index_file.is_file():
            data = json.loads(index_file.read_text(encoding="utf-8"))
            current = data.get("links") if isinstance(data, dict) else None
            if not isinstance(current, dict) or not all(isinstance(k, str) and isinstance(v, dict) for k, v in current.items()):
                raise ValueError(f"资产链接索引格式无效：{index_file}")
        else:
            current = {}
        prefixes = scopes.get(index_file, [])
        kept = {key: value for key, value in current.items()
                if not any(key.startswith(prefix) for prefix in prefixes)}
        removed.extend(root / key for key in current.keys() - kept.keys())
        kept.update(desired.get(index_file, {}))
        _write_index(index_file, kept)

    desired_paths = [root / rel for rels in desired.values() for rel in rels]
    for path in desired_paths:
        path.parent.mkdir(parents=True, exist_ok=True)
    for path in removed + desired_paths:
        if path.is_file() and not path.is_symlink():
            path.unlink()


def write(root: Path, link_file: Path, target: str, note: str = "") -> None:
    update(root, {link_file: {"target": target, "note": note}})


def read_source(root: Path, link_file: Path) -> tuple[bytes, Path] | None:
    """JSON bytes and their physical source, including an unreadable-target link."""
    record = _record(root, link_file)
    if record is None:
        return None
    if link_file.is_file() and not link_file.is_symlink():
        return link_file.read_bytes(), link_file
    index_file = _index_file(root, link_file)
    if index_file is None:
        return None
    return (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8"), index_file


def read(root: Path, link_file: Path) -> AssetLink | None:
    """Resolve an indexed or legacy link; broken targets and escapes return None."""
    data = _record(root, link_file)
    if data is None:
        return None
    target = data.get("target")
    if not isinstance(target, str) or not target:
        return None

    normalized = target.replace("\\", "/").strip("/")
    parts = normalized.split("/")
    if parts[0] != AI_VIDEOS_DIR_NAME or any(p in ("", ".", "..") for p in parts):
        return None

    resolved = (root / normalized).resolve(strict=False)
    root_resolved = _resolved_root(root)
    if root_resolved not in resolved.parents:
        return None
    if resolved.is_symlink() or not resolved.is_file():
        return None

    note = data.get("note")
    return AssetLink(
        target_rel=normalized,
        display_name=parts[-1],
        note=note if isinstance(note, str) and note else None,
    )
