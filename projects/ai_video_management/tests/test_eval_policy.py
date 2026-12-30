from copy import deepcopy
from hashlib import sha256
from itertools import product
import json

from PIL import Image
import pytest

from libs.application.queries.eval_suite__query import EvalSuiteQuery
from libs.common.eval_evidence import BODY_OVERLAY_COUNT_FORMULA
from libs.common.eval_suite import starter_workspace
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.domain.value_objects.eval_policy__valueobject import EvalPolicyValue, VERDICTS, aggregate
from tests.test_eval_evidence import setup_run, DEFINITION
from tests.test_eval_reviewed_grader import reviewed_fixture


def test_aggregate_is_order_independent_and_never_credits_an_abstention():
    for length in range(1, 6):
        for states in product(VERDICTS, repeat=length):
            result = aggregate(list(states))
            assert result == aggregate(list(reversed(states)))
            assert (result == "pass") == (set(states) == {"pass"})
            assert (result == "fail") == ("fail" in states and "invalid" not in states)
            assert (result == "not_applicable") == (set(states) == {"not_applicable"})
    assert aggregate([]) == aggregate(["unknown"]) == "invalid"


@pytest.mark.parametrize("text,expected", [
    ('{"shots":[],"duration":0}', "pass"), ('{"duration":null,"shots":[1]}', "pass"),
    ('{"shots":null,"duration":1}', "fail"), ('{"shots":[]}', "fail"),
    ('{"shots":[],"duration":NaN}', "fail"), ('{"shots":[],"duration":Infinity}', "fail"),
    ('{"shots":[],"shots":0,"duration":1}', "inconclusive"), ('[]', "fail"),
    ('{"shots":[],"duration":{"x":1,"x":1}}', "inconclusive"),
    ('[' * 3000 + ']' * 3000, "inconclusive"),
])
def test_structure_scope(text, expected):
    assert EvalPolicyValue.shape(text)[0] == expected


@pytest.mark.parametrize("mutant", ["pass", "fail", "inconclusive"])
def test_builtin_controls_disable_constant_mutants(monkeypatch, mutant):
    workspace = starter_workspace()
    policy = EvalPolicyValue(workspace["datasets"][0]["cases"][1], [workspace["graders"][3]])
    monkeypatch.setattr(EvalPolicyValue, "shape", staticmethod(lambda _: (mutant, "mutated")))
    assert policy.decide("{}")[0] == "invalid"


def test_disagreed_calibration_disables_rule():
    workspace = starter_workspace()
    policy = EvalPolicyValue(workspace["datasets"][0]["cases"][1], [workspace["graders"][3]])
    policy.graders[0]["calibration"] = [{"expected_pass": True, "output": "{}"}]
    assert policy.decide('{"duration":2,"shots":[]}')[0] == "invalid"


@pytest.mark.parametrize("fault", ["source", "evidence", "snapshot", "rule", "assessment", "policy"])
def test_reread_invalidates_drift_everywhere(tmp_path, fault, monkeypatch):
    reader, command, run, record = setup_run(tmp_path, "V01")
    rid = run["id"]
    evidence = command.record_evidence(rid, record)
    assessment = command.assess_evidence(rid, evidence["id"], DEFINITION)
    query = EvalSuiteQuery(reader)
    assert query.run(rid).payload["report"]["gate"] == "pass"
    if fault == "source":
        (tmp_path / "ai_videos/edu_videos/photo.png").write_bytes(b"changed")
    elif fault == "evidence":
        path = reader.runs_path / rid / "evidence" / (evidence["id"] + ".json")
        path.write_text("{}", encoding="utf-8")
    elif fault == "assessment":
        path = reader.runs_path / rid / "assessments" / (assessment["id"] + ".json")
        path.write_text("{", encoding="utf-8")
    elif fault == "snapshot":
        run["trials"][0]["output"] = '[]'
        (reader.runs_path / rid / "run.json").write_text(json.dumps(run), encoding="utf-8")
    elif fault == "rule":
        (tmp_path / assessment["implementation_path"]).write_bytes(b"changed")
    else:
        monkeypatch.setattr(reader, "policy_sha256", lambda: "changed")
    assert query.workspace().payload["runs"][0]["gate"] == "invalid"
    assert query.run(rid).payload["report"]["gate"] == "invalid"


def test_retry_does_not_replace_failure_or_reuse_evidence(tmp_path):
    reader, command, run, record = setup_run(tmp_path, "V01")
    rid = run["id"]
    evidence = command.record_evidence(rid, record)
    for i, text in enumerate(['{}', run["trials"][0]["output"]], start=2):
        run = command.action(rid, run["revision"], "retry", "shot-json:1")
        run = command.submit(rid, run["revision"], [dict(trial_id=f"shot-json:{i}", output=text, error="", trace="", artifacts=[], latency_ms=None, cost=None)])
    command.assess_evidence(rid, evidence["id"], DEFINITION)
    result = EvalSuiteQuery(reader).run(rid, rid).payload
    assert result["report"]["gate"] == "fail"
    assert [d["status"] for d in result["report"]["decisions"]] == ["pass", "fail", "pass"]
    assert result["report"]["pass_rate"] == 2 / 3
    assert result["report"]["first_pass_rate"] == 1
    assert result["comparison"]["comparable"] is False
    with pytest.raises(EvalSuiteError):
        command.writer.run(run)


