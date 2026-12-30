"""审查单执行入口：不代打勾，已审指纹与隔离参数必须保留。"""
import json
from pathlib import Path

import pytest

from tools import qc_review  # 安装 tools 入口的 import path
import qc_review_run as runner


@pytest.fixture
def run(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "REPO", tmp_path)
    monkeypatch.setattr(runner.review_run, "REPO", tmp_path)
    monkeypatch.setattr(runner.review_run, "stale_files", lambda _: [])
    root = tmp_path / "reviews/r2"
    root.mkdir(parents=True)
    (root / "items").mkdir()
    (root / "reports").mkdir()
    (root / "BRIEF.md").write_text("规则", encoding="utf-8")
    (root / "items/a.md").write_text("独立审稿，不可读别人的报告", encoding="utf-8")
    data = {"version": 5, "state": "进行中", "materials": {}, "items": [{"id": "physics", "status": "pending", "slots": {
        "a": {"runner": "kimi", "status": "pending", "prompt": "items/a.md", "report": "reports/a.md"}}}]}
    (root / "checklist.json").write_text(json.dumps(data), encoding="utf-8")
    return root, data


def test_done_report_hash_required_and_skipped(run):
    root, data = run
    report = root / "reports/a.md"
    report.write_text("真实报告", encoding="utf-8")
    entry = data["items"][0]["slots"]["a"]
    entry.update(status="done", report_sha=runner.review_run.sha(report))
    (root / "checklist.json").write_text(json.dumps(data), encoding="utf-8")
    assert runner.pending(root, []) == []
    report.write_text("后来修改", encoding="utf-8")
    with pytest.raises(ValueError, match="SHA"):
        runner.pending(root, [])


def test_unbound_education_report_cannot_be_resumed_as_completed(run, monkeypatch):
    root, data = run
    data["kind"] = "edu_lines"
    entry = data["items"][0]["slots"]["a"]
    entry.update(status="done")
    (root / entry["report"]).write_text("原始记录", encoding="utf-8")
    monkeypatch.setattr(runner.review_run, "load", lambda _: data)
    with pytest.raises(ValueError, match="SHA"):
        runner.pending(root, [])
    assert "report_sha" not in entry


def test_hotspot_research_tracks_explicit_materials_without_filming(tmp_path, monkeypatch):
    monkeypatch.setattr(runner.review_run, "REPO", tmp_path)
    source = tmp_path / "research/dossier.md"
    source.parent.mkdir()
    source.write_text("first", encoding="utf-8")
    data = {"kind": "hotspot_research", "materials": {"research/dossier.md": runner.review_run.sha(source)}}
    assert runner.review_run.stale_files(data) == []
    source.write_text("changed", encoding="utf-8")
    assert runner.review_run.stale_files(data) == ["research/dossier.md"]
    source.unlink()
    assert runner.review_run.stale_files(data) == ["research/dossier.md"]


def test_stale_and_dual_review_rejected(run, monkeypatch):
    root, data = run
    monkeypatch.setattr(runner.review_run, "stale_files", lambda _: ["changed.mp4"])
    with pytest.raises(ValueError, match="材料已变"):
        runner.pending(root, [])
    monkeypatch.setattr(runner.review_run, "stale_files", lambda _: [])
    data["items"][0]["slots"]["b"] = {"runner": "codex"}
    (root / "checklist.json").write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="不是单审"):
        runner.pending(root, [])


def test_dry_run_no_dispatch_no_files(run, monkeypatch):
    root, _ = run
    before = sorted(root.rglob("*"))
    monkeypatch.setattr(runner, "invoke", lambda *a: pytest.fail("不能启动"))
    assert runner.execute(root, [], 1, 30, True, "") == 0
    assert sorted(root.rglob("*")) == before


def test_exit_zero_without_self_tick_is_failure_never_parent_tick(run, monkeypatch, tmp_path):
    root, _ = run
    calls = []
    monkeypatch.setattr(runner.review_run, "main", lambda args: calls.append(args))
    monkeypatch.setattr(runner, "invoke", lambda *a: 0)
    result = runner.run_item(root, runner.pending(root, [])[0], tmp_path / ".audit", 30)
    assert result["status"] == "failed"
    assert "未完成本人 tick" in result["error"]
    assert [a[0] for a in calls] == ["dispatch", "fail", "dispatch"]
    assert "tick" not in [a[0] for a in calls]


