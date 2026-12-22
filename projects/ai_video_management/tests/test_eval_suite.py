from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from apps.api.app_factory import create_app
from apps.api.container import Container
from libs.common.origin import BoundOrigin

ORIGIN = "http://127.0.0.1:8766"


@pytest.fixture(params=[False, True], ids=["api", "prod"])
def client(tmp_path: Path, request):
    (tmp_path / "ai_videos").mkdir()
    container = Container()
    container.repo_root_path.override(tmp_path)
    container.bound_origin.override(BoundOrigin("127.0.0.1", 8766))
    container.wire(packages=["apps.api.routes"])
    app = create_app(container, serve_static=request.param)
    app.state.test_root = tmp_path
    yield TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN})
    container.unwire()


def config(client: TestClient) -> dict:
    data = client.get("/api/evals").json()["workspace"]
    from tests.test_eval_admission import register_fixture
    register_fixture(client.app.state.test_root, data)
    data["targets"] = [{"id": "v1", "name": "被测系统", "version": "1", "provider": "test-runtime", "model": "test-model", "prompt": "旧 prompt", "tools": [], "parameters": {}, "notes": "测试配置，不调用模型"}]
    response = client.put("/api/evals/workspace", json=data)
    assert response.status_code == 200, response.text
    return response.json()


def run(client: TestClient, workspace: dict, **kwargs) -> dict:
    body = {"name": "测试评测", "dataset_id": "starter", "target_id": "v1", "split": "development", "repetitions": 1, "pass_threshold": 1, "workspace_revision": workspace["revision"], **kwargs}
    response = client.post("/api/evals/runs", json=body)
    assert response.status_code == 200, response.text
    return response.json()


def submit(client: TestClient, record: dict, output: str | None = "a\nb\nc\nd\ne\nf", error: str = "", **kwargs) -> dict:
    response = client.post(f"/api/evals/runs/{record['id']}/outputs", json={"revision": record["revision"], "outputs": [{"trial_id": record["trials"][0]["id"], "output": output, "error": error, **kwargs}]})
    assert response.status_code == 200, response.text
    return response.json()


def review(client: TestClient, record: dict, grader: str, score: float = 1) -> dict:
    response = client.post(f"/api/evals/runs/{record['id']}/reviews", json={"revision": record["revision"], "trial_id": record["trials"][0]["id"], "grader_id": grader, "score": score, "evidence": "核对实际原句与人物已知信息", "reviewer": "测试审稿人"})
    assert response.status_code == 200, response.text
    return response.json()


def report(client: TestClient, record: dict) -> dict:
    return client.get(f"/api/evals/runs/{record['id']}").json()["report"]


def test_read_has_examples_but_no_fabricated_runs_or_disk_writes(client, tmp_path):
    result = client.get("/api/evals").json()
    assert len(result["workspace"]["datasets"][0]["cases"]) == 2
    assert result["runs"] == [] and result["workspace"]["targets"] == []
    assert not (tmp_path / ".audit").exists()
    assert not (tmp_path / "specs").exists()


def test_full_lifecycle_requires_real_output_and_each_review(client):
    record = run(client, config(client))
    assert report(client, record)["gate"] == "inconclusive"
    record = submit(client, record, latency_ms=1234, cost=0.1, trace="实际执行轨迹")
    assert record["trials"][0]["status"] == "awaiting_review"
    assert report(client, record)["pass_rate"] is None
    record = review(client, record, "knowledge")
    assert record["status"] == "running"
    record = review(client, record, "clarity")
    result = report(client, record)
    assert record["status"] == "completed"
    assert result["gate"] == "inconclusive" and result["decided"] == 0
    assert result["latency_ms"] == 1234 and result["cost"] == 0.1


def test_error_is_separate_from_quality_failure_and_never_passes(client):
    record = submit(client, run(client, config(client)), output=None, error="请求超时")
    result = report(client, record)
    assert record["status"] == "completed"
    assert result["counts"]["error"] == 1 and result["counts"]["fail"] == 0
    assert result["gate"] == "inconclusive" and result["pass_rate"] is None
    assert result["submitted"] == 0


def test_subjective_opinions_cannot_issue_a_verdict_or_lower_the_gate(client):
    workspace = config(client)
    body = {"name": "test", "dataset_id": "starter", "target_id": "v1", "workspace_revision": workspace["revision"], "pass_threshold": 0}
    assert client.post("/api/evals/runs", json=body).status_code == 400
    record = submit(client, run(client, workspace))
    record = review(client, record, "knowledge", 0)
    record = review(client, record, "clarity")
    assert report(client, record)["gate"] == "inconclusive"
    assert report(client, record)["decided"] == 0


