import json
from pathlib import Path

import pytest

from tools.internal_archive import InternalArchive, main


def test_pack_check_and_extract_preserve_text_and_bytes(tmp_path: Path):
    source = tmp_path / "source"
    (source / "nested").mkdir(parents=True)
    (source / "a.json").write_text('{"x": "中文"}', encoding="utf-8")
    binary = bytes(range(256))
    (source / "nested" / "b.bin").write_bytes(binary)
    archive = tmp_path / "archive.jsonl"

    assert InternalArchive.pack(source, archive) == 2
    assert len(archive.read_text(encoding="utf-8").splitlines()) == 3
    assert InternalArchive.check(archive) == 2

    restored = tmp_path / "restored"
    assert InternalArchive.extract(archive, restored) == 2
    assert (restored / "a.json").read_text(encoding="utf-8") == '{"x": "中文"}'
    assert (restored / "nested" / "b.bin").read_bytes() == binary


def test_extract_rejects_parent_traversal(tmp_path: Path):
    archive = tmp_path / "bad.jsonl"
    rows = [{"format": "internal-archive-v1", "source": "x"},
            {"path": "../outside", "encoding": "utf-8", "content": "bad",
             "sha256": "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a"}]
    archive.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    with pytest.raises(ValueError, match="越界"):
        InternalArchive.extract(archive, tmp_path / "restored")
    assert not (tmp_path / "outside").exists()


def test_read_glob_and_update_archived_file_without_extracting(tmp_path: Path):
    source = tmp_path / "source"
    (source / "reports").mkdir(parents=True)
    (source / "reports" / "a.md").write_text("old", encoding="utf-8")
    (source / "checklist.json").write_text("{}", encoding="utf-8")
    archive = source / "archive.jsonl"
    InternalArchive.pack(source, archive, files=[source / "reports" / "a.md"])
    (source / "reports" / "a.md").unlink()

    report = source / "reports" / "a.md"
    assert InternalArchive.exists(report)
    assert InternalArchive.read_text(report) == "old"
    assert InternalArchive.glob(source, "reports/*.md") == [report]

    InternalArchive.write_text(report, "new")
    assert InternalArchive.read_text(report) == "new"
    assert not report.exists()
    assert InternalArchive.check(archive) == 1


def test_tracked_and_local_archives_share_logical_paths(tmp_path: Path, capsys):
    source = tmp_path / "source"
    source.mkdir()
    tracked = source / "tracked.md"
    local = source / "local.md"
    tracked.write_text("tracked", encoding="utf-8")
    local.write_text("local", encoding="utf-8")
    InternalArchive.pack(source, source / "archive.jsonl", files=[tracked])
    InternalArchive.pack(source, source / "archive.local.jsonl", files=[local])
    tracked.unlink()
    local.unlink()

    assert InternalArchive.read_text(tracked) == "tracked"
    assert InternalArchive.read_text(local) == "local"
    assert InternalArchive.glob(source, "*.md") == [local, tracked]
    assert main(["list", str(source / "archive.local.jsonl")]) == 0
    assert json.loads(capsys.readouterr().out) == {"files": ["local.md"]}
    assert main(["read", str(tracked)]) == 0
    assert capsys.readouterr().out == "tracked"
