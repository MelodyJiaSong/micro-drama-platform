"""Collect fields and evaluate frozen measurement records separately."""
import argparse
import json
from pathlib import Path

from libs.domain.value_objects.atomic_measurement__valueobject import measure
from libs.domain.value_objects.atomic_assessment__valueobject import replay
from libs.infrastructure.readers.case_admission__reader import (
    CaseAdmission, PACKS, SUITE, load_catalog, read_object,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("measure", "assess", "both"), default="both")
    parser.add_argument("--image-use", help="制作环节声明的用途")
    parser.add_argument("--save", type=Path, help="保存独立测量记录，不覆盖已有文件")
    parser.add_argument("case_id")
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[4]
    guard = CaseAdmission(repo)
    guard.require(read_object(repo / SUITE / "workspace.json"), full=True)
    rows = {r["id"]: r for r in load_catalog(guard.registry)["cases"]}
    if args.case_id not in rows:
        parser.error("未准入的用例编号")
    row = rows[args.case_id]
    if row["subject"] == "image":
        expected = read_object(repo / SUITE / "image_scopes.json")[row["id"]]
        if args.image_use != expected:
            status = "inconclusive" if args.image_use in (None, "", "unknown") else "not_applicable"
            print(json.dumps({"status": status, "score": None, "expected_use": expected}))
            return
    key = row["defect"]
    profile = read_object(repo / SUITE / "measurements.json")[key]
    data = read_object(args.input)
    record = data if args.stage == "assess" else measure(args.case_id, profile, data)
    result = record
    if args.stage != "measure":
        mapping = read_object(repo / SUITE / "assessment.json").get(key, {})
        ref = read_object(repo / PACKS / row["dataset"] / "reference.json") if profile["method"] == "inventory" else None
        result = replay(row, record, profile, mapping, ref)
    if args.save:
        with args.save.open("x", encoding="utf8") as stream:
            json.dump(record, stream, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
