"""检查待提交、待推送的 Git 内容，或为当前仓库安装 pre-push 检查。"""
from __future__ import annotations

import argparse
from collections.abc import Iterable, Iterator
import os
from pathlib import Path
import subprocess
import sys

LIMIT = 10 * 1024 * 1024
HOOK = b'#!/bin/sh\nexec python -X utf8 tools/git_hygiene.py --pre-push "$1"\n'
Entry = tuple[bytes, bytes, bytes]  # mode, object ID, path


class GitHygiene:
    def __init__(self, root: Path):
        self.root = root

    def git(self, *args: str, data: bytes = b"", allow_miss: bool = False) -> bytes:
        result = subprocess.run(["git", *args], cwd=self.root, input=data, stdout=subprocess.PIPE)
        if not (allow_miss and result.returncode == 1):
            result.check_returncode()
        return result.stdout

    def install(self) -> Path:
        if self.git("config", "--get", "core.hooksPath", allow_miss=True):
            raise ValueError("已有自定义 core.hooksPath，未改动现有 hooks。")
        hook = self.root / os.fsdecode(self.git("rev-parse", "--git-path", "hooks/pre-push").strip())
        hook.parent.mkdir(parents=True, exist_ok=True)
        if hook.is_symlink() or (hook.exists() and hook.read_bytes() != HOOK):
            raise ValueError(f"已有其他 pre-push，未覆盖 {hook}")
        if not hook.exists():
            with hook.open("xb") as stream:
                stream.write(HOOK)
        hook.chmod(0o755)
        return hook

    @staticmethod
    def changed_paths(raw: bytes) -> Iterator[Entry]:
        fields = raw.split(b"\0")
        for meta, path in zip(fields[0:-1:2], fields[1::2], strict=True):
            _, mode, _, oid, _ = meta.split()
            yield mode, oid, path

    def staged(self) -> Iterator[Entry]:
        return self.changed_paths(self.git("diff", "--cached", "--no-renames", "--diff-filter=AMT",
                                           "--raw", "--no-abbrev", "-z"))

    def outgoing(self, remote: str, updates: bytes) -> Iterator[Entry]:
        tips, bases = {}, set()
        new_branch = False
        for line in updates.splitlines():
            _, tip, dest, base = line.split()
            if not tip.strip(b"0"):
                continue
            tips[tip] = dest
            if base.strip(b"0"):
                bases.add(base)
            else:
                new_branch = True
        if not tips:
            return
        # 标签也可以指向单个文件或目录，git log 不会列出这两种对象。
        peeled = self.git("cat-file", "--batch-check=%(objectname) %(objecttype)",
                          data=b"".join(tip + b"^{}\n" for tip in tips))
        commits = []
        for ref, row in zip(tips.values(), peeled.splitlines(), strict=True):
            oid, kind = row.split()
            if kind == b"commit":
                commits.append(oid)
            elif kind == b"blob":
                yield b"100644", oid, ref
            elif kind == b"tree":
                for item in self.git("ls-tree", "-rz", oid.decode("ascii")).split(b"\0"):
                    if item:
                        header, path = item.split(b"\t", 1)
                        mode, _, blob = header.split()
                        yield mode, blob, path
            else:
                raise ValueError(f"无法解析待推送引用 {os.fsdecode(ref)}")
        if not commits:
            return
        if new_branch and remote in self.git("remote").decode().splitlines():
            bases.update(self.git("for-each-ref", "--format=%(objectname)", f"refs/remotes/{remote}/").splitlines())
        revisions = b"\n".join([*commits, *(b"^" + base for base in bases)]) + b"\n"
        # 检查每个待推送提交，包括较早引入、随后又被删除的文件。
        yield from self.changed_paths(self.git("log", "--stdin", "--root", "--format=", "--diff-merges=first-parent",
                                               "--no-renames", "--diff-filter=AMT", "--raw", "--no-abbrev",
                                               "-z", data=revisions))

    def check(self, changes: Iterable[Entry]) -> list[str]:
        blobs: dict[bytes, bytes] = {}
        paths: set[bytes] = set()
        for mode, oid, path in changes:
            if mode != b"160000":
                blobs.setdefault(oid, path)
            paths.add(path)
        if not paths:
            return []
        errors = []
        if blobs:
            sizes = self.git("cat-file", "--batch-check=%(objectname) %(objectsize)", data=b"\n".join(blobs) + b"\n")
            for row in sizes.splitlines():
                oid, size = row.split()
                if int(size) > LIMIT:
                    errors.append(f"{int(size) / 2**20:.2f} MiB 超限（{int(size):,} 字节）  {os.fsdecode(blobs[oid])}")
        ignored = self.git("check-ignore", "--no-index", "--stdin", "-z",
                           data=b"\0".join(sorted(paths)) + b"\0", allow_miss=True)
        errors.extend(f"已被忽略  {os.fsdecode(path)}" for path in ignored.split(b"\0") if path)
        return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--install", action="store_true", help="只安装在当前仓库，不覆盖其他 hook")
    modes.add_argument("--pre-push", metavar="REMOTE", help="从 Git pre-push 标准输入读取待推送引用")
    args = parser.parse_args()
    repo = GitHygiene(Path(__file__).resolve().parents[1])
    try:
        if args.install:
            print(f"已安装 {repo.install()}")
            return 0
        changes = repo.outgoing(args.pre_push, sys.stdin.buffer.read()) if args.pre_push else repo.staged()
        errors = repo.check(changes)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        print(f"Git 检查未完成，请确认本地引用和 Git 环境。{exc}", file=sys.stderr)
        return 2
    if errors:
        print(f"发现 {len(errors)} 项不宜提交的内容（单文件上限 {LIMIT // 2**20} MiB）。"
              "请从待提交或待推送的提交中移出这些文件，保留本机原件。", file=sys.stderr)
        print("\n".join(errors[:30]), file=sys.stderr)
        return 1
    if not args.pre_push:
        print("暂存区检查通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
