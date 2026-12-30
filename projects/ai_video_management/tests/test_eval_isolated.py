"""Controller and guest boundary tests. No model calls in the test suite."""
from copy import deepcopy
from hashlib import sha256
import json

import pytest

from apps.case_admission_job import blind, isolate, isolated_run as runner


ROWS = {row["id"]: row for row in blind.load_catalog(runner.CONFIG / "admission.json")["cases"]}


def test_every_enabled_input_matches_reviewed_packet_only():
    prompts = set()
    assert runner.TARGETS["TC-0006"] == "python"
    for case, kind in runner.TARGETS.items():
        for _, raw in blind.packets(blind.REPO, ROWS[case]):
            payload = json.loads(raw)
            request = isolate.request_for(kind, payload)
            if kind == "python":
                assert request["packet"] == payload
                assert sha256(request["rule"].encode()).hexdigest() == isolate.FUNCTION
            else:
                query = json.loads(request["wire"])
                assert set(query) == {"system", "prompt", "model", "stream", "format", "keep_alive", "options", "think"}
                assert query["prompt"] == payload["text"]
                assert not query["stream"] and query["keep_alive"] == 0
                prompts.add(query["system"])
                assert case not in request["wire"]
    assert len(prompts) == 1


def test_blind_prompt_preserves_cut_timing_without_example_answers():
    rule = isolate.text_rule()
    assert "同一瞬间" in rule and "中间可用时间为零" in rule
    assert "过渡动作" in rule
    assert not any(hint in rule for hint in ("TC-0061", "旅客", "插袋", "抱胸", "裤袋"))


def test_no_visual_or_unapproved_fallback():
    with pytest.raises(blind.Blocked):
        runner.prepare("TC-0004")
    for packet in [{"image":"AAAA"}, {"text":"a", "answer":"pass"}, {"text":"a", "history":[]}]:
        with pytest.raises(blind.Blocked):
            isolate.request_for("llm", packet)


@pytest.mark.parametrize("raw", ['{}', '{"accepted":1,"evidence":"x"}',
    '{"accepted":true,"evidence":""}', '{"accepted":false,"accepted":true,"evidence":"x"}'])
def test_malformed_answer_never_becomes_a_verdict(raw):
    with pytest.raises(ValueError):
        runner.decision("llm", dict(model=isolate.MODEL, done=True, done_reason="stop", response=raw))


def fixture_receipt(request, nonce):
    env = {"network":"private", "no_new_privs":True, "capabilities":0, "python":"3.12",
           "namespaces":{key:key for key in ("user","pid","mnt","net","ipc","uts")},
           "root":"empty", "seccomp":"allowlist", "file_probe":"denied", "socket_probe":"denied"}
    reply = dict(nonce=nonce, request=sha256(blind.encode(request)).hexdigest(),
                 environment=env, raw={"accepted":True})
    reply["binding"] = sha256(blind.encode(reply)).hexdigest()
    reply["guest"] = sha256(isolate.GUEST.read_text(encoding="utf8").encode()).hexdigest()
    return reply


def test_recompute_rejects_mixed_trials_and_changed_evidence(monkeypatch, tmp_path):
    row = ROWS["TC-0006"]
    profile = blind.read_object(runner.CONFIG / "measurements.json")[row["defect"]]
    requests = {side:isolate.request_for("python", json.loads(body))
                for side,body in blind.packets(blind.REPO,row)}
    monkeypatch.setattr(runner, "AUDIT", tmp_path)
    monkeypatch.setattr(runner, "prepare", lambda case: (row,profile,requests))
    monkeypatch.setattr(isolate, "invoke", fixture_receipt)
    report = runner.run("TC-0006")
    # An always-accepting validator fails, even if the trusted sample script passes.
    assert report["assessment"]["status"] == "fail"
    assert report["assessment"]["score"] == 60
    trial = tmp_path / report["id"] / "1.receipt.json"
    original = blind.read_object(trial)
    for key in ("raw","nonce","environment","request","guest"):
        altered = deepcopy(original)
        altered[key] = "changed"
        trial.write_bytes(blind.encode(altered))
        with pytest.raises(blind.Blocked):
            runner.verify(report["id"])
    trial.write_bytes(blind.encode(original))
    (trial.parent / "2.receipt.json").write_bytes(trial.read_bytes())
    with pytest.raises(blind.Blocked):
        runner.verify(report["id"])


def test_unavailable_transport_stops_without_scoring(tmp_path, monkeypatch):
    row = ROWS["TC-0006"]
    monkeypatch.setattr(runner, "AUDIT", tmp_path)
    monkeypatch.setattr(runner, "prepare", lambda case: (row,{},{"before": {}, "after": {}}))
    def unavailable(request, nonce):
        raise blind.Blocked("no sandbox")
    monkeypatch.setattr(isolate, "invoke", unavailable)
    with pytest.raises(blind.Blocked):
        runner.run("TC-0006")
    audit = next(tmp_path.iterdir())
    assert (audit / "1.request.json").exists()
    assert (audit / "blocked.json").exists()
    assert not (audit / "assessment.json").exists()