def test_holdout_json_checker_and_repeated_trials(client):
    record = run(client, config(client), split="holdout", repetitions=2)
    response = client.post(f"/api/evals/runs/{record['id']}/outputs", json={"revision": 1, "outputs": [{"trial_id": "shot-json:1", "output": '{"shots":[],"duration":1}'}, {"trial_id": "shot-json:2", "output": "```json\n{}\n```"}]})
    assert response.status_code == 200, response.text
    result = report(client, response.json())
    assert result["counts"]["pass"] == 1 and result["counts"]["fail"] == 1
    assert result["pass_rate"] == 0.5 and result["gate"] == "fail"


def test_batch_import_is_atomic_on_invalid_or_duplicate_item(client):
    record = run(client, config(client), split="holdout", repetitions=2)
    for outputs in ([{"trial_id": "shot-json:1", "output": "{}"}, {"trial_id": "unknown", "output": "{}"}], [{"trial_id": "shot-json:1", "output": "{}"}] * 2):
        response = client.post(f"/api/evals/runs/{record['id']}/outputs", json={"revision": 1, "outputs": outputs})
        assert response.status_code in {400, 404}
        current = client.get(f"/api/evals/runs/{record['id']}").json()["run"]
        assert all(trial["status"] == "pending_output" for trial in current["trials"])
        assert current["revision"] == 1


def test_pause_resume_retry_preserves_immutable_history(client, tmp_path):
    record = run(client, config(client), split="holdout")
    url = f"/api/evals/runs/{record['id']}"
    paused = client.post(url + "/actions", json={"revision": 1, "action": "pause"}).json()
    assert paused["status"] == "paused"
    assert client.post(url + "/outputs", json={"revision": 2, "outputs": [{"trial_id": "shot-json:1", "output": "{}"}]}).status_code == 409
    record = client.post(url + "/actions", json={"revision": 2, "action": "resume"}).json()
    record = submit(client, record, "wrong")
    failed_revision = record["revision"]
    record = client.post(url + "/actions", json={"revision": record["revision"], "action": "retry", "trial_id": "shot-json:1"}).json()
    assert record["status"] == "running" and record["trials"][1]["output"] is None
    assert record["trials"][0]["status"] == "fail"
    assert record["trials"][1]["id"] == "shot-json:2"
    history = client.get(url + "/history").json()["revisions"]
    assert next(item for item in history if item["revision"] == failed_revision)["trials"][0]["output"] == "wrong"
    from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader
    assert EvalSuiteReader(tmp_path).run(record["id"]) == record


def test_stale_writes_are_rejected_and_run_snapshots_do_not_change(client):
    workspace = config(client)
    record = run(client, workspace)
    workspace["targets"][0]["prompt"] = "新 prompt"
    assert client.put("/api/evals/workspace", json=workspace).status_code == 200
    assert client.put("/api/evals/workspace", json=workspace).status_code == 409
    assert client.get(f"/api/evals/runs/{record['id']}").json()["run"]["target"]["prompt"] == "旧 prompt"
    submit(client, record)
    assert client.post(f"/api/evals/runs/{record['id']}/outputs", json={"revision": 1, "outputs": [{"trial_id": "dialogue:1", "output": "覆盖"}]}).status_code == 409


def test_comparison_reports_regressions_and_refuses_incompatible_suites(client):
    workspace = config(client)
    good = submit(client, run(client, workspace, split="holdout"), '{"shots":[],"duration":2}')
    bad = submit(client, run(client, workspace, split="holdout"), "wrong")
    result = client.get(f"/api/evals/runs/{bad['id']}?baseline={good['id']}").json()["comparison"]
    assert result["comparable"] and result["complete"] and result["changes"][0]["kind"] == "regression"
    repeated = run(client, workspace, split="holdout", repetitions=2)
    result = client.get(f"/api/evals/runs/{repeated['id']}?baseline={good['id']}").json()["comparison"]
    assert not result["comparable"]


def test_holdout_cannot_be_copied_into_regression(client):
    workspace = config(client)
    record = submit(client, run(client, workspace, split="holdout"), "wrong answer")
    url = f"/api/evals/runs/{record['id']}/regression"
    response = client.post(url, json={"trial_id": "shot-json:1", "dataset_id": "starter", "workspace_revision": workspace["revision"]})
    assert response.status_code == 400 and "未准入" in response.text
    assert client.get("/api/evals").json()["workspace"] == workspace