def test_path_escape_rejected(run):
    root, data = run
    data["items"][0]["slots"]["a"]["report"] = "../../outside.md"
    (root / "checklist.json").write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="路径越界"):
        runner.pending(root, [])


def test_prompt_mode_has_no_incompatible_auto_or_session_flags(tmp_path, monkeypatch):
    calls = []

    class Process:
        def __init__(self, command, **kwargs):
            calls.append((command, kwargs))

        def wait(self, timeout=None):
            return 0

    monkeypatch.setattr(runner.shutil, "which", lambda _: "kimi.exe")
    monkeypatch.setattr(runner.subprocess, "Popen", Process)
    (tmp_path / "prompt.md").write_text("task", encoding="utf-8")
    assert runner.invoke(tmp_path / "prompt.md", tmp_path, tmp_path / "out.log", tmp_path / "err.log", 30, "kimi") == 0
    command, kwargs = calls[0]
    assert "-p" in command and "--agent-file" in command
    assert not {"--auto", "--continue", "--session", "--yolo"}.intersection(command)
    assert kwargs["cwd"] == tmp_path


def test_batch_stops_starting_new_items_after_runtime_failure(run, monkeypatch):
    root, _ = run
    tasks = [{"id": "one"}, {"id": "two"}]
    seen = []
    monkeypatch.setattr(runner, "pending", lambda *args: tasks)

    def failed(_run, item, _audit, _timeout, _runner, _resume):
        seen.append(item["id"])
        return {"item": item["id"], "status": "failed"}

    monkeypatch.setattr(runner, "run_item", failed)
    assert runner.execute(root, [], 1, 30, False, "") == 1
    assert seen == ["one"]


def test_native_handoff_prepares_only_and_keeps_report(run, monkeypatch, tmp_path):
    root, _ = run
    report = root / "reports/a.md"
    report.write_text("旧未完成报告", encoding="utf-8")
    calls = []
    monkeypatch.setattr(runner.review_run, "main", lambda args: calls.append(args))
    monkeypatch.setattr(runner, "invoke", lambda *a: pytest.fail("原生交接不得启动CLI"))
    assert runner.execute(root, ["physics"], 1, 30, False, "", "codex", native_handoff=True) == 0
    assert [args[0] for args in calls] == ["dispatch"]
    results = list((tmp_path / ".audit").rglob("result.json"))
    assert len(results) == 1
    result = json.loads(results[0].read_text(encoding="utf-8"))
    assert result["status"] == "prepared"
    assert "fork_turns=none" in Path(result["prompt"]).read_text(encoding="utf-8")
    assert (results[0].parent / "previous_report.md").read_bytes() == report.read_bytes()
    assert "--reply-file" in result["reply_command"]


@pytest.mark.parametrize("ids,who,resume", [([], "codex", ""), (["physics"], "kimi", ""), (["physics"], "codex", "another")])
def test_native_handoff_rejects_ambiguous_or_resume_requests(run, ids, who, resume):
    root, _ = run
    with pytest.raises(ValueError, match="native-handoff"):
        runner.execute(root, ids, 1, 30, False, "", who, resume, True)


def test_review_reply_keeps_session_and_final_without_copying_command_output(tmp_path):
    log = tmp_path / "stdout.log"
    event = '{"type":"thread.started","thread_id":"own-thread"}'
    raw = event + "\n" + json.dumps({"type": "item.completed", "output": "x" * 100_000}) + "\n"
    log.write_text(raw, encoding="utf-8")
    assert runner.review_reply(log, "codex") == event + "\n"
    log.with_suffix(".final.md").write_text("审查人的最终回复", encoding="utf-8")
    reply = runner.review_reply(log, "codex")
    assert reply == event + "\n审查人的最终回复"
    assert runner.review_codex.session_from_log(reply) == "own-thread"
    assert log.read_text(encoding="utf-8") == raw
    assert runner.review_reply(log, "kimi") == raw


def test_resume_cannot_cross_item_thread_and_startup_failure_keeps_binding(run):
    root, data = run
    slot = data["items"][0]["slots"]["a"]
    slot.update(runner="codex", agents=[{"reply": '{"type":"thread.started","thread_id":"own-thread"}'},
                                         {"reply": "failed before session startup"}])
    (root / "checklist.json").write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="日志不符"):
        runner.execute(root, ["physics"], 1, 30, True, "", "codex", "other-thread")
    assert runner.execute(root, ["physics"], 1, 30, True, "", "codex", "own-thread") == 0
