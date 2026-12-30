from pathlib import Path
import hashlib
import json

from tools.hotspot_layout import HotspotLayout, INTERNAL, TOPIC_PAGES


def touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{}", encoding="utf-8")


def test_tomorrows_topic_rejects_machine_records_in_reader_area(tmp_path: Path) -> None:
    topic = tmp_path / "2026-11-29/02_topic/t05_news"
    for name in TOPIC_PAGES:
        touch(topic / name)
    for name in ("state.json", "selection.json", "claims.json", "media_ledger.json"):
        touch(topic / INTERNAL / name)
    touch(topic / "assets/index.md")
    touch(topic / "assets/source/01_point/video.mp4")
    touch(topic / INTERNAL / "research/log.jsonl")
    assert HotspotLayout(topic).check() == []
    touch(topic / "selection.json")
    touch(topic / "assets/source/probe.json")
    errors = HotspotLayout(topic).check()
    assert any("selection.json" in error for error in errors)
    assert any("probe.json" in error for error in errors)


def test_scan_requires_report_and_hidden_observability(tmp_path: Path) -> None:
    scan = tmp_path / "2026-11-29/01_research"
    touch(scan / "report.md")
    for name in ("state.json", "topics.json", "metrics.json", "discoveries.jsonl", "search_log.jsonl"):
        touch(scan / INTERNAL / name)
    assert HotspotLayout(scan).check() == []
    (scan / "report.md").unlink()
    assert HotspotLayout(scan).check() == ["缺少读者文档：report.md"]


def test_relocation_resolves_original_review_by_both_path_and_hash(tmp_path: Path) -> None:
    topic = tmp_path / "ai_videos/edu_videos/hotspots/2026-11-29/02_topic/t05_news"
    current = topic / "assets/index.md"
    original = topic / INTERNAL / "archive/assets_index.md"
    touch(current)
    touch(original)
    original.write_text("original reviewed bytes", encoding="utf-8")
    expected = hashlib.sha256(original.read_bytes()).hexdigest()
    old_path = current.relative_to(tmp_path).as_posix()
    manifest = {"files": [{"old_path": old_path, "new_path": original.relative_to(tmp_path).as_posix(), "sha256": expected}]}
    (topic / INTERNAL / "relocations.json").write_text(json.dumps(manifest), encoding="utf-8")
    checker = HotspotLayout(topic, repository=tmp_path)
    assert checker.resolve(old_path, expected) == original
    original.write_text("changed after review", encoding="utf-8")
    try:
        checker.resolve(old_path, expected)
    except ValueError:
        pass
    else:
        raise AssertionError("A relocated but changed review input must not validate")
