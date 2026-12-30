"""Admission guards at publication, workspace write and run creation."""
from copy import deepcopy
import json
from pathlib import Path
from shutil import copytree
from zipfile import ZipFile

import pytest

from libs.common.eval_suite import starter_workspace
from libs.domain.value_objects.eval_policy__valueobject import digest
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.infrastructure.readers.case_admission__reader import (
    BINDING_FIELDS, CaseAdmission, PACKS, SUITE, binding, load_catalog, read_object, seal, task_for,
    verify_pack, verify_replay,
)

ROOT = Path(__file__).resolve().parents[3]


def register_fixture(tmp_path, workspace):
    """Pin synthetic graders for isolated scoring tests, never the live workspace."""
    assert tmp_path.resolve() != ROOT
    path = CaseAdmission(tmp_path).registry
    path.parent.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog(CaseAdmission(ROOT).registry)
    # Reproduce the old mixed-task API fixture here only, never in the published registry.
    catalog["cases"].append(read_object(ROOT / SUITE / "retired.json")["TC-0026"]["row"])
    graders = {g["id"]: g for g in workspace["graders"]}
    rows = []
    for dataset in workspace["datasets"]:
        name = dataset["id"]
        files = {}
        if name != "starter":
            copytree(ROOT / PACKS / name, tmp_path / PACKS / name)
            files = verify_pack(tmp_path / PACKS / name, True)
        for case in dataset["cases"]:
            row = next(r for r in catalog["cases"] if (r["dataset"], r["case"]) == (name, case["id"]))
            row["task"] = task_for(case)
            if row["task"] == "observation":
                row["grader"] = "mixed"
                row["scoring"] = "dialogue"
                row["subject"] = "dialogue"
            if row["task"] == "acceptance":
                row["grader"] = "review"
                row["subject"] = "video"
                row["scoring"] = "video"
            row["policy"] = read_object(ROOT / SUITE / "scoring.json")[row["scoring"]]
            row["seal"] = seal(row, binding(dataset, case, graders), files)
            rows.append(row)
    data = {"version": 2, "cases": rows, "archive": {}, "context_terms": catalog["context_terms"]}
    save_catalog(path, data)
    return data


def save_catalog(path, data):
    for name in ("scoring.json", "image_scopes.json"):
        path.with_name(name).write_bytes((ROOT / SUITE / name).read_bytes())
    keys = BINDING_FIELDS | {"defect", "aliases"}
    definitions = {r["defect"]: {k: v for k, v in r.items() if k not in keys and k != "policy"} for r in data["cases"]}
    samples = [{k: v for k, v in r.items() if k in keys} for r in data["cases"]]
    path.write_text(json.dumps({**data, "cases": samples}))
    path.with_name("definitions.json").write_text(json.dumps(definitions))
    briefs = read_object(ROOT / SUITE / "presentation.json")
    # The retired dialogue and the synthetic alias have no public briefs.
    briefs["TC-0026"] = {
        "purpose": "检验对白审查能否识别人物说出了尚未获得的信息。",
        "input": "角色已知信息和对话原文。", "setup": "只提供本轮角色已掌握的事实。",
        "question": "发言是否超出人物的知情范围？", "expected": "发言只使用已知信息。",
        "observe": "与本轮信息逐句核对。", "correct": "说出已经得知的事实。", "wrong": "说出尚未得知的事实。",
    }
    briefs["TC-9999"] = {**briefs["TC-0026"], "purpose": "核对不同分组的对白方案是否复用了同一份样本。"}
    briefs["st17"] = briefs["TC-0026"]  # Intentional invalid-ID mutation of the dialogue case.
    # The video policy fixture repurposes this ID for an overlay check.
    if any(row["id"] == "TC-0027" and row["subject"] == "video" for row in data["cases"]):
        briefs["TC-0027"] = {
            "purpose": "检验视频审查能否发现画面中误留的素材标签。",
            "input": "待验收的视频镜头。", "setup": "逐镜记录素材标签出现的位置。",
            "question": "素材名称是否出现在正片里？", "expected": "画面不保留素材标签。",
            "observe": "按镜头核对标签出现记录。", "correct": "画面中没有标签。", "wrong": "画面残留素材名称。",
        }
    path.with_name("presentation.json").write_text(json.dumps({
        row["id"]: briefs[row["id"]] for row in data["cases"]
    }))
    # Independent local grants let the synthetic tests vary graders, never the release approval file.
    scopes = read_object(path.with_name("image_scopes.json"))
    grants = read_object(ROOT / SUITE / "common_review.json")
    grants["knowledge-boundary"] = dict(basis="instruction-conformance", invariant="核对提示约定的角色信息",
        allowed="不限制角色表达形式和措辞", contexts=["办公室对话中的保密事实", "家庭场景里的惊喜计划"])
    # Admit the synthetic alias through the first gate so the duplicate check still runs.
    grants["another"] = deepcopy(grants["knowledge-boundary"])
    selected = {}
    for row in data["cases"]:
        if row["defect"] in grants:
            grant = grants[row["defect"]]
            if row.get("subject") == "video":
                grant["basis"] = "delivery"
            elif row.get("subject") == "dialogue":
                grant["basis"] = "instruction-conformance"
            selected[row["defect"]] = {**grant, "version_digest": digest([row, scopes.get(row.get("id"))])}
    path.with_name("common_review.json").write_text(json.dumps(selected))
    path.with_name("retired.json").write_text("{}")


