"""当前会话单审与历史来源保护，真实文件派单/打勾边界。"""
import json
from pathlib import Path

import pytest

from tools import qc_review
import review_runtime as runtime
import review_run as rr
import edu_review as edu
import review_codex


@pytest.mark.parametrize("env,expected", [({"CODEX_THREAD_ID": "c"}, "codex"),
    ({"CODEX_SESSION_ID": "c"}, "codex"), ({"KIMI_CODE_SESSION_ID": "k"}, "kimi")])
def test_detects_only_current_session(env, expected):
    assert runtime.resolve("auto", env) == expected
    assert runtime.resolve("kimi", env) == "kimi"
    assert runtime.resolve("codex", env) == "codex"


@pytest.mark.parametrize("env", [{}, {"CODEX_HOME": "exists"}, {"CODEX_THREAD_ID": "c", "KIMI_CODE_SESSION_ID": "k"}])
def test_unknown_or_conflicting_session_requires_explicit_choice(env):
    with pytest.raises(ValueError, match="显式指定"):
        runtime.resolve("auto", env)


def test_resolved_roster_is_single_and_does_not_mutate_history():
    old = {"laws": {"x": {"reviewers": [{"slot": "a", "runner": "kimi"}, {"slot": "b", "runner": "codex"}]}}}
    new = runtime.single_roster(old, "codex")
    assert new["laws"]["x"]["reviewers"] == [{"slot": "a", "runner": "codex", "model": "codex"}]
    assert len(old["laws"]["x"]["reviewers"]) == 2


def test_codex_task_permission_scope_and_model_are_explicit(tmp_path, monkeypatch):
    config = tmp_path / "config.toml"
    config.write_text('model="gpt-test"\nmodel_reasoning_effort="high"\nservice_tier="priority"\nsandbox_mode="danger-full-access"\n', encoding="utf-8")
    monkeypatch.setenv("CODEX_HOME", str(tmp_path))
    monkeypatch.setattr(review_codex.shutil, "which", lambda _: str(tmp_path / "tools/ffmpeg.exe"))
    args, evidence = review_codex.task_permissions(tmp_path / "repo", tmp_path / "repo/review", tmp_path / "work", tmp_path / "audit/item")
    paths = evidence["filesystem"]
    assert paths[(tmp_path / "repo").as_posix()] == "read"
    assert paths[(tmp_path / "repo/review").as_posix()] == "write"
    assert paths[(tmp_path / "audit/item").as_posix()] == "write"
    assert paths[(tmp_path / "tools").as_posix()] == "read"
    assert ":root" not in paths and str(tmp_path.as_posix()) not in paths
    assert evidence["retained_user_options"] == {"model": "gpt-test", "model_reasoning_effort": "high", "service_tier": "priority"}
    assert "--ignore-user-config" in args and not any("danger-full-access" in x for x in args)
    assert evidence["network"] is False
    assert 'sandbox_mode="danger-full-access"' in config.read_text(encoding="utf-8")


def test_resume_source_parses_only_actual_thread_started():
    assert review_codex.session_from_log('text\n{"type":"thread.started","thread_id":"real"}\n') == "real"
    assert review_codex.session_from_log('{"resume_id":"invented"}') is None


def make_run(tmp_path):
    from tools.tests.test_review_run import make_episode
    ep = make_episode(tmp_path)
    rr.main(["new", str(ep), "--stage", "filming", "--runner", "kimi", "--no-materials"])
    return next((ep.parent.parent / "_internal" / "reviews").iterdir())


