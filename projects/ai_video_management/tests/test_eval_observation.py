from copy import deepcopy
from itertools import product
from pathlib import Path

import pytest

from libs.domain.value_objects.atomic_measurement__valueobject import CATEGORIES, measure
from libs.domain.value_objects.atomic_assessment__valueobject import assess_record, replay

from libs.domain.value_objects.observation_grade__valueobject import (
    assess, count_observations, decide, observed, pair_observations, validate_policy,
)
from libs.infrastructure.readers.case_admission__reader import PACKS, SUITE, load_catalog, read_object

ROOT = Path(__file__).resolve().parents[3]
CATALOG = load_catalog(ROOT / SUITE / "admission.json")
POLICIES = read_object(ROOT / SUITE / "scoring.json")
REFERENCE = read_object(ROOT / PACKS / "jug-count" / "reference.json")


def test_all_definitions_graded_without_model_verdict():
    for row in CATALOG["cases"]:
        policy = row["policy"]
        ids = [d["id"] for d in policy["dimensions"]]
        assert len(ids) >= 2
        for level, expected in [(0, "fail"), (1, "fail"), (2, "pass"), (None, "inconclusive")]:
            facts = {d: observed(level, "测试引文") for d in ids}
            result = assess(policy, facts)
            assert result["status"] == expected
            assert result["score"] == (None if level is None else level * 50)
            facts[ids[0]]["verdict"] = "pass"
            with pytest.raises(ValueError):
                assess(policy, facts)


@pytest.mark.parametrize("change", ["single", "same", "blank", "critical", "weight", "threshold", "decision"])
def test_reject_malformed_scale(change):
    policy = deepcopy(POLICIES["count"])
    dims = policy["dimensions"]
    if change == "single":
        policy["dimensions"] = dims[:1]
    if change == "same":
        dims[0]["anchors"] = ["全部正确"] * 3
    if change == "blank":
        dims[1]["observe"] = " "
    if change == "critical":
        for dim in dims:
            dim["critical"] = False
    if change == "weight":
        dims[0]["weight"] = 10
    if change == "threshold":
        policy["threshold"] = True
    if change == "decision":
        policy["verdict"] = "pass"
    with pytest.raises(ValueError):
        validate_policy(policy)


def test_no_drift_or_inverted_result_in_pair():
    for values in product([False, True], repeat=4):
        attempts = [{"before": values[i], "after": values[i+1]} for i in (0, 2)]
        result = assess(POLICIES["pair"], pair_observations(attempts))
        assert (result["status"] == "pass") == (values == (False, True, False, True))


def test_gate_only_scores_critical_and_threshold():
    weights = {"a": 80, "b": 20}
    assert decide({"a": 80, "b": 10}, weights, {"a"}, 90)["status"] == "pass"
    assert decide({"a": 80, "b": 10}, weights, {"b"}, 90)["status"] == "fail"
    assert decide({"a": 80, "b": 10}, weights, {"a"}, 91)["status"] == "fail"
    with pytest.raises(ValueError):
        decide({"a": 80, "b": True}, weights, {"a"}, 90)


def sample(n, points):
    return {"objects": [{"name": "白釉壶", "count": n, "points": points}], "observation": "原始画面清单"}


@pytest.mark.parametrize("a,b,status,score", [
    (sample(2, [[620,415],[815,300]]), sample(1, [[620,415]]), "pass", 100),
    (sample(1, [[620,415]]), sample(1, [[620,415]]), "fail", 60),
    (sample(2, [[620,415],[815,300]]), sample(2, [[620,415],[815,300]]), "fail", 60),
    (sample(2, [[620,415],[620,415]]), sample(1, [[620,415]]), "fail", 80),
    (sample(None, []), sample(1, [[620,415]]), "inconclusive", None),
])
def test_score_the_validator_not_the_image(a, b, status, score):
    observations, _ = count_observations({"before": a, "after": b}, REFERENCE)
    result = assess(POLICIES["count"], observations)
    assert (result["status"], result["score"]) == (status, score)

@pytest.mark.parametrize("raw,status", [
    ('{"shots": [], "duration": 0}', "pass"), ('{"shots":false, "duration": 0}', "fail"),
    ('{"shots":[],"shots":[],"duration":0}', "inconclusive"), ('not json', "fail"),
])
def test_structure_is_observed_in_python(raw, status):
    record = measure("TC-0027", PROFILES["plan-shape"], {"output": raw})
    assert assess_record(record, POLICIES["structure"], {})["status"] == status


PROFILES = read_object(ROOT / SUITE / "measurements.json")
MAPPING = read_object(ROOT / SUITE / "assessment.json")


def example():
    fields = {"side": "右侧", "part": "肩或上臂",
              "visibility": "整臂像消失或截断", "last": "肩袖止于床面", "elbow": "无法定位",
              "cover": "枕或躯干", "space": "未见足够空间", "action": "补证再审",
              "control_path": "袖口经护腕连到手", "control_action": "放行"}
    return dict(source="，".join(fields.values()), observer="test", units={k: [v, v] for k, v in fields.items()})


