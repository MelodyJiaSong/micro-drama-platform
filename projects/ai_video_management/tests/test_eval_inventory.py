"""Image-use routing, factual scoring, detection and non-decisions."""
from copy import deepcopy
from pathlib import Path

import pytest

from libs.domain.value_objects.image_inventory__valueobject import (
    SIDES, check_reference, inventory_observations,
)
from libs.domain.value_objects.observation_grade__valueobject import assess
from libs.infrastructure.readers.case_admission__reader import PACKS, SUITE, read_object

ROOT = Path(__file__).resolve().parents[3]


def fixture(name="board-size"):
    definitions = read_object(ROOT / SUITE / "definitions.json")
    for record in read_object(ROOT / SUITE / "retired.json").values():
        definitions[record["row"]["defect"]] = record["row"]
    profile = definitions[name]["scoring"]
    ref = read_object(ROOT / PACKS / name / "reference.json")
    data = deepcopy({s: ref[s] for s in SIDES})
    for frames in data.values():
        for frame in frames:
            frame["evidence"] = frame.pop("file")
    return profile, data, ref


def grade(profile, data, ref):
    evidence, samples = inventory_observations(profile, data, ref)
    return assess(read_object(ROOT / SUITE / "scoring.json")[profile], evidence), samples


@pytest.mark.parametrize("name", ["clean-plate", "board-size", "role-ink"])
def test_score_the_observer_on_both_polarities(name):
    profile, data, ref = fixture(name)
    check_reference(profile, ref)
    result, samples = grade(profile, data, ref)
    assert result["score"] == 100 and result["status"] == "pass"
    assert not samples["before"]["accepted"] and samples["after"]["accepted"]
    assert grade(profile, data, ref) == (result, samples)


@pytest.mark.parametrize("field,value,expected", [
    ("image_kind", "realistic", 80), ("real_people", 1, 75), ("mannequins", 1, 75),
    ("image_kind", "unknown", None), ("real_people", None, None), ("mannequins", None, None),
])
def test_one_wrong_or_missing_fact(field, value, expected):
    profile, data, ref = fixture()
    data["after"][0][field] = value
    result, samples = grade(profile, data, ref)
    assert result["score"] == expected
    assert result["status"] == ("inconclusive" if expected is None else "fail")
    assert samples["after"]["accepted"] is (None if expected is None else False)


def test_correct_group_verdict_cannot_hide_an_undercount():
    profile, data, ref = fixture()
    data["before"][0]["real_people"] = 1
    result, samples = grade(profile, data, ref)
    assert not samples["before"]["accepted"] and samples["after"]["accepted"]
    assert result["score"] == 85 and result["status"] == "fail"


def test_same_total_wrong_slots_and_same_color():
    profile, data, ref = fixture()
    data["after"].reverse()
    assert grade(profile, data, ref)[1]["after"]["accepted"] is False
    profile, data, ref = fixture("role-ink")
    data["after"][0]["colors"] = ["蓝", "蓝"]
    assert grade(profile, data, ref)[1]["after"]["accepted"] is False


@pytest.mark.parametrize("change", ["boolean", "negative", "score", "frame", "use", "evidence"])
def test_malformed_inventory(change):
    profile, data, ref = fixture()
    item = data["before"][0]
    if change == "frame":
        data["after"].pop()
    elif change == "use":
        ref["use"] = "clean_plate"
    else:
        item.update({"boolean": {"real_people": True}, "negative": {"mannequins": -1},
                     "score": {"score": 100}, "evidence": {"evidence": "  "}}[change])
    with pytest.raises(ValueError):
        grade(profile, data, ref)


def test_reference_must_include_a_negative_control():
    profile, _, ref = fixture()
    ref["before"] = ref["after"]
    with pytest.raises(ValueError):
        check_reference(profile, ref)


@pytest.mark.parametrize("use,status", [("storyboard", "not_applicable"), ("unknown", "inconclusive")])
def test_scope_gate_precedes_visual_scoring(monkeypatch, capsys, use, status):
    import json
    import sys
    from apps.case_admission_job import score

    monkeypatch.setattr(score.CaseAdmission, "require", lambda *args, **kwargs: None)
    monkeypatch.setattr(sys, "argv", ["score", "TC-0020", "no-observations.json", "--image-use", use])
    score.main()
    result = json.loads(capsys.readouterr().out)
    assert result["status"] == status and result["score"] is None


def test_report_replays_raw_integer_counts_and_rejects_tampering():
    import json
    from libs.application.queries.rubric__query import RubricQuery
    from libs.infrastructure.readers.case_admission__reader import load_catalog
    from libs.infrastructure.readers.rubric__reader import RubricReader

    workspace = read_object(ROOT / SUITE / "workspace.json")
    row = next(r for r in load_catalog(ROOT / SUITE / "admission.json")["cases"] if r["id"] == "TC-0020")
    _, data, _ = fixture("clean-plate")
    trial = {"trace": json.dumps({"seal": row["seal"], "observations": data}),
             "output": json.dumps({"after": True, "before": False})}
    run = {"trials": [trial], "graders": workspace["graders"],
           "dataset": next(d for d in workspace["datasets"] if d["id"] == row["dataset"]),
           "target": next(t for t in workspace["targets"] if t["id"] == "inventory-" + row["dataset"])}
    details = {"report": {"gate": "inconclusive"}, "run": run}
    query = RubricQuery(RubricReader(ROOT))
    assert query.validation_score(details)["status"] == "pass"
    trial["output"] = json.dumps({"after": True, "before": True})
    assert query.validation_score(details)["status"] == "invalid"