def test_full_catalog_and_archives():
    admission = CaseAdmission(ROOT)
    workspace = read_object(ROOT / SUITE / "workspace.json")
    admission.require(workspace, full=True)
    catalog = read_object(admission.registry)
    for label in catalog["archive"]:
        name = label.split("/")[0]
        dataset = next(d for d in workspace["datasets"] if d["id"] == name)
        with pytest.raises(EvalSuiteError, match="仅限历史"):
            admission.require({**workspace, "datasets": [dataset]}, running=name)


@pytest.mark.parametrize("field", ["problem", "expectation", "criterion", "scope", "locator",
                                   "boundary", "positive", "negative", "grader", "version", "seal"])
def test_missing_standard_fields_are_blocking(tmp_path, field):
    workspace = starter_workspace()
    catalog = register_fixture(tmp_path, workspace)
    del catalog["cases"][0][field]
    admission = CaseAdmission(tmp_path)
    save_catalog(admission.registry, catalog)
    with pytest.raises(EvalSuiteError, match=field):
        admission.require(workspace)


@pytest.mark.parametrize("variation", ["sample", "near", "defect"])
def test_copy_across_splits_cannot_be_approved_by_renaming(tmp_path, variation):
    workspace = starter_workspace()
    catalog = register_fixture(tmp_path, workspace)
    dataset = workspace["datasets"][0]
    case = deepcopy(dataset["cases"][0])
    case.update(id="alias", split="regression")
    row = {**catalog["cases"][0], "case": "alias"}
    if variation != "sample":
        case["input"] += "另一个场景"
    if variation != "defect":
        row.update(defect="another", id="TC-9999")
    if variation != "defect":
        row["problem"] += "！ "
    row["seal"] = seal(row, binding(dataset, case, {g["id"]: g for g in workspace["graders"]}), {})
    dataset["cases"].append(case)
    catalog["cases"].append(row)
    admission = CaseAdmission(tmp_path)
    save_catalog(admission.registry, catalog)
    with pytest.raises(EvalSuiteError, match="重复"):
        admission.require(workspace)


def test_drift_and_calibration_conflict_block_run(tmp_path):
    admission = CaseAdmission(tmp_path)
    workspace = starter_workspace()
    register_fixture(tmp_path, workspace)
    grader = workspace["graders"][0]
    grader["calibration"] = [{"observed_score": 0, "expected_pass": True}]
    with pytest.raises(EvalSuiteError, match="校准冲突"):
        admission.require(workspace, running="starter")
    grader["rubric"] += "修改标准"
    with pytest.raises(EvalSuiteError, match="复核候选指纹"):
        admission.require(workspace, running="starter")


