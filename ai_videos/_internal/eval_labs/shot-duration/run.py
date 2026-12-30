"""离线演练。运行评分器自检，或检查一份已有的剪辑方案。"""
from __future__ import annotations

import argparse
from hashlib import sha256
from inspect import getfile
import json
from pathlib import Path
import sys
from typing import Callable

PACK = Path(__file__).resolve().parent
sys.path.insert(0, str(PACK.parents[3] / "projects/ai_video_management"))

from libs.common.eval_suite import PLAN, starter_workspace
from libs.domain.value_objects.eval_policy__valueobject import EvalPolicyValue, aggregate, digest
from libs.domain.value_objects.shot_duration__valueobject import ShotDuration

FIXTURES_V1 = "c11c0b2deb027ddd8ba1ee57aac11f820ebe2a1eaf9e3ab78b24a1e961120d0f"
Judge = Callable[[str], tuple[str, str]]


def graders(only: str) -> dict[str, Judge]:
    selected: dict[str, Judge] = {}
    if only in ("all", "structure"):
        workspace = starter_workspace()
        case = next(c for c in workspace["datasets"][0]["cases"] if c.get("assertion") == PLAN)
        rules = [g for g in workspace["graders"] if g["id"] in case["grader_ids"]]
        selected["structure"] = EvalPolicyValue(case, rules).decide
    if only in ("all", "duration"):
        selected["duration"] = ShotDuration.decide
    return selected


def evaluate(text: str, checks: dict[str, Judge]) -> dict:
    findings = {}
    for name, judge in checks.items():
        verdict, evidence = judge(text)
        findings[name] = {"verdict": verdict, "evidence": evidence}
    return {"sha256": sha256(text.encode()).hexdigest(), "checks": findings,
            "verdict": aggregate([v["verdict"] for v in findings.values()])}


def replay(checks: dict[str, Judge], dataset: dict) -> dict:
    fingerprint = digest(dataset)
    versions = {"structure": PLAN, "duration": ShotDuration.VERSION}
    result = {"dataset": fingerprint, "versions": {k: versions[k] for k in checks},
              "status": "invalid", "rows": []}
    if not checks or fingerprint != FIXTURES_V1:
        return dict(result, reason="未选择检查项或样本与冻结版本不一致。")
    for section in ("controls", "regression"):
        for sample in dataset[section]:
            actual = evaluate(sample["output"], checks)
            expected = {name: sample[name] for name in checks}
            mismatches = [k for k in checks if actual["checks"][k]["verdict"] != expected[k]]
            result["rows"].append(dict(id=sample["id"], section=section, expected=expected,
                                       actual=actual, mismatches=mismatches))
        if any(row["mismatches"] for row in result["rows"]):
            result["status"] = "invalid" if section == "controls" else "fail"
            return result
    return dict(result, status="pass")


def compare(previous: dict, current: dict) -> list[str]:
    return [key for key, old in previous["checks"].items()
            if old["verdict"] == "pass" and current["checks"][key]["verdict"] != "pass"]


def main() -> int:
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("structure", "duration", "all"), default="all")
    parser.add_argument("--input", type=Path, help="待检查的 UTF-8 剪辑方案 JSON")
    parser.add_argument("--baseline", type=Path, help="同一任务的旧方案，使用本轮规则重评")
    parser.add_argument("--json", action="store_true", help="输出包含逐项证据的报告")
    args = parser.parse_args()
    if args.baseline and not args.input:
        parser.error("--baseline 需要搭配 --input")
    checks = graders(args.only)
    try:
        audit = replay(checks, json.loads((PACK / "cases.json").read_text(encoding="utf-8")))
        sources = [Path(__file__), Path(getfile(EvalPolicyValue)), Path(getfile(starter_workspace))]
        if "duration" in checks:
            sources.append(Path(getfile(ShotDuration)))
        result = {"self_check": audit, "status": audit["status"],
                  "sources": {p.name: sha256(p.read_bytes()).hexdigest() for p in sources}}
        code = {"pass": 0, "fail": 1, "invalid": 2}[audit["status"]]
        if code == 0 and args.input:
            current = evaluate(args.input.read_text(encoding="utf-8-sig"), checks)
            result["candidate"] = current
            if args.baseline:
                previous = evaluate(args.baseline.read_text(encoding="utf-8-sig"), checks)
                result.update(baseline=previous, regressions=compare(previous, current))
            result["status"] = current["verdict"]
            code = {"pass": 0, "fail": 1}.get(result["status"], 2)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("评分器自检", audit["status"], audit.get("reason", ""))
        for row in audit["rows"]:
            fields = [f"{k}={v['verdict']}" for k, v in row["actual"]["checks"].items()]
            print(row["id"], *fields, "偏差 " + ",".join(row["mismatches"]) if row["mismatches"] else "符合预期")
        if "candidate" in result:
            print("方案判定", result["candidate"]["verdict"])
            for key, item in result["candidate"]["checks"].items():
                print(key, item["verdict"], item["evidence"])
            if "baseline" in result:
                print("退步项", ", ".join(result["regressions"]) or "无")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
