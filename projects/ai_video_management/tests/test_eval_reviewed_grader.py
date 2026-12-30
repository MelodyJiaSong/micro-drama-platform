from copy import deepcopy

import pytest

from tests.test_eval_evidence import DEFINITION, setup_run
from libs.common.eval_evidence import BODY_OVERLAY_COUNT_FORMULA


def reviewed_fixture(tmp_path):
    reader, command, run, record = setup_run(tmp_path, "V01")
    workspace = reader.workspace()
    grader = {"id": "reviewed", "name": "独立验收", "kind": "manual", "rule": "", "rubric": "按规则验收，未知待审。", "threshold": 1, "weight": 1, "critical": True, "calibration": []}
    workspace["graders"].append(grader)
    workspace["datasets"][0]["cases"][1].update(grader_ids=["reviewed"], assertion="")
    from tests.test_eval_admission import register_fixture
    register_fixture(tmp_path, workspace)
    workspace = command.save(workspace)
    current = command.create("reviewed", "starter", "test", "holdout", 1, 1, workspace["revision"])
    current = command.submit(current["id"], current["revision"], [{"trial_id": "shot-json:1", "output": run["trials"][0]["output"], "error": "", "trace": "", "artifacts": [], "latency_ms": None, "cost": None}])
    evidence = command.record_evidence(current["id"], record)
    return reader, command, current, evidence


@pytest.mark.parametrize("score,status", [(0, "inconclusive"), (1, "inconclusive"), (None, "inconclusive")])
def test_reviewed_result_uses_actual_independent_judgement(tmp_path, score, status):
    reader, command, run, evidence = reviewed_fixture(tmp_path)
    if score is not None:
        run = command.review(run["id"], run["revision"], "shot-json:1", "reviewed", score, "具体原帧与规则的核对结论", "independent fixture")
    before = deepcopy(reader.run(run["id"]))
    result = command.assess_reviewed_evidence(run["id"], evidence["id"], DEFINITION)
    assert result["status"] == status
    assert result["kind"] == "reviewed_run" and result["target_rerun"] is False
    assert reader.run(run["id"]) == before
    assert len(reader.assessments(run["id"])) == 1


def test_reviewed_source_drift_is_invalid_even_if_manual_score_passes(tmp_path):
    _, command, run, evidence = reviewed_fixture(tmp_path)
    command.review(run["id"], run["revision"], "shot-json:1", "reviewed", 1, "核对通过", "fixture")
    (tmp_path / "ai_videos/edu_videos/photo.png").write_bytes(b"changed")
    assert command.assess_reviewed_evidence(run["id"], evidence["id"], DEFINITION)["status"] == "invalid"


def test_reviewed_evidence_cannot_follow_a_retry(tmp_path):
    reader, command, run, evidence = reviewed_fixture(tmp_path)
    run = command.action(run["id"], run["revision"], "retry", "shot-json:1")
    run = command.submit(run["id"], run["revision"], [{"trial_id": "shot-json:2", "output": '{"issues":[]}', "error": "", "trace": "", "artifacts": [], "latency_ms": None, "cost": None}])
    command.review(run["id"], run["revision"], "shot-json:2", "reviewed", 1, "新输出通过", "fixture")
    result = command.assess_reviewed_evidence(run["id"], evidence["id"], DEFINITION)
    assert result["status"] == "inconclusive"
    assert result["checks"][-1]["evidence"].startswith("收到 0 项")
    assert evidence["trial_id"] == "shot-json:1"
    assert reader.evidence(run["id"])[0] == evidence


def test_forged_body_overlay_count_is_invalid(tmp_path):
    _, command, run, evidence = reviewed_fixture(tmp_path)
    command.review(run["id"], run["revision"], "shot-json:1", "reviewed", 0, "正文违规", "fixture")
    forged = deepcopy(evidence)
    forged["measurements"] = [{"id": "confirmed_body_overlay_shots", "name": "违规镜头", "value": 99, "unit": "镜头", "status": "derived", "method": "计数", "formula": BODY_OVERLAY_COUNT_FORMULA, "inputs": {}, "source_ids": ["output"], "limitations": []}]
    recorded = command.record_evidence(run["id"], forged)
    definition = {**DEFINITION, "defect_code": "material_identity_overlay", "measurement_id": "confirmed_body_overlay_shots"}
    result = command.assess_reviewed_evidence(run["id"], recorded["id"], definition)
    assert result["status"] == "invalid"
    assert "计数与原始输出" in result["checks"][0]["evidence"]
