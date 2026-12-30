"""Pack agent-only file sets into one verifiable JSONL archive."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from typing import Iterator

FORMAT = "internal-archive-v1"
ARCHIVE_NAME = "archive.jsonl"
LOCAL_ARCHIVE_NAME = "archive.local.jsonl"
_WRITE_LOCK = threading.Lock()


@contextmanager
def _writer() -> Iterator[None]:
    """分片进程可能同时更新同一份归档。锁住读、改、换文件的整个过程。"""
    lock = Path(__file__).resolve().parents[1] / ".cache" / "internal_archive.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    with _WRITE_LOCK, lock.open("a+b") as stream:
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        yield  # 关闭句柄时操作系统释放文件锁


class InternalArchive:
    @staticmethod
    def tracked_files(folder: Path, only: set[Path] | None = None) -> list[Path]:
        def listed(*options: str) -> set[str]:
            data = subprocess.check_output(["git", "-C", str(folder), "ls-files", "-z", *options, "--", "."])
            return set(data.decode("utf-8").split("\0")) - {""}

        paths = listed("--cached") - listed("--cached", "--ignored", "--exclude-standard")
        for name in ("checklist.json", "roster.json"):
            control = folder / name
            if control.is_file() and json.loads(control.read_bytes()).get("state") != "已收轮":
                raise ValueError(f"审查未收轮，不能归档：{control}")
            paths.discard(name)
        selected = []
        for relative in sorted(paths):
            path = folder / relative
            if path.name in {"checklist.json", "roster.json", ARCHIVE_NAME, LOCAL_ARCHIVE_NAME}:
                raise ValueError(f"请按单个历史目录归档，不能嵌套审查单或归档：{path}")
            if path.name in {".gitignore", "request_log.md", "request_log.jsonl"}:
                continue
            if only is not None and path not in only:
                continue
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"归档来源缺失或非普通文件：{path}")
            try:
                text = path.read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                continue
            if "\0" not in text and ";base64," not in text:
                selected.append(path)
        return selected

    @staticmethod
    def _entry(path: Path, relative: str) -> dict[str, str]:
        data = path.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return {"path": relative, "sha256": hashlib.sha256(data).hexdigest(),
                    "encoding": "base64", "content": base64.b64encode(data).decode("ascii")}
        return {"path": relative, "sha256": hashlib.sha256(data).hexdigest(),
                "encoding": "utf-8", "content": text}

    @staticmethod
    def _data(entry: dict[str, str]) -> bytes:
        content = (base64.b64decode(entry["content"]) if entry["encoding"] == "base64"
                   else entry["content"].encode("utf-8"))
        if hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise ValueError(f"归档内容 SHA 不匹配：{entry['path']}")
        return content

    @classmethod
    def pack(cls, folder: Path, output: Path, files: list[Path] | None = None,
             legacy_source: str = "") -> int:
        folder = folder.resolve()
        repo = next((p for p in (folder, *folder.parents) if (p / ".git").exists()), None)
        versioned = output.name == ARCHIVE_NAME and repo is not None
        if versioned:
            if output.exists() or output.is_symlink():
                raise ValueError(f"不能覆盖已有归档：{output}")
            requested = {p.absolute() for p in files} if files is not None else None
            eligible = set(cls.tracked_files(folder, requested))
            if files is None:
                files = list(eligible)
            elif any(path.absolute() not in eligible for path in files):
                raise ValueError("提交归档只能包含已跟踪、未忽略的历史文本，不含审查单及本机审计")
        selected = sorted(files if files is not None else [p for p in folder.rglob("*") if p.is_file()])
        if not selected:
            raise ValueError("没有可归档文件")
        source = folder.relative_to(repo) if versioned else folder
        header = {"format": FORMAT, "source": source.as_posix(), "legacy_source": legacy_source}
        if output.name == ARCHIVE_NAME and output.parent.resolve() == folder / "_internal":
            header["scope"] = "owner"
        rows = [header]
        seen = set()
        for path in selected:
            resolved = path.resolve()
            if (not resolved.is_relative_to(folder) or not resolved.is_file()
                    or resolved == output.resolve() or resolved in seen):
                raise ValueError(f"归档输入无效：{path}")
            seen.add(resolved)
            rows.append(cls._entry(resolved, resolved.relative_to(folder).as_posix()))
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x" if versioned else "w", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        return len(selected)

    @staticmethod
    @lru_cache(maxsize=64)
    def _cached_index(archive: Path, inode: int, mtime_ns: int, size: int):
        rows = (json.loads(line) for line in archive.read_text(encoding="utf-8").split("\n") if line.strip())
        header = next(rows, {})
        if header.get("format") != FORMAT or header.get("scope") not in (None, "owner"):
            raise ValueError(f"不是受支持的内部归档：{archive}")
        entries = {}
        for row in rows:
            name = row["path"]
            if not name or Path(name).anchor or ".." in Path(name).parts:
                raise ValueError(f"归档路径越界：{name}")
            if name in entries:
                raise ValueError(f"归档路径重复：{name}")
            entries[name] = row
        return header, entries

    @classmethod
    def _index(cls, archive: Path) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
        stat = archive.stat()
        return cls._cached_index(archive, stat.st_ino, stat.st_mtime_ns, stat.st_size)

    @classmethod
    def rows(cls, archive: Path) -> tuple[dict[str, str], list[dict[str, str]]]:
        header, entries = cls._index(archive)
        return header, list(entries.values())

    @classmethod
    def _archives(cls, base: Path) -> Iterator[tuple[Path, dict[str, dict[str, str]]]]:
        """区分同目录的归档和以外层为路径起点、存放在 _internal 的归档。"""
        for name, owner in ((ARCHIVE_NAME, False), (LOCAL_ARCHIVE_NAME, False),
                            ("_internal/" + ARCHIVE_NAME, True)):
            archive = base / name
            if archive.is_file() and archive.resolve() == archive.absolute():
                header, entries = cls._index(archive)
                if (header.get("scope") == "owner") == owner:
                    yield archive, entries

    @classmethod
    def location(cls, path: Path, *, root: Path | None = None) -> tuple[Path, str] | None:
        path = path.resolve()
        if root is not None:
            root = root.resolve()
            if not path.is_relative_to(root):
                return None
        for parent in path.parents:
            if parent == root:
                break
            relative = path.relative_to(parent).as_posix()
            for archive, entries in cls._archives(parent):
                if relative in entries:
                    return archive, relative
        return None

    @classmethod
    def read_bytes(cls, path: Path) -> bytes:
        if path.is_file():
            return path.read_bytes()
        location = cls.location(path)
        if location is None:
            raise FileNotFoundError(path)
        return cls.read_entry(*location)

    @classmethod
    def read_entry(cls, archive: Path, relative: str) -> bytes:
        _, entries = cls._index(archive)
        row = entries.get(relative)
        if row is None:
            raise FileNotFoundError(relative)
        return cls._data(row)

    @classmethod
    def read_text(cls, path: Path, encoding: str = "utf-8") -> str:
        return cls.read_bytes(path).decode(encoding)

    @classmethod
    def exists(cls, path: Path, *, strict: bool = False) -> bool:
        """续跑检查用 strict=True，损坏的回执不能当成从未提交。"""
        try:
            cls.read_bytes(path)
        except FileNotFoundError:
            return False
        except (OSError, ValueError):
            if strict:
                raise
            return False
        return True

    @classmethod
    def files_under(cls, root: Path, directory: str) -> list[Path]:
        """Return physical and archived files below one directory of a review."""
        folder = root / directory
        paths = {p for p in folder.rglob("*") if p.is_file()}
        for _, entries in cls._archives(root):
            for name in entries:
                if Path(name).is_relative_to(directory):
                    paths.add(root / name)
        return sorted(paths)

    @classmethod
    def glob(cls, folder: Path, pattern: str) -> list[Path]:
        paths = {p for p in folder.glob(pattern) if p.is_file()}
        for base in (folder, *folder.parents):
            for _, entries in cls._archives(base):
                for name in entries:
                    path = base / name
                    if not path.is_relative_to(folder):
                        continue
                    relative = path.relative_to(folder)
                    if relative.match(pattern) and ("**" in pattern or len(relative.parts) == len(Path(pattern).parts)):
                        paths.add(path)
        return sorted(paths)

    @classmethod
    def write_text(cls, path: Path, text: str) -> None:
        location = None if path.is_file() else cls.location(path)
        if location is None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            return
        with _writer():
            cls._write_entry(*location, text)

    @classmethod
    def update_json(cls, path: Path, changes: dict, *, owner: Path | None = None) -> None:
        """更新逻辑 JSON。已集中管理的同类新记录也写入所属目录的归档。"""
        with _writer():
            location = cls.location(path) if not path.is_file() else None
            data = json.loads(cls.read_bytes(path)) if location or path.is_file() else {}
            data.update(changes)
            text = json.dumps(data, ensure_ascii=False, indent=1)
            if location:
                cls._write_entry(*location, text)
                return
            if owner is not None and not path.is_file():
                archive = owner / "_internal" / ARCHIVE_NAME
                if archive.is_file() and cls._index(archive)[0].get("scope") == "owner":
                    relative = path.resolve().relative_to(owner.resolve()).as_posix()
                    cls._write_entry(archive, relative, text, append=True)
                    return
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    @classmethod
    def _write_entry(cls, archive: Path, relative: str, text: str, *, append: bool = False) -> None:
        header, entries = cls._index(archive)
        if relative in entries:
            cls._data(entries[relative])
        elif not append:
            raise FileNotFoundError(relative)
        data = text.encode("utf-8")
        row = {"path": relative, "sha256": hashlib.sha256(data).hexdigest(),
               "encoding": "utf-8", "content": text}
        updated = {**entries, relative: row}
        rows = [header, *(updated[key] for key in sorted(updated))] if append else [header, *updated.values()]
        with tempfile.NamedTemporaryFile(dir=archive.parent, suffix=".tmp", delete=False) as tmp:
            temporary = Path(tmp.name)
        try:
            temporary.write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in rows), encoding="utf-8")
            temporary.replace(archive)
            cls._cached_index.cache_clear()
        finally:
            temporary.unlink(missing_ok=True)

    @classmethod
    def extract(cls, archive: Path, destination: Path) -> int:
        _, rows = cls.rows(archive)
        destination = destination.resolve()
        for row in rows:
            relative = Path(row["path"])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError(f"归档路径越界：{row['path']}")
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(cls._data(row))
        return len(rows)

    @classmethod
    def check(cls, archive: Path) -> int:
        _, rows = cls.rows(archive)
        for row in rows:
            cls._data(row)
        return len(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    pack = sub.add_parser("pack")
    pack.add_argument("folder", type=Path)
    pack.add_argument("output", type=Path)
    extract = sub.add_parser("extract")
    extract.add_argument("archive", type=Path)
    extract.add_argument("destination", type=Path)
    check = sub.add_parser("check")
    check.add_argument("archive", type=Path)
    list_command = sub.add_parser("list")
    list_command.add_argument("archive", type=Path)
    read = sub.add_parser("read")
    read.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    if args.command == "list":
        _, rows = InternalArchive.rows(args.archive)
        output = json.dumps({"files": [row["path"] for row in rows]}, ensure_ascii=False) + "\n"
        sys.stdout.buffer.write(output.encode("utf-8"))
        return 0
    if args.command == "read":
        sys.stdout.buffer.write(InternalArchive.read_bytes(args.path))
        return 0
    if args.command == "pack":
        count = InternalArchive.pack(args.folder, args.output)
    elif args.command == "extract":
        count = InternalArchive.extract(args.archive, args.destination)
    else:
        count = InternalArchive.check(args.archive)
    print(json.dumps({"files": count}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
