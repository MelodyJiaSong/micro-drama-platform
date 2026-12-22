"""Check the reader-facing boundary before handing off a hotspot module."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

INTERNAL = "_internal"
TOPIC_PAGES = ("01_topic.md", "02_audience_review.md", "03_handoff.md", "04_improvements.md")


class HotspotLayout:
    def __init__(self, folder: Path, repository: Path | None = None) -> None:
        self.folder = folder.resolve()
        self.repository = (repository or Path(__file__).resolve().parent.parent).resolve()

    def resolve(self, recorded_path: str, expected_sha: str) -> Path:
        candidate = (self.repository / recorded_path).resolve()
        if not candidate.is_relative_to(self.repository):
            raise ValueError("路径超出仓库")
        if candidate.is_file() and hashlib.sha256(candidate.read_bytes()).hexdigest() == expected_sha:
            return candidate
        manifest = self.folder / INTERNAL / "relocations.json"
        records = json.loads(manifest.read_text(encoding="utf-8"))["files"] if manifest.is_file() else []
        for row in records:
            if row["old_path"] == recorded_path and row["sha256"] == expected_sha:
                target = (self.repository / row["new_path"]).resolve()
                if target.is_relative_to(self.repository) and target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() == expected_sha:
                    return target
        raise ValueError(f"找不到与记录SHA匹配的原件：{recorded_path}")

    def check(self) -> list[str]:
        scan = self.folder.name == "01_research"
        pages = ("report.md",) if scan else TOPIC_PAGES
        allowed = {*pages, INTERNAL} | (set() if scan else {"assets"})
        errors = [f"缺少读者文档：{name}" for name in pages if not (self.folder / name).is_file()]
        if not (self.folder / INTERNAL).is_dir():
            errors.append("缺少 _internal 内部资料目录")
        errors.extend(f"顶层不应出现：{p.name}" for p in self.folder.iterdir() if p.name not in allowed)
        for p in self.folder.rglob("*"):
            rel = p.relative_to(self.folder)
            if p.is_symlink():
                errors.append(f"不接受符号链接：{rel.as_posix()}")
            if p.is_file() and p.suffix.lower() in {".json", ".jsonl", ".html", ".txt", ".log"} and rel.parts[0] != INTERNAL:
                errors.append(f"机器记录应进入 _internal：{rel.as_posix()}")
        required = ("state.json", "topics.json", "metrics.json", "discoveries.jsonl", "search_log.jsonl") if scan else ("state.json", "selection.json", "claims.json", "media_ledger.json")
        errors.extend(f"缺少内部记录：{name}" for name in required if not (self.folder / INTERNAL / name).is_file())
        if not scan and not (self.folder / "assets/index.md").is_file():
            errors.append("缺少素材预览索引：assets/index.md")
        manifest = self.folder / INTERNAL / "relocations.json"
        if manifest.is_file():
            for row in json.loads(manifest.read_text(encoding="utf-8"))["files"]:
                try:
                    self.resolve(row["old_path"], row["sha256"])
                except ValueError as exc:
                    errors.append(str(exc))
        return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check"])
    parser.add_argument("folder", type=Path, help="01_research 或模块2的 tNN_<slug> 目录")
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error("目标目录不存在")
    errors = HotspotLayout(args.folder).check()
    print(json.dumps({"folder": args.folder.as_posix(), "passed": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
