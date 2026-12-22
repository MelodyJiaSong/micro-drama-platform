from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json
from typing import Any

from libs.common.eval_suite import EvalCase, EvalGrader, PLAN, PLAN_GRADER, PLAN_RULE, PLAN_INPUT, PLAN_SCOPE

VERDICTS = ("pass", "fail", "inconclusive", "invalid", "not_applicable")
TASKS = {"visual-detection": "detection", "visual-production": "production", "material-label-compliance-v1": "acceptance"}


def digest(data: Any) -> str:
    return sha256(json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest()


def task_for(case: EvalCase) -> str:
    tasks = {TASKS[key] for key in case["grader_ids"] if key in TASKS}
    if len(tasks) > 1:
        return "mixed"
    return next(iter(tasks), "structure" if case.get("assertion") == PLAN else "observation")


def aggregate(statuses: list[str]) -> str:
    if not statuses or set(statuses) - set(VERDICTS) or "invalid" in statuses:
        return "invalid"
    if "fail" in statuses:
        return "fail"
    if all(s == "pass" for s in statuses):
        return "pass"
    if all(s == "not_applicable" for s in statuses):
        return "not_applicable"
    return "inconclusive"


class AmbiguousJSON(ValueError):
    pass


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise AmbiguousJSON("重复 JSON 键")
    return obj


def reject_constant(value: str) -> None:
    raise ValueError(value)


def strict_json(text: str) -> Any:
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant,
                      parse_int=Decimal, parse_float=Decimal)


@dataclass(frozen=True)
class EvalPolicyValue:
    case: EvalCase
    graders: list[EvalGrader]

    @staticmethod
    def matches(grader: EvalGrader) -> bool:
        return (grader["id"] == PLAN_GRADER and grader["kind"] == "json_keys" and grader["rule"] == PLAN_RULE
                and grader["threshold"] == 1 and grader["rubric"] == PLAN_SCOPE)

    @staticmethod
    def shape(text: str) -> tuple[str, str]:
        try:
            obj = strict_json(text)
        except (AmbiguousJSON, RecursionError, ArithmeticError):
            return "inconclusive", "键重复或超出解析范围，无法可靠判定。"
        except ValueError:
            return "fail", "提交文本不符合 JSON 语法。"
        if not isinstance(obj, dict) or not isinstance(obj.get("shots"), list) or "duration" not in obj:
            return "fail", "必须是 JSON 对象，shots 必须为数组，且包含 duration 键。"
        return "pass", PLAN_SCOPE

    def decide(self, output: str) -> tuple[str, str]:
        if self.case.get("assertion") != PLAN:
            return "inconclusive", "此项只记录观察和评审意见，尚无获准自动判定的命题。"
        if len(self.graders) != 1:
            return "invalid", "结构断言只能绑定一个指定评分器。"
        grader = self.graders[0]
        if self.case["input"] != PLAN_INPUT or self.case["reference"] or not self.matches(grader):
            return "invalid", "输入或规则与已验证的结构断言不一致。"
        if not self.calibrated(grader):
            return "invalid", "评分器自检或校准失败，已停用该规则。"
        return self.shape(output)

    @classmethod
    def calibrated(cls, grader: EvalGrader) -> bool:
        controls = [('{"shots":[],"duration":0}', "pass"), ('{"shots":1,"duration":0}', "fail"),
                    ('{"shots":[]}', "fail"), ('{"shots":[],"shots":[],"duration":1}', "inconclusive")]
        if any(cls.shape(sample)[0] != expected for sample, expected in controls):
            return False
        for sample in grader["calibration"]:
            expected = "pass" if sample["expected_pass"] else "fail"
            if cls.shape(sample["output"])[0] != expected:
                return False
        return True
