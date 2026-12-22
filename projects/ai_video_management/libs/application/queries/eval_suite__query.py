from __future__ import annotations

from typing import Any

from libs.application.dtos.eval_suite__dto import EvalSuiteQdto
from libs.common.eval_evidence import EvalEvidence, EvalAssessment
from libs.common.eval_suite import EvalRun, EvalTrial
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.domain.value_objects.eval_policy__valueobject import EvalPolicyValue, digest, task_for
from libs.domain.value_objects.eval_report__valueobject import EvalReportValue
from libs.domain.value_objects.eval_reviewed_grader__valueobject import EvalReviewedGraderValue
from libs.domain.value_objects.eval_visual_grader__valueobject import EvalVisualGraderValue
from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader


class EvalSuiteQuery:
    def __init__(self, reader: EvalSuiteReader) -> None:
        self.reader = reader

    def workspace(self) -> EvalSuiteQdto:
        return EvalSuiteQdto({"workspace": self.reader.workspace(), "runs": [self._read(run)[0].summary() for run in self.reader.runs()]})

    def _get(self, run_id: str) -> EvalRun:
        run = self.reader.run(run_id)
        if run is None or run.get("id") != run_id:
            raise EvalSuiteError("评测记录不存在或编号不一致", 404)
        return run

    def run(self, run_id: str, baseline_id: str = "") -> EvalSuiteQdto:
        run = self._get(run_id)
        report, evidence, assessments = self._read(run)
        result = {"run": run, "report": report.summary(), "evidence_records": evidence,
                  "assessments": assessments, "evidence_status": "recorded" if evidence else "not_recorded"}
        if baseline_id:
            result["comparison"] = report.compare(self._read(self._get(baseline_id))[0])
        return EvalSuiteQdto(result)

    def _read(self, run: EvalRun) -> tuple[EvalReportValue, list[EvalEvidence], list[EvalAssessment]]:
        records, assessments = [], []
        problems: list[str] = []
        policy = self.reader.policy_sha256()
        try:
            records = self.reader.evidence(run["id"])
            assessments = self.reader.assessments(run["id"])
            problems = self.reader.run_problems(run, policy)
            if run.get("task") == "structure":
                live = self.reader.workspace()
                if any(EvalPolicyValue.matches(g) and not EvalPolicyValue.calibrated(g) for g in live["graders"]):
                    problems.append("当前校准发现结构判定错误，同规则历史结果暂停使用")
            ids = {e["id"] for e in records}
            trials = {t["id"]: t for t in run["trials"]}
            if len(ids) != len(records) or any(e["trial_id"] not in trials for e in records):
                problems.append("证据重复或不属于本轮执行")
            for item in assessments:
                if (item["run_id"] != run["id"] or item["evidence_id"] not in ids
                        or digest(item["definition"]) != item["definition_sha256"]
                        or ("implementation_path" in item and self.reader.digest(item["implementation_path"]) != item["implementation_sha256"])):
                    problems.append("评分缺少对应证据，或历史规则与源码指纹不一致")
                if "policy_sha256" in item:
                    evidence = next(e for e in records if e["id"] == item["evidence_id"])
                    if digest(trials[evidence["trial_id"]]) != item["trial_sha256"]:
                        problems.append("评审后该执行已被修改，旧评分不能沿用")
                    if digest(evidence) != item["evidence_sha256"]:
                        problems.append("评分引用的证据已改变")
            rows = [self._decision(run, trial, [e for e in records if e["trial_id"] == trial["id"]], problems)
                    for trial in run["trials"]]
        except (OSError, KeyError, TypeError, ValueError, StopIteration, AttributeError, ArithmeticError, RecursionError):
            records, assessments = [], []
            rows = [self._invalid(t, "证据或修订无法读取，请检查原始记录。") for t in run["trials"]]
        return EvalReportValue(run, rows), records, assessments

    @staticmethod
    def _invalid(trial: EvalTrial, reason: str) -> dict[str, Any]:
        return {"trial_id": trial["id"], "status": "invalid", "reason": reason, "checks": []}

    def _decision(self, run: EvalRun, trial: EvalTrial, records: list[EvalEvidence], problems: list[str]) -> dict[str, Any]:
        if problems:
            return self._invalid(trial, "；".join(problems))
        case = next(c for c in run["dataset"]["cases"] if c["id"] == trial["case_id"])
        task = task_for(case)
        row: dict[str, Any] = {"trial_id": trial["id"], "task": task, "checks": [], "status": "inconclusive"}
        if trial["error"] or trial["output"] is None:
            row["reason"] = "执行出错，不能评价质量。" if trial["error"] else "尚未提交输出。"
            return row
        graders = [g for g in run["graders"] if g["id"] in case["grader_ids"]]
        if run.get("task") == "contract_probe":
            row["reason"] = "结构探针不执行质量判定。"
            return row
        if run.get("policy_sha256"):
            row["status"], row["reason"] = EvalPolicyValue(case, graders).decide(trial["output"])
        else:
            row["reason"] = "历史执行未绑定当前自动判定规则，原有评分仅作记录。"
        for e in records:
            errors = self.reader.binding_problems(run, e)
            if errors:
                return self._invalid(trial, "；".join(errors))
        if task not in {"detection", "acceptance"} or not records:
            return row
        if len(records) != 1:
            row["reason"] = "同次执行有多份证据，未指定唯一依据，不自动择优。"
            return row
        record = records[0]
        definition = self.reader.diagnostic_rule(task)
        key = definition["measurement_id"]
        if task == "detection":
            verified = self.reader.verify_photo_measurement(record, key)
            diagnostics = EvalVisualGraderValue(definition).grade(record, [], verified)
        else:
            verified = self.reader.verify_body_overlay_count(record, key)
            issues = ["正文计数与原报告不匹配"] if verified is False else []
            diagnostics = EvalReviewedGraderValue(definition).grade(run, record, issues)
        row.update(diagnostics)
        row["reason"] = " ".join(c["evidence"] for c in row["checks"] if c["status"] != "pass")
        if verified and row["status"] != "invalid":
            row.update(evidence_id=record["id"], measurement_id=key)
        return row

    def history(self, run_id: str) -> EvalSuiteQdto:
        self._get(run_id)
        return EvalSuiteQdto({"run_id": run_id, "revisions": self.reader.history(run_id)})