def test_artifact_grader_checks_real_scoped_files_not_just_claims(client, tmp_path):
    workspace = config(client)
    grader = deepcopy(workspace["graders"][3])
    grader.update(id="artifact", kind="artifact_exists", rule="ai_videos/result.txt")
    workspace["graders"].append(grader)
    workspace["datasets"][0]["cases"][1].update(grader_ids=["artifact"], assertion="")
    from tests.test_eval_admission import register_fixture
    register_fixture(tmp_path, workspace)
    workspace = client.put("/api/evals/workspace", json=workspace).json()
    record = submit(client, run(client, workspace, split="holdout"), "完成了", artifacts=["ai_videos/result.txt"])
    assert record["trials"][0]["judgements"][0]["status"] == "fail"
    assert report(client, record)["gate"] == "inconclusive"
    (tmp_path / "ai_videos/result.txt").write_text("实际产物", encoding="utf-8")
    record = submit(client, run(client, workspace, split="holdout"), "完成了", artifacts=["ai_videos/result.txt"])
    assert record["trials"][0]["judgements"][0]["status"] == "pass"
    assert report(client, record)["gate"] == "inconclusive"
    from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader
    reader = EvalSuiteReader(tmp_path)
    assert not reader.artifact_exists("../secret.txt")
    assert not reader.artifact_exists(str(tmp_path / "ai_videos/result.txt"))


def test_reference_integrity_and_calibration_evidence(client):
    workspace = config(client)
    broken = deepcopy(workspace)
    broken["graders"] = []
    assert client.put("/api/evals/workspace", json=broken).status_code == 400
    workspace["graders"][0]["calibration"] = [{"id": "sample", "output": "bad", "expected_pass": False, "observed_score": 1, "evidence": ""}]
    assert client.put("/api/evals/workspace", json=workspace).status_code == 400
    workspace["graders"][0]["calibration"][0]["evidence"] = "真实评分与人工标签不一致"
    assert client.put("/api/evals/workspace", json=workspace).status_code == 200


def test_program_calibration_executes_real_rule_without_saving_or_calling_models(client):
    workspace = config(client)
    grader = deepcopy(workspace["graders"][0])
    grader["calibration"] = [{"id": "good", "output": "a\nb\nc\nd\ne\nf", "expected_pass": True}, {"id": "bad", "output": "一行", "expected_pass": False}]
    response = client.post("/api/evals/calibrate", json=grader)
    assert response.status_code == 200, response.text
    assert [item["observed_score"] for item in response.json()["calibration"]] == [1, 0]
    assert client.get("/api/evals").json()["workspace"]["revision"] == workspace["revision"]
    grader["kind"] = "model"
    assert client.post("/api/evals/calibrate", json=grader).status_code == 400


def test_empty_task_and_vacuous_grading_rules_are_rejected(client):
    workspace = config(client)
    broken = deepcopy(workspace)
    broken["datasets"][0]["cases"][0]["input"] = ""
    assert client.put("/api/evals/workspace", json=broken).status_code == 400
    assert client.get("/api/evals").json()["workspace"] == workspace
    workspace["graders"][0]["rule"] = "⑥"
    assert client.put("/api/evals/workspace", json=workspace).status_code == 400
    workspace["graders"][0].update(kind="contains", rule=",，\n,")
    assert client.put("/api/evals/workspace", json=workspace).status_code == 400


@pytest.mark.parametrize("patch", [{"repetitions": 0}, {"repetitions": 21}, {"pass_threshold": -1}, {"split": "invalid"}])
def test_invalid_run_parameters_rejected(client, patch):
    workspace = config(client)
    body = {"name": "评测", "dataset_id": "starter", "target_id": "v1", "workspace_revision": workspace["revision"], **patch}
    assert client.post("/api/evals/runs", json=body).status_code == 422


def test_origin_guard_and_unknown_run_ids(client):
    workspace = client.get("/api/evals").json()["workspace"]
    assert client.put("/api/evals/workspace", json=workspace, headers={"Origin": "https://foreign.example"}).status_code == 403
    assert client.get("/api/evals/runs/not-a-run").status_code == 404
    assert client.get("/api/evals/runs/not-a-run/history").status_code == 404


def test_unregistered_case_cannot_start_even_after_direct_workspace_edit(client, tmp_path):
    from libs.infrastructure.readers.case_admission__reader import SUITE
    workspace = config(client)
    workspace["datasets"][0]["cases"][0]["input"] = "替换冻结的对白任务"
    (tmp_path / SUITE / "workspace.json").write_text(json.dumps(workspace), encoding="utf8")
    response = client.post("/api/evals/runs", json={
        "name": "拒绝漂移", "dataset_id": "starter", "target_id": "v1", "split": "development",
        "repetitions": 1, "pass_threshold": 1, "workspace_revision": workspace["revision"],
    })
    assert response.status_code == 400 and "未准入" in response.text
    assert not list((tmp_path / ".audit/eval_suite/runs").glob("*/run.json"))
