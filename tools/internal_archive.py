"""Pack agent-only file sets into one verifiable JSONL archive."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
from functools import lru_cache
from pathlib import Path

FORMAT = "internal-archive-v1"
ARCHIVE_NAME = "archive.jsonl"
LOCAL_ARCHIVE_NAME = "archive.local.jsonl"


class InternalArchive:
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
        selected = sorted(files if files is not None else [p for p in folder.rglob("*") if p.is_file()])
        if not selected:
            raise ValueError("没有可归档文件")
        rows = [{"format": FORMAT, "source": folder.as_posix(), "legacy_source": legacy_source}]
        for path in selected:
            resolved = path.resolve()
            if not resolved.is_relative_to(folder) or not resolved.is_file() or resolved == output.resolve():
                raise ValueError(f"归档输入无效：{path}")
            rows.append(cls._entry(resolved, resolved.relative_to(folder).as_posix()))
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
        return len(selected)

    @staticmethod
    @lru_cache(maxsize=64)
    def _cached_rows(archive: Path, mtime_ns: int, size: int) -> tuple[dict[str, str], ...]:
        return tuple(json.loads(line) for line in archive.read_text(encoding="utf-8").splitlines() if line.strip())

    @classmethod
    def rows(cls, archive: Path) -> tuple[dict[str, str], list[dict[str, str]]]:
        stat = archive.stat()
        rows = list(cls._cached_rows(archive, stat.st_mtime_ns, stat.st_size))
        if not rows or rows[0].get("format") != FORMAT:
            raise ValueError("不是受支持的内部归档")
        return rows[0], rows[1:]

    @classmethod
    def location(cls, path: Path) -> tuple[Path, str] | None:
        path = path.resolve()
        for parent in path.parents:
            relative = path.relative_to(parent).as_posix()
            for name in (ARCHIVE_NAME, LOCAL_ARCHIVE_NAME):
                archive = parent / name
                if archive.is_file():
                    _, rows = cls.rows(archive)
                    if any(row.get("path") == relative for row in rows):
                        return archive, relative
        return None

    @classmethod
    def read_bytes(cls, path: Path) -> bytes:
        if path.is_file():
            return path.read_bytes()
        location = cls.location(path)
        if location is None:
            raise FileNotFoundError(path)
        archive, relative = location
        _, rows = cls.rows(archive)
        row = next((row for row in rows if row.get("path") == relative), None)
        if row is None:
            raise FileNotFoundError(path)
        return cls._data(row)

    @classmethod
    def read_text(cls, path: Path, encoding: str = "utf-8") -> str:
        return cls.read_bytes(path).decode(encoding)

    @classmethod
    def exists(cls, path: Path) -> bool:
        try:
            cls.read_bytes(path)
        except (FileNotFoundError, OSError, ValueError):
            return False
        return True

    @classmethod
    def glob(cls, folder: Path, pattern: str) -> list[Path]:
        paths = {p for p in folder.glob(pattern) if p.is_file()}
        for name in (ARCHIVE_NAME, LOCAL_ARCHIVE_NAME):
            archive = folder / name
            if archive.is_file():
                _, rows = cls.rows(archive)
                paths |= {folder / row["path"] for row in rows if Path(row["path"]).match(pattern)}
        return sorted(paths)

    @classmethod
    def write_text(cls, path: Path, text: str) -> None:
        if path.is_file():
            path.write_text(text, encoding="utf-8")
            return
        location = cls.location(path)
        if location is None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            return
        archive, relative = location
        header, rows = cls.rows(archive)
        data = text.encode("utf-8")
        row = {"path": relative, "sha256": hashlib.sha256(data).hexdigest(),
               "encoding": "utf-8", "content": text}
        rows = [row if old.get("path") == relative else old for old in rows]
        if not any(old.get("path") == relative for old in rows):
            rows.append(row)
            rows.sort(key=lambda old: old["path"])
        temporary = archive.with_suffix(archive.suffix + ".tmp")
        temporary.write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in [header, *rows]), encoding="utf-8")
        temporary.replace(archive)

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