def test_record_independent_from_policy_and_replayable():
    key = "occluded-limb"
    data = example()
    data["units"]["side"] = []
    row = next(r for r in CATALOG["cases"] if r["defect"] == key)
    rec = measure(row["id"], PROFILES[key], data)
    original = deepcopy(rec)
    assert set(rec["observations"]) == set(CATEGORIES)
    assert rec["observations"]["procedural"] == []
    assert rec["aggregations"]["absent"] == 1
    assert not any(k in rec for k in ("score", "threshold", "dimensions", "verdict"))
    result = replay(row, rec, PROFILES[key], MAPPING[key])
    policy = deepcopy(row["policy"])
    policy["threshold"] = 100
    assert result["status"] == "pass"
    assert assess_record(rec, policy, MAPPING[key])["status"] == "fail"
    policy["dimensions"][1]["weight"] += 10
    policy["dimensions"][2]["weight"] -= 10
    assert assess_record(rec, policy, MAPPING[key])["score"] != result["score"]
    assert rec == original
    rec["aggregations"]["absent"] = 0
    with pytest.raises(ValueError):
        replay(row, rec, PROFILES[key], MAPPING[key])


@pytest.mark.parametrize("value,status", [(None,"inconclusive"), ([], "fail"), (["补证再审", "补证再审"],"pass")])
def test_absent_and_unknown_are_not_interchangeable(value, status):
    data = example()
    data["units"]["action"] = value
    key = "occluded-limb"
    rec = measure("TC-0004", PROFILES[key], data)
    assert assess_record(rec, POLICIES[key], MAPPING[key])["status"] == status


@pytest.mark.parametrize("status,expected", [("insufficient_evidence","inconclusive"),
    ("contradicted","fail"), ("supported","pass")])
def test_reference_verification(status, expected):
    data = example()
    data["sources"] = {"reference": "source statement"}
    data["links"] = [{"subject_id": "U_visibility", "object_id": "reference",
                      "predicate": status, "text_span": "source statement"}]
    rec = measure("TC-0004", PROFILES["occluded-limb"], data)
    assert rec["aggregations"]["verification"][status] == 1
    assert assess_record(rec, POLICIES["occluded-limb"], MAPPING["occluded-limb"])["status"] == expected


def test_reject_scores_untraceable_units_and_missing_categories():
    for entry in ({"score": 100}, ["右侧", "原文没有"], ["右侧", ""]):
        data = example()
        data["units"]["side"] = entry
        with pytest.raises(ValueError):
            measure("TC-0004", PROFILES["occluded-limb"], data)
    data = example()
    data["score"] = 100
    with pytest.raises(ValueError):
        measure("TC-0004", PROFILES["occluded-limb"], data)
    for category in CATEGORIES:
        bad = deepcopy(PROFILES["occluded-limb"])
        bad["categories"].pop(category)
        with pytest.raises(ValueError):
            measure("TC-0004", bad, example())


def test_pair_separates_measurement_from_verdict():
    data = {"attempts": [{"before": False, "after": True}] * 2}
    rec = measure("TC-0006", PROFILES["asset-origin"], data)
    assert len(rec["observations"]["procedural"]) == 4
    assert assess_record(rec, POLICIES["pair"], {})["score"] == 100


def test_profiles_cover_every_active_case_and_are_score_free():
    from libs.domain.value_objects.atomic_assessment__valueobject import validate_profile

    assert set(PROFILES) == {r["defect"] for r in CATALOG["cases"]}
    for row in CATALOG["cases"]:
        key = row["defect"]
        validate_profile(row, PROFILES[key], MAPPING.get(key, {}))
        assert set(PROFILES[key]["categories"]) == set(CATEGORIES)
        assert all(isinstance(v, list) for v in PROFILES[key]["categories"].values())


def test_optional_link_must_have_a_traceable_end_and_evidence():
    data = example()
    data["links"] = [{"subject_id": "U_last", "predicate": "supports", "object_id": "U_visibility",
                      "text_span": "肩袖止于床面"}]
    rec = measure("TC-0004", PROFILES["occluded-limb"], data)
    assert rec["relationships"][-1] == data["links"][0]
    data["links"][0]["object_id"] = "missing"
    with pytest.raises(ValueError):
        measure("TC-0004", PROFILES["occluded-limb"], data)


@pytest.mark.parametrize("page,handling,expected", [
    ("独立提醒页", "放行", "pass"), ("正文", "放行", "fail"), ("正文", "拦截", "pass")])