def test_frozen_inputs_and_download_must_match(tmp_path):
    folder = tmp_path / "st17_v1"
    copytree(ROOT / PACKS / folder.name, folder)
    with ZipFile(folder / "case.zip", "a") as archive:
        archive.writestr("other.txt", "unexpected")
    with pytest.raises(ValueError, match="清单"):
        verify_pack(folder, True)
    (folder / "frame.png").write_bytes(b"different")
    with pytest.raises(ValueError, match="frame.png"):
        verify_pack(folder, False)

@pytest.mark.parametrize("field,value", [
    ("problem", "仙剑中的李逍遥说错话"), ("scope", "场景 EP01_S1_ST17 画面"),
    ("criterion", "对照 ai_videos/sample.png 检查"), ("subject", "image+prompt"),
    ("subject", ["image", "prompt"]), ("id", "st17"), ("id", "TC-0027"),
])
def test_generic_case_requires_one_subject_and_a_unique_public_id(tmp_path, field, value):
    data = register_fixture(tmp_path, starter_workspace())
    admission = CaseAdmission(tmp_path)
    data["cases"][0][field] = value
    save_catalog(admission.registry, data)
    errors = admission.audit(starter_workspace())
    assert errors and "复核候选指纹" not in errors[0]


@pytest.mark.parametrize("mutation", ["missing", "one", "wrong", "numeric", "stale"])
def test_recorded_pair_requires_both_polarities_twice(mutation):
    row = next(row for row in load_catalog(CaseAdmission(ROOT).registry)["cases"] if row["grader"] == "paired")
    record = read_object(ROOT / SUITE / "replays.json")[row["dataset"]]
    if mutation == "missing":
        record = {}
    elif mutation == "one":
        record["observations"].pop()
    elif mutation == "stale":
        record["seal"] = "stale"
    else:
        record["observations"][1]["before"] = True if mutation == "wrong" else 0
    with pytest.raises(ValueError, match="双次隔离"):
        verify_replay(row, record, ROOT / PACKS / row["dataset"])

@pytest.mark.parametrize("field,value", [("observe", ""), ("anchors", ["错误"] * 3),
                                         ("id", "unsupported"), ("weight", 0), ("critical", "yes")])
def test_admission_rejects_invalid_observation_contract(tmp_path, field, value):
    workspace = starter_workspace()
    register_fixture(tmp_path, workspace)
    admission = CaseAdmission(tmp_path)
    path = admission.registry.with_name("scoring.json")
    policies = read_object(path)
    policies["structure"]["dimensions"][0][field] = value
    path.write_text(json.dumps(policies))
    issues = admission.audit(workspace)
    assert issues and "复核候选指纹" not in issues[0]


@pytest.mark.parametrize("bad", ["missing", "empty", "identical", "too_long", "extra", "purpose", "input", "setup"])
def test_case_opening_is_mandatory(tmp_path, bad):
    from libs.infrastructure.readers.case_admission__reader import check_presentation

    path = tmp_path / "presentation.json"
    briefs = read_object(ROOT / SUITE / "presentation.json")
    rows = [{"id": key} for key in briefs]
    entry = briefs["TC-0006"]
    if bad in {"purpose", "input", "setup"}:
        del entry[bad]
    elif bad == "missing":
        del briefs["TC-0006"]
    elif bad == "empty":
        entry["observe"] = " "
    elif bad == "identical":
        entry["wrong"] = entry["correct"]
    elif bad == "too_long":
        entry["question"] = "字" * 81
    else:
        entry["hint"] = "额外字段"
    path.write_text(json.dumps(briefs), encoding="utf8")
    with pytest.raises(ValueError, match="TC-0006"):
        check_presentation(path, rows)


@pytest.mark.parametrize("key,source", [("TC-0053", "TC-0055"), ("TC-0055", "TC-0053"), ("TC-0054", "TC-0053")])
def test_case_purpose_cannot_mislabel_the_input_or_copy_another_case(tmp_path, key, source):
    from libs.infrastructure.readers.case_admission__reader import check_presentation

    path = tmp_path / "presentation.json"
    rows = list(read_object(ROOT / SUITE / "definitions.json").values())
    briefs = read_object(ROOT / SUITE / "presentation.json")
    briefs[key]["purpose"] = briefs[source]["purpose"]
    path.write_text(json.dumps(briefs), encoding="utf8")
    with pytest.raises(ValueError, match=key):
        check_presentation(path, rows)
