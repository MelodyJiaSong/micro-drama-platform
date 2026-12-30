import hashlib
import json
from pathlib import Path
import subprocess
import sys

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
    assert InternalArchive.glob(source / "reports", "*.md") == [report]
    assert InternalArchive.glob(source, "*.md") == []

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


def test_asset_logs_keep_their_logical_paths_across_parallel_updates(tmp_path: Path):
    owner = tmp_path / "equipment"
    first = owner / "衣甲/头盔/gen_log.json"
    second = owner / "盾牌/gen_log.json"
    first.parent.mkdir(parents=True)
    original = b'{"old": 1}\r\n'
    first.write_bytes(original)
    archive = owner / "_internal/archive.jsonl"
    assert InternalArchive.pack(owner, archive, [first]) == 1
    first.unlink()
    assert InternalArchive.read_bytes(first) == original
    assert not InternalArchive.exists(owner / "_internal/衣甲/头盔/gen_log.json")
    assert InternalArchive.files_under(owner, "衣甲") == [first]
    code = (
        "from tools.internal_archive import InternalArchive\n"
        "from pathlib import Path\n"
        "import sys\n"
        "for name in sys.argv[3:]:\n"
        "    InternalArchive.update_json(Path(name), {sys.argv[1]: 1}, owner=Path(sys.argv[2]))\n"
    )
    workers = [subprocess.Popen([sys.executable, "-c", code, key, owner, first, second],
                                cwd=Path(__file__).resolve().parents[2]) for key in ("front", "side", "back")]
    assert [p.wait(timeout=60) for p in workers] == [0, 0, 0]
    expected = {"front": 1, "side": 1, "back": 1}
    assert json.loads(InternalArchive.read_bytes(first)) == {"old": 1, **expected}
    assert json.loads(InternalArchive.read_bytes(second)) == expected
    assert not first.exists() and not second.exists()
    assert InternalArchive.glob(first.parent, "*.json") == [first]
    assert InternalArchive.glob(owner, "*/gen_log.json") == [second]
    assert InternalArchive.check(archive) == 2
    with pytest.raises(ValueError):
        InternalArchive.update_json(tmp_path / "other.json", expected, owner=owner)
    assert not (tmp_path / "other.json").exists()


def test_local_archive_in_internal_does_not_claim_owner_files(tmp_path: Path):
    source = tmp_path / "_internal"
    source.mkdir()
    log = source / "gen_log.json"
    log.write_bytes(b'{"internal": 1}')
    InternalArchive.pack(source, source / "archive.jsonl", [log])
    log.unlink()
    outside = tmp_path / "gen_log.json"
    InternalArchive.update_json(outside, {"old": 1}, owner=tmp_path)
    InternalArchive.update_json(outside, {"new": 2}, owner=tmp_path)
    assert json.loads(outside.read_bytes()) == {"old": 1, "new": 2}
    assert json.loads(InternalArchive.read_bytes(log)) == {"internal": 1}


def test_invalid_archived_record_cannot_be_silently_replaced(tmp_path: Path):
    log = tmp_path / "gen_log.json"
    log.write_bytes(b'{"old": 1}')
    archive = tmp_path / "archive.jsonl"
    InternalArchive.pack(tmp_path, archive, [log])
    log.unlink()
    corrupt = archive.read_bytes().replace(b"old", b"bad")
    archive.write_bytes(corrupt)
    assert not InternalArchive.exists(log)
    with pytest.raises(ValueError, match="SHA"):
        InternalArchive.exists(log, strict=True)
    with pytest.raises(ValueError, match="SHA"):
        InternalArchive.update_json(log, {"new": 2})
    assert not log.exists() and archive.read_bytes() == corrupt
    archive.write_bytes(corrupt + corrupt.splitlines(keepends=True)[1])
    with pytest.raises(ValueError, match="重复"):
        InternalArchive.check(archive)


def test_resume_finds_completed_and_pending_jobs_together(tmp_path: Path):
    cache = tmp_path / "speech"
    complete = cache / "01_el"
    pending = cache / "02_el"
    complete.mkdir(parents=True)
    pending.mkdir()
    ticket = complete / "ticket.json"
    status = complete / "status.json"
    result = complete / "result.json"
    for path in [ticket, status, result, pending / "ticket.json", pending / "status.json"]:
        path.write_bytes(b'{"id": 1}')
    archive = tmp_path / "archive.jsonl"
    InternalArchive.pack(tmp_path, archive, [ticket, status, result])
    for path in [ticket, status, result]:
        path.unlink()
    assert InternalArchive.glob(cache, "*/ticket.json") == [ticket, pending / "ticket.json"]
    assert InternalArchive.glob(cache, "*_el/status.json") == [status, pending / "status.json"]
    assert InternalArchive.exists(result, strict=True)
    assert not InternalArchive.exists(pending / "result.json", strict=True)
    InternalArchive.write_text(status, '{"id": 1, "state": "completed"}')
    assert not status.exists()
    assert json.loads(InternalArchive.read_bytes(status))["state"] == "completed"
    assert InternalArchive.check(archive) == 3


