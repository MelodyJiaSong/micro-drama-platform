from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image
import pytest

from libs.application.commands.eval_suite__command import EvalSuiteCommand
from libs.application.queries.eval_suite__query import EvalSuiteQuery
from libs.common.eval_suite import starter_workspace
from libs.common.eval_evidence import PHOTO_AREA_FORMULA
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader
from libs.infrastructure.writers.eval_suite__writer import EvalSuiteWriter

DEFINITION = {"id": "visual-mvp", "version": "1", "name": "检出", "focus_shot": "V01", "defect_code": "image_dominance_insufficient", "measurement_id": "area", "description": "检出V01目标问题；面积仅作为负例证据。"}


def setup_run(root: Path, shot: str = "V11", code: str | None = "image_dominance_insufficient"):
    folder = root / "ai_videos/edu_videos"
    folder.mkdir(parents=True)
    photo = Image.new("RGB", (20, 20), "orange")
    photo.save(folder / "photo.png")
    canvas = Image.new("RGB", (90, 160), "white")
    canvas.paste(photo, (10, 10))
    canvas.save(folder / "canvas.png")
    output = {"shots": [], "duration": 1, "verdict": "fail", "issues": [{"shot": shot, "observed": "照片偏小", "viewer_effect": "看不清", "issue_code": code}]}
    text = json.dumps(output, ensure_ascii=False)
    (folder / "response.json").write_text(text, encoding="utf-8")
    reader = EvalSuiteReader(root)
    command = EvalSuiteCommand(reader, EvalSuiteWriter(root))
    workspace = starter_workspace()
    from tests.test_eval_admission import register_fixture
    register_fixture(root, workspace)
    workspace["targets"] = [{"id": "test", "name": "test", "version": "1", "provider": "fixture", "model": "none", "prompt": "fixture", "tools": [], "parameters": {}, "notes": "不调用模型"}]
    workspace = command.save(workspace)
    run = command.create("test", "starter", "test", "holdout", 1, 1, workspace["revision"])
    run = command.submit(run["id"], run["revision"], [{"trial_id": "shot-json:1", "output": text, "error": "", "trace": "", "artifacts": [], "latency_ms": None, "cost": None}])
    sources = [{"id": key, "path": f"ai_videos/edu_videos/{name}", "sha256": sha256((folder / name).read_bytes()).hexdigest()} for key, name in [("output", "response.json"), ("photo", "photo.png"), ("canvas", "canvas.png")]]
    record = {"trial_id": "shot-json:1", "output_source_id": "output", "capture_mode": "retrospective", "sources": sources, "notes": ["测试"],
              "observations": [{"id": "o1", "shots": [shot], "statement": "照片偏小", "viewer_effect": "看不清", "issue_code": code, "source_id": "output", "pointer": "/issues/0", "observer": "fixture", "observed_at": None}],
              "measurements": [{"id": "area", "name": "照片面积", "value": 400 / 14400, "unit": "fraction", "status": "derived", "method": "像素复核", "formula": PHOTO_AREA_FORMULA, "inputs": {"canvas_source_id": "canvas", "photo_source_id": "photo", "canvas_size": [90,160], "rect_xyxy": [10,10,30,30]}, "source_ids": ["canvas","photo"], "limitations": []}]}
    return reader, command, run, record


@pytest.mark.parametrize("shot,code", [("V11", "image_dominance_insufficient"), ("V01", "image_dominance_insufficient"), ("V01", None), ("V01", "unrelated_issue")])
def test_frozen_scope_and_unknown_semantics(tmp_path, shot, code):
    reader, command, run, record = setup_run(tmp_path, shot, code)
    before = deepcopy(run)
    evidence = command.record_evidence(run["id"], record)
    assessment = command.assess_evidence(run["id"], evidence["id"], DEFINITION)
    assert assessment["status"] == "inconclusive"
    assert reader.run(run["id"]) == before
    assert assessment["target_rerun"] is False
    implementation = tmp_path / assessment["implementation_path"]
    assert sha256(implementation.read_bytes()).hexdigest() == assessment["implementation_sha256"]
    assert reader.evidence(run["id"])[0]["recorded_at"] and evidence["observations"][0]["observed_at"] is None
    assert EvalSuiteQuery(reader).run(run["id"]).payload["report"]["gate"] == "pass"


def test_changed_source_is_invalid_and_prior_assessment_survives(tmp_path):
    reader, command, run, record = setup_run(tmp_path, "V01")
    evidence = command.record_evidence(run["id"], record)
    first = command.assess_evidence(run["id"], evidence["id"], DEFINITION)
    (tmp_path / "ai_videos/edu_videos/photo.png").write_bytes(b"changed")
    second = command.assess_evidence(run["id"], evidence["id"], DEFINITION)
    assert first["status"] == "inconclusive" and second["status"] == "invalid"
    assert reader.assessments(run["id"])[0] == first


@pytest.mark.parametrize("mutation", ["quote", "omit", "output"])
def test_evidence_cannot_invent_omit_or_substitute_output(tmp_path, mutation):
    reader, command, run, record = setup_run(tmp_path)
    if mutation == "quote": record["observations"][0]["statement"] = "编造的原文"
    elif mutation == "omit": record["observations"] = []
    else:
        path = tmp_path / "ai_videos/edu_videos/response.json"
        path.write_text('{"issues":[]}', encoding="utf-8")
        record["sources"][0]["sha256"] = sha256(path.read_bytes()).hexdigest()
    with pytest.raises(EvalSuiteError): command.record_evidence(run["id"], record)
    assert reader.evidence(run["id"]) == []


def test_unknown_measurement_is_null_and_missing_or_wrong_measurement_does_not_pass(tmp_path):
    _, command, run, record = setup_run(tmp_path, "V01")
    record["measurements"][0].update(status="not_measured", value=None, limitations=["未测"])
    evidence = command.record_evidence(run["id"], record)
    assert command.assess_evidence(run["id"], evidence["id"], DEFINITION)["status"] == "inconclusive"
    record["measurements"][0]["value"] = 0
    with pytest.raises(EvalSuiteError): command.record_evidence(run["id"], record)


def test_forged_numeric_measurement_is_invalid(tmp_path):
    _, command, run, record = setup_run(tmp_path, "V01")
    record["measurements"][0]["value"] = .9
    evidence = command.record_evidence(run["id"], record)
    assert command.assess_evidence(run["id"], evidence["id"], DEFINITION)["status"] == "invalid"


def test_unknown_definition_option_is_rejected_instead_of_silently_ignored(tmp_path):
    _, command, run, record = setup_run(tmp_path, "V01")
    evidence = command.record_evidence(run["id"], record)
    with pytest.raises(EvalSuiteError):
        command.assess_evidence(run["id"], evidence["id"], {**DEFINITION, "pass_threshold": 0})


def test_unsupported_observation_fields_are_rejected(tmp_path):
    _, command, run, record = setup_run(tmp_path, "V01")
    record["observations"][0]["guessed_score"] = 1
    with pytest.raises(EvalSuiteError):
        command.record_evidence(run["id"], record)