def test_switch_only_unfinished_single_slot_and_keep_completed_source(tmp_path):
    run = make_run(tmp_path)
    original = rr.load(run)
    item = original["items"][0]
    iid = item["id"]
    prompt = tmp_path / "dispatch.md"
    prompt.write_text("全新上下文审查", encoding="utf-8")
    rr.main(["dispatch", str(run), iid, "--slot", "a", "--runner", "codex", "--model", "auto", "--prompt-file", str(prompt)])
    current = next(it for it in rr.load(run)["items"] if it["id"] == iid)["slots"]["a"]
    assert current["runner"] == current["model"] == "codex"
    assert current["runtime_history"][0]["runner"] == "kimi"
    assert current["agents"][0]["runner"] == "codex"
    assert "codex 单审" in (run / current["prompt"]).read_text(encoding="utf-8")
    report = run / current["report"]
    report.write_text("## 评分表\n" + "\n".join(f"- {d['id']} 3 证据：第0秒逐格检查清楚没有问题" for d in item["rubric"]) + "\n\n结论：无问题\n", encoding="utf-8")
    rr.main(["tick", str(run), iid, "--slot", "a", "--report", str(report), "--by", f"codex/{iid}__a"])
    frozen = (run / "checklist.json").read_bytes()
    with pytest.raises(SystemExit, match="已完成"):
        rr.main(["dispatch", str(run), iid, "--slot", "a", "--runner", "kimi", "--model", "kimi", "--prompt-file", str(prompt)])
    with pytest.raises(SystemExit, match="已完成"):
        rr.main(["tick", str(run), iid, "--slot", "a", "--report", str(report), "--by", f"kimi/{iid}__a"])
    assert (run / "checklist.json").read_bytes() == frozen


def test_edu_dispatch_tick_then_check_preserves_codex_a_source(tmp_path, monkeypatch):
    monkeypatch.setattr(edu, "REPO", tmp_path)
    monkeypatch.setattr(rr, "REPO", tmp_path)
    cfg = {"models": {"a": "auto"}, "max_rounds": 3,
           "scoring": ["0：未查", "1：有问题", "2：小瑕疵", "3：无问题", "高分要证据", "单审"],
           "output": {"zh": "原报告格式", "en": "original"},
           "items": [{"id": "voice_zh", "name": "中文口播", "lang": "zh", "what": "自然度", "why": "观众听懂", "who": "母语观众", "material": "voice", "dims": [["V1", "自然度", "听得懂"]]}]}
    source = tmp_path / "line_review.json"
    source.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(edu, "LINE_REVIEW", source)
    monkeypatch.setattr(edu, "lint_hits", lambda *args: [])
    run = tmp_path / "edu/topic/_internal/reviews/lines_r1"
    for name in ("reports", "items", "materials"):
        (run / name).mkdir(parents=True)
    (run / "roster.json").write_text(json.dumps({"models": {"a": "kimi"}, "round": 1, "state": "进行中", "materials": {},
        "items": [{"id": "voice_zh", "name": "中文口播", "dims": ["V1"]}]}), encoding="utf-8")
    edu.write_checklist(run)
    prompt = tmp_path / "prompt.md"
    prompt.write_text("独立审稿", encoding="utf-8")
    rr.main(["dispatch", str(run), "voice_zh", "--slot", "a", "--runner", "codex", "--model", "codex", "--prompt-file", str(prompt)])
    report = run / "reports/voice_zh__a.md"
    report.write_text("## 评分表\n- V1 3 证据：l01口播主谓完整，指代清楚且自然\n\n结论：无问题\n", encoding="utf-8")
    assert edu.cmd_check(run) == 1  # 文件存在不能替代本人打勾
    rr.main(["tick", str(run), "voice_zh", "--slot", "a", "--report", str(report), "--by", "codex/voice_zh__a"])
    assert edu.cmd_check(run) == 0
    slot = rr.load(run)["items"][0]["slots"]["a"]
    assert (slot["runner"], slot["model"], slot["by"], slot["status"]) == ("codex", "codex", "codex/voice_zh__a", "done")
    assert slot["runtime_history"][0]["runner"] == "kimi"
    assert slot["report_sha"] == rr.sha(report)
    report.write_text("改变报告", encoding="utf-8")
    assert edu.cmd_check(run) == 1
    with pytest.raises(SystemExit, match="报告缺失或打勾后已变化"):
        edu.cmd_issues(run)
    ros = json.loads((run / "roster.json").read_text(encoding="utf-8"))
    ros["models"]["b"] = "kimi"
    (run / "roster.json").write_text(json.dumps(ros), encoding="utf-8")
    frozen = (run / "checklist.json").read_bytes()
    with pytest.raises(SystemExit, match="只读"):
        edu.cmd_check(run)
    assert (run / "checklist.json").read_bytes() == frozen
    assert edu.historical_runner("gpt-6-astra", "a") == "codex"
