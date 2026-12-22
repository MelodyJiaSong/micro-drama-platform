from pathlib import Path
from copy import deepcopy
import json
from shutil import copyfile

import pytest

from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.domain.value_objects.eval_policy__valueobject import digest
from libs.infrastructure.readers.case_admission__reader import (
    CaseAdmission, SUITE, check_publication, load_catalog, read_object,
)
from libs.infrastructure.writers.eval_suite__writer import EvalSuiteWriter

ROOT = Path(__file__).resolve().parents[3]
RETIRED = read_object(ROOT / SUITE / "retired.json")


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf8")


@pytest.fixture
def registry(tmp_path):
    folder = tmp_path / SUITE
    folder.mkdir(parents=True)
    for name in ("admission", "definitions", "scoring", "common_review", "retired", "image_scopes", "presentation"):
        copyfile(ROOT / SUITE / (name + ".json"), folder / (name + ".json"))
    return folder / "admission.json"


def test_retirement_covers_every_public_surface():
    live = load_catalog(ROOT / SUITE / "admission.json")["cases"]
    active = {r["id"] for r in live}
    assert {f"TC-{i:04}" for i in [9, 10, 11, *range(13, 20), 21, 22, 24, 26, *range(28, 36)]} <= RETIRED.keys()
    assert not active.intersection(RETIRED)
    assert {"TC-0003", "TC-0008", "TC-0020", "TC-0027"} <= active
    wk = read_object(ROOT / SUITE / "workspace.json")
    published = {(d["id"], c["id"]) for d in wk["datasets"] for c in d["cases"]}
    for item in RETIRED.values():
        assert (item["row"]["dataset"], item["row"]["case"]) not in published
        assert item["reason"].strip()


@pytest.mark.parametrize("variation", ["missing", "preference", "same", "blank", "stale", "scope", "fake"])
def test_review_requires_independent_basis_and_two_distinct_contexts(registry, variation):
    path = registry.with_name("common_review.json")
    reviews = read_object(path)
    entry = reviews["clean-plate"]
    if variation == "missing":
        del reviews["clean-plate"]
    elif variation == "preference":
        entry["basis"] = "director-preference"
    elif variation == "same":
        entry["contexts"][1] = entry["contexts"][0] + "！"
    elif variation == "blank":
        entry["allowed"] = "待补"
    elif variation == "stale":
        entry["version_digest"] = "0" * 64
    elif variation == "scope":
        entry["basis"] = "color"
    else:
        entry["common"] = True
    write(path, reviews)
    with pytest.raises(ValueError, match="通用|独立"):
        load_catalog(registry)


@pytest.mark.parametrize("field", ["id", "expectation", "criterion", "seal", "policy", "subject"])
def test_even_an_existing_approved_case_cannot_be_repurposed(registry, field):
    rows = load_catalog(registry)["cases"]
    item = next(r for r in rows if r["id"] == "TC-0023")
    if field == "policy":
        item["policy"]["threshold"] = 50
    elif field == "id":
        item["id"] = "TC-0029"
    elif field == "seal":
        item["seal"] = "d" * 64
    elif field == "subject":
        item["subject"] = "prompt"
    else:
        item[field] = "进入山洞以前必须拍到追兵的正面轮廓"
    with pytest.raises(ValueError, match="通用|下架|退出"):
        check_publication(registry, rows, read_object(registry.with_name("image_scopes.json")))


@pytest.mark.parametrize("variation", ["same", "alias", "rewrite", "copied-grant", "self-approved"])
def test_reveal_rule_cannot_return_with_new_label_or_own_grant(registry, variation):
    rows = load_catalog(registry)["cases"]
    row = deepcopy(RETIRED["TC-0029"]["row"])
    if variation != "same":
        row.update(id="TC-9001", defect="temporal-integrity", dataset="alias", case="alias", label="叙事一致性")
    if variation in ("rewrite", "copied-grant", "self-approved"):
        row.update(criterion="攻击动作的上一格应先写明威胁来源", expectation="在行动开始前先交代动作者")
    if variation in ("copied-grant", "self-approved"):
        path = registry.with_name("common_review.json")
        reviews = read_object(path)
        reviews[row["defect"]] = {**reviews["set-match"], "version_digest": digest([row, None])}
        if variation == "self-approved":
            reviews[row["defect"]]["basis"] = "prompt-contract"
        write(path, reviews)
    with pytest.raises(ValueError, match="通用|下架|退出"):
        check_publication(registry, rows + [row], read_object(registry.with_name("image_scopes.json")))


def test_writer_rejects_resurrected_case_before_any_write(tmp_path, registry):
    bound = RETIRED["TC-0029"]["binding"]
    dataset = dict(id=bound["dataset"], cases=[bound["case"]], version=bound["version"])
    writer = EvalSuiteWriter(tmp_path)
    with pytest.raises(EvalSuiteError, match="未登记"):
        writer.workspace(dict(revision=1, datasets=[dataset], graders=bound["rules"], targets=[]))
    with pytest.raises(EvalSuiteError, match="未登记"):
        writer.run(dict(revision=1, dataset=dataset, graders=bound["rules"]))
    assert not writer.config_path.exists() and not writer.runs_path.exists()


@pytest.mark.parametrize("case_id", ["TC-0019", "TC-0021", "TC-0022"])
def test_retired_inventory_can_only_verify_exact_old_reports(case_id):
    guard = CaseAdmission(ROOT)
    bound = deepcopy(RETIRED[case_id]["binding"])
    dataset = dict(id=bound["dataset"], cases=[bound["case"]], version=bound["version"])
    assert guard.inventory_for_report(dataset, bound["rules"])["id"] == case_id
    with pytest.raises(EvalSuiteError, match="未登记"):
        guard.require({"datasets": [dataset], "graders": bound["rules"]}, running=dataset["id"])
    dataset["cases"][0]["input"] += "改写"
    with pytest.raises(ValueError, match="不匹配"):
        guard.inventory_for_report(dataset, bound["rules"])
