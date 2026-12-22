from __future__ import annotations

from libs.domain.value_objects.eval_policy__valueobject import EvalPolicyValue, strict_json
from dataclasses import dataclass

from libs.common.eval_suite import PLAN, EvalCase, EvalGrader, EvalJudgement


@dataclass(frozen=True)
class EvalGraderValue:
    definition: EvalGrader

    def grade(self, output: str, case: EvalCase, artifact_checks: dict[str, bool] | None = None) -> EvalJudgement:
        grader = self.definition
        kind, rule = grader["kind"], grader["rule"]
        result: EvalJudgement = {"grader_id": grader["id"], "status": "pending", "score": None, "evidence": "", "reviewer": ""}
        if kind in {"manual", "model"}:
            return result
        if case.get("assertion") == PLAN:
            status, detail = EvalPolicyValue(case, [grader]).decide(output)
            result.update(status=status, score={"pass": 1.0, "fail": 0.0}.get(status), evidence=detail, reviewer="程序检查")
            return result
        terms = [term.strip() for term in rule.replace("，", ",").replace("\n", ",").split(",") if term.strip()]
        if kind == "artifact_exists":
            missing = [term for term in terms if not (artifact_checks or {}).get(term, False)]
            passed, evidence = not missing, f"未提供、不可访问或不存在的产物：{missing}" if missing else "提交时已核验所列仓库产物存在（不代表内容合格）"
        elif kind == "contains":
            missing = [term for term in terms if term not in output]
            passed, evidence = not missing, f"缺少内容：{missing}" if missing else "所有必需内容均出现"
        elif kind == "not_contains":
            found = [term for term in terms if term in output]
            passed, evidence = not found, f"出现禁用内容：{found}" if found else "未出现所列禁用内容"
        elif kind == "line_count":
            count = len([line for line in output.splitlines() if line.strip()])
            passed, evidence = count == int(rule), f"非空行 {count}，要求 {rule}"
        elif kind == "exact":
            passed, evidence = output.strip() == case["reference"].strip(), "与案例参考答案进行去除首尾空白后的精确比较"
        else:
            try:
                parsed = strict_json(output)
                missing = [key for key in terms if not isinstance(parsed, dict) or key not in parsed]
                passed = isinstance(parsed, dict) and not missing
                evidence = f"缺少字段：{missing}" if not passed else "JSON 对象合法，必需顶层字段齐全（未检查字段类型）"
            except (ValueError, RecursionError, ArithmeticError):
                passed, evidence = False, "输出不是合法 JSON"
        score = 1.0 if passed else 0.0
        result.update(status="pass" if passed else "fail", score=score, evidence=evidence, reviewer="程序检查")
        return result