def test_square_canvas_not_applicable(tmp_path):
    reader, command, run, record = setup_run(tmp_path, "V01")
    path = tmp_path / "ai_videos/edu_videos/canvas.png"
    with Image.open(path) as image:
        square = image.crop((0, 0, 90, 90))
    square.save(path)
    record["sources"][2]["sha256"] = sha256(path.read_bytes()).hexdigest()
    record["measurements"][0]["inputs"]["canvas_size"] = [90, 90]
    record["measurements"][0]["value"] = 400 / 8100
    evidence = command.record_evidence(run["id"], record)
    assert command.assess_evidence(run["id"], evidence["id"], DEFINITION)["status"] == "not_applicable"


@pytest.mark.parametrize("count,expected", [(0, "inconclusive"), (6, "invalid")])
def test_imported_perfect_score_never_overrides_video_evidence(tmp_path, count, expected):
    reader, command, run, old = reviewed_fixture(tmp_path)
    workspace = reader.workspace()
    case = workspace["datasets"][0]["cases"][1]
    case["grader_ids"] = ["material-label-compliance-v1"]
    workspace["graders"][-1]["id"] = case["grader_ids"][0]
    from tests.test_eval_admission import register_fixture
    register_fixture(tmp_path, workspace)
    rev = command.save(workspace)["revision"]
    run = command.create("video", "starter", "test", "holdout", 1, 1, rev)
    rid = run["id"]
    issues = [{"shot": f"V{i:02}", "observed": "label", "viewer_effect": "text", "issue_code": "material_identity_overlay", "exception_applicable": False} for i in range(1,count+1)]
    output = json.dumps({"issues": issues})
    path = tmp_path / "ai_videos/edu_videos/new.json"
    path.write_bytes(output.encode())
    run = command.submit(rid, 1, [dict(trial_id=old["trial_id"], output=output, trace="", error="", cost=None, latency_ms=None, artifacts=[])])
    command.review(rid, run["revision"], old["trial_id"], case["grader_ids"][0], 1, "accepted", "fixture")
    record = deepcopy(old)
    record["sources"] = [{"id": "output", "path": "ai_videos/edu_videos/new.json", "sha256": sha256(path.read_bytes()).hexdigest()}]
    record["observations"] = [dict(old["observations"][0], id=str(i), pointer=f"/issues/{i}", statement="label", viewer_effect="text", shots=[j["shot"]], issue_code=j["issue_code"]) for i,j in enumerate(issues)]
    definition = reader.diagnostic_rule("acceptance")
    record["measurements"] = [dict(old["measurements"][0], id=definition["measurement_id"], unit="镜头", value=count, source_ids=["output"], formula=BODY_OVERLAY_COUNT_FORMULA)]
    e = command.record_evidence(rid, record)
    assert command.assess_reviewed_evidence(rid, e["id"], definition)["status"] == expected
    assert EvalSuiteQuery(reader).run(rid).payload["report"]["gate"] == expected


def test_different_tasks_are_never_silently_combined(tmp_path):
    reader, command, _, _ = setup_run(tmp_path)
    ws = reader.workspace()
    with pytest.raises(EvalSuiteError):
        command.create("mix","starter","test","all",1,1,ws["revision"])
    run = command.create("single","starter","test","all",1,1,ws["revision"],task="structure")
    assert [t["id"] for t in run["trials"]] == ["shot-json:1"]

def test_calibration_and_runtime_use_same_assertion_and_quarantine_history(tmp_path):
    reader, command, run, _ = setup_run(tmp_path)
    workspace = reader.workspace()
    grader = workspace["graders"][3]
    grader["calibration"] = [dict(id="wrong", output='{"shots":null,"duration":1}', reference="", expected_pass=True, observed_score=None, evidence="")]
    result = command.calibrate(grader)
    assert result["calibration"][0]["observed_score"] == 0
    workspace["graders"][3] = result
    command.save(workspace)
    report = EvalSuiteQuery(reader).run(run["id"]).payload["report"]
    assert report["gate"] == "invalid"
    assert report["pass_rate"] is None


@pytest.mark.parametrize("mutation", ["input", "scope", "wrong_binding"])
def test_auto_admission_rejects_unknown_or_substituted_contract(tmp_path, mutation):
    reader, command, _, _ = setup_run(tmp_path)
    workspace = reader.workspace()
    case = workspace["datasets"][0]["cases"][1]
    if mutation == "input":
        case["input"] = "judge image quality"
    if mutation == "scope":
        case["assertion"] = "quality"
    if mutation == "wrong_binding":
        case["grader_ids"] = ["knowledge"]
    with pytest.raises(EvalSuiteError):
        command.save(workspace)