def test_default_git_archive_only_includes_tracked_text_from_closed_round(tmp_path: Path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / ".gitignore").write_text("*.tmp\n", encoding="utf-8")
    run = tmp_path / "reviews/r1"
    run.mkdir(parents=True)
    (run / "checklist.json").write_text('{"state":"已完成"}', encoding="utf-8")
    (run / "roster.json").write_text('{"state":"已收轮"}', encoding="utf-8")
    (run / "request_log.md").write_text("审计", encoding="utf-8")
    (run / "local.tmp").write_text("旧缓存", encoding="utf-8")
    (run / "demo.bin").write_bytes(b"\x00bytes")
    (run / "evidence.png").write_bytes(b"\xff\xd8")
    (run / "cover.svg").write_text("data:image/png;base64,AAAA", encoding="utf-8")
    (run / "report.md").write_text("中文\u2028第二行", encoding="utf-8")
    subprocess.run(["git", "add", "-f", "."], cwd=tmp_path, check=True)
    (run / "local.json").write_text("{}", encoding="utf-8")
    archive = run / "archive.jsonl"
    with pytest.raises(ValueError, match="未收轮"):
        InternalArchive.pack(run, archive)
    with pytest.raises(ValueError, match="未收轮"):
        InternalArchive.pack(run, archive, files=[run / "report.md"])
    assert not archive.exists()
    (run / "checklist.json").write_text('{"state":"已收轮"}', encoding="utf-8")
    for forbidden in ("checklist.json", "roster.json", "demo.bin", "local.tmp", "request_log.md", "local.json"):
        with pytest.raises(ValueError, match="已跟踪"):
            InternalArchive.pack(run, archive, files=[run / forbidden])
    with pytest.raises(ValueError, match="归档输入无效"):
        InternalArchive.pack(run, archive, files=[run / "report.md"] * 2)
    assert not archive.exists()
    assert InternalArchive.pack(run, archive) == 1
    assert InternalArchive.check(archive) == 1
    assert InternalArchive.rows(archive)[1][0]["path"] == "report.md"
    with pytest.raises(ValueError, match="覆盖"):
        InternalArchive.pack(run, archive)


def test_closed_edu_review_preserves_fingerprints_scores_and_results(tmp_path: Path, monkeypatch):
    from tools import edu_review as edu

    topic = tmp_path / "topic"
    run = topic / "_internal/reviews/lines_r1"
    report = run / "reports/voice_zh__a.md"
    material = run / "materials/voice_zh.md"
    image = run / "materials/screens/a.png"
    for path in (report, material, image):
        path.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("## 评分表\n- V1 3 证据：l01口播主谓完整，指代清楚且自然\n\n结论：无问题\n", encoding="utf-8")
    material.write_text("第一句", encoding="utf-8")
    image.write_bytes(b"\xff\x00")
    config = tmp_path / "line_review.json"
    item = {"id": "voice_zh", "name": "中文口播", "what": "自然度", "why": "听懂", "dims": [["V1", "自然度", "听得懂"]]}
    config.write_text(json.dumps({"models": {"a": "codex"}, "max_rounds": 3, "items": [item],
                                  "scoring": ["0：未查", "1：有问题", "2：小瑕疵", "3：无问题", "高分要证据"]}), encoding="utf-8")
    monkeypatch.setattr(edu, "REPO", tmp_path)
    monkeypatch.setattr(edu, "LINE_REVIEW", config)
    fingerprint = edu.material_fingerprint(run, topic)
    slot = {"model": "codex", "by": "codex/voice_zh__a", "status": "done",
            "report_sha": hashlib.sha256(report.read_bytes()).hexdigest()}
    roster = {"models": {"a": "codex"}, "state": "已收轮", "round": 1, "materials": fingerprint,
              "items": [{"id": item["id"], "dims": ["V1"], "runtime_slots": {"a": slot}}]}
    (run / "roster.json").write_text(json.dumps(roster), encoding="utf-8")
    issues = {"items": [{"item": item["id"], "name": item["name"], "final": {"V1": 3}}], "issues": []}
    (run / "issues.json").write_text(json.dumps(issues), encoding="utf-8")
    (run / "previous.md").write_text("上轮修改", encoding="utf-8")
    result = run / "结果.md"
    result.write_text("已收轮", encoding="utf-8")
    assert edu.cmd_check(run) == 0
    original = (run / "checklist.json").read_bytes()
    files = [material, report, run / "issues.json", run / "previous.md", result]
    archive = run / "archive.jsonl"
    InternalArchive.pack(run, archive, files)
    for path in files:
        path.unlink()
    assert edu.material_fingerprint(run, topic) == fingerprint
    assert edu.cmd_check(run) == 0
    assert (run / "checklist.json").read_bytes() == original
    edu.cmd_conclude(run, "原位回写")
    assert "原位回写" in InternalArchive.read_text(result)
    assert not any(path.exists() for path in files)
    InternalArchive.write_text(report, "签署后修改")
    assert edu.cmd_check(run) == 1