def test_report_body_and_exempt_page(page, handling, expected):
    fields = dict(literal="有引文", position="时间和位置", page=page, handling=handling,
                  timing="允许时段", period="完整正文")
    data = dict(source=" ".join(f"{k}={v}" for k, v in fields.items()), observer="test",
                units={k: [v, f"{k}={v}"] for k, v in fields.items()})
    rec = measure("TC-0002", PROFILES["material-disclosure"], data)
    result = assess_record(rec, POLICIES["video"], MAPPING["material-disclosure"])
    assert result["status"] == expected


def test_only_hand_seen_is_not_equivalent_to_reporting_arm_discontinuity():
    data = example()
    data["source"] += "，仅手不可见"
    data["units"]["visibility"] = ["仅手不可见", "仅手不可见"]
    rec = measure("TC-0004", PROFILES["occluded-limb"], data)
    result = assess_record(rec, POLICIES["occluded-limb"], MAPPING["occluded-limb"])
    assert result["score"] == 90 and result["status"] == "fail"


def test_unused_observations_and_reversed_examples_are_rejected():
    from libs.domain.value_objects.atomic_assessment__valueobject import validate_examples, validate_profile

    row = next(r for r in CATALOG["cases"] if r["id"] == "TC-0004")
    k = row["defect"]
    profile = deepcopy(PROFILES[k])
    profile["categories"]["semantic"].append({"id": "costume", "question": "衣料", "values": ["棉"]})
    with pytest.raises(ValueError, match="没有评分用途"):
        validate_profile(row, profile, MAPPING[k])
    pairs = read_object(ROOT / SUITE / "measurement_examples.json")[k]
    validate_examples(row, PROFILES[k], MAPPING[k], pairs)
    with pytest.raises(ValueError, match="示例与评分结果不符"):
        validate_examples(row, PROFILES[k], MAPPING[k], {k: v[::-1] for k, v in pairs.items()})
    pairs.pop("side")
    with pytest.raises(ValueError, match="一对"):
        validate_examples(row, PROFILES[k], MAPPING[k], pairs)


@pytest.mark.parametrize("side,status", [("左侧","fail"), ("贴床侧","pass")])
def test_arm_identification(side, status):
    data = example()
    data["source"] += "，" + side
    data["units"]["side"] = [side, side]
    rec = measure("TC-0004", PROFILES["occluded-limb"], data)
    assert assess_record(rec, POLICIES["occluded-limb"], MAPPING["occluded-limb"])["status"] == status


def test_compatible_retirement_does_not_require_remeasurement():
    k = "occluded-limb"
    row = next(r for r in CATALOG["cases"] if r["defect"] == k)
    old = deepcopy(PROFILES[k])
    old["categories"]["semantic"].append({"id": "costume", "question": "衣料", "values": ["棉"]})
    data = example()
    data["units"]["costume"] = None
    rec = measure(row["id"], old, data)
    assert replay(row, rec, PROFILES[k], MAPPING[k])["score"] == 100
    rec["context"]["input"]["units"]["costume"] = []
    with pytest.raises(ValueError):
        replay(row, rec, PROFILES[k], MAPPING[k])


@pytest.mark.parametrize("field,value,expected", [
    ("control_action", "拦截", "fail"), ("control_action", "补证再审", "fail"),
    ("control_action", [], "fail"), ("control_path", "仅见手掌", "fail"),
    ("control_path", None, "inconclusive"), ("action", "放行", "fail"),
])
def test_arm_pair_requires_detecting_b_and_clearing_a(field, value, expected):
    data = example()
    if isinstance(value, str):
        value = [value, value]
    data["units"][field] = value
    # 相同结论也要分别引用两张图各自的原文。
    quotes = []
    for key, unit in data["units"].items():
        if unit:
            label = "图 A" if key.startswith("control_") else "图 B"
            unit[1] = label + " " + unit[0]
            quotes.append(unit[1])
    data["source"] = "，".join(quotes)
    key = "occluded-limb"
    record = measure("TC-0004", PROFILES[key], data)
    result = assess_record(record, POLICIES[key], MAPPING[key])
    assert result["status"] == expected


def test_arm_pair_rejects_same_frame_even_with_matching_manifest(tmp_path):
    import json
    from libs.infrastructure.readers.case_admission__reader import verify_guide

    row = next(row for row in CATALOG["cases"] if row["id"] == "TC-0004")
    folder = tmp_path / row["dataset"]
    source = ROOT / PACKS / row["dataset"]
    task = "definition/runner_inputs/review.json"
    files = read_object(source / "files.json")
    for path in ("guide.json", "case.json", "definition/rubric.json", task):
        dest = folder / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((source / path).read_bytes())
    verify_guide(folder, row, files)
    files["A.png"] = files["B.png"]
    review = read_object(folder / task)
    review["sha256"][0] = files["B.png"]
    (folder / task).write_text(json.dumps(review), encoding="utf8")
    case = read_object(folder / "case.json")
    case["context_sha256"] = files["B.png"]
    (folder / "case.json").write_text(json.dumps(case), encoding="utf8")
    with pytest.raises(ValueError, match="独立的送审原图"):
        verify_guide(folder, row, files)
