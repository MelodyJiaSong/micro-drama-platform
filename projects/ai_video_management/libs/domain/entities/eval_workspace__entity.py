from __future__ import annotations

from dataclasses import dataclass

from libs.common.eval_suite import EvalWorkspace, PLAN, PLAN_GRADER, PLAN_INPUT
from libs.domain.errors.eval_suite__error import EvalSuiteError


@dataclass
class EvalWorkspaceEntity:
    data: EvalWorkspace

    def validate(self) -> None:
        for collection in (self.data["datasets"], self.data["targets"], self.data["graders"]):
            ids = [item["id"] for item in collection]
            if len(ids) != len(set(ids)):
                raise EvalSuiteError("同类条目的 ID 不能重复")
        graders = {item["id"] for item in self.data["graders"]}
        for dataset in self.data["datasets"]:
            ids = [case["id"] for case in dataset["cases"]]
            if len(ids) != len(set(ids)):
                raise EvalSuiteError("同一案例集内的案例 ID 不能重复")
            for case in dataset["cases"]:
                if case.get("assertion") and (case["assertion"] != PLAN or case["input"] != PLAN_INPUT
                                              or case["reference"] or case["grader_ids"] != [PLAN_GRADER]):
                    raise EvalSuiteError("未登记的自动断言，或输入、参考和绑定规则不匹配")
                if not case["grader_ids"] or not set(case["grader_ids"]).issubset(graders):
                    raise EvalSuiteError(f"案例「{case['name']}」必须绑定有效评分器")
                if len(case["grader_ids"]) != len(set(case["grader_ids"])):
                    raise EvalSuiteError("案例不能重复绑定同一评分器")
        for grader in self.data["graders"]:
            sample_ids = [sample["id"] for sample in grader["calibration"]]
            if len(sample_ids) != len(set(sample_ids)):
                raise EvalSuiteError("同一评分器的校准样本 ID 不能重复")
            if any(sample["observed_score"] is not None and not sample["evidence"].strip() for sample in grader["calibration"]):
                raise EvalSuiteError("已校准样本必须填写实际评分来源与证据")
            kind, rule = grader["kind"], grader["rule"]
            if kind == "line_count" and (not rule.isascii() or not rule.isdecimal() or not 1 <= int(rule) <= 10000):
                raise EvalSuiteError("行数规则必须是 1 到 10000 的整数")
            if kind in {"contains", "not_contains", "json_keys", "artifact_exists"} and not any(term.strip() for term in rule.replace("，", ",").replace("\n", ",").split(",")):
                raise EvalSuiteError("程序评分器必须填写规则")
            if kind in {"manual", "model"} and not grader["rubric"].strip():
                raise EvalSuiteError("人工与模型评分器必须填写评审标准")

    def advance(self, current_revision: int) -> None:
        if self.data["revision"] != current_revision:
            raise EvalSuiteError("资料已被另一页面修改，请刷新后重试；当前输入仍保留在表单中", 409)
        self.validate()
        self.data["revision"] += 1
