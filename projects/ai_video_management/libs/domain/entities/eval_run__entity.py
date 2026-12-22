from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
import json

from libs.common.eval_suite import EvalRun, EvalTrial, EvalWorkspace
from libs.domain.value_objects.eval_policy__valueobject import EvalPolicyValue, task_for
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.domain.value_objects.eval_grader__valueobject import EvalGraderValue


@dataclass
class EvalRunEntity:
    data: EvalRun

    @classmethod
    def create(cls, workspace: EvalWorkspace, run_id: str, now: str, name: str, dataset_id: str,
               target_id: str, split: str, repetitions: int, pass_threshold: float, task: str | None = None, policy_sha256: str = "") -> EvalRunEntity:
        dataset = next((deepcopy(item) for item in workspace["datasets"] if item["id"] == dataset_id), None)
        target = next((deepcopy(item) for item in workspace["targets"] if item["id"] == target_id), None)
        if dataset is None or target is None:
            raise EvalSuiteError("请选择存在的案例集和被测版本")
        dataset["cases"] = [case for case in dataset["cases"] if split == "all" or case["split"] == split]
        configured = target["parameters"].get("eval_task")
        if task and configured and task != configured:
            raise EvalSuiteError("任务与被测版本不匹配")
        task = task or configured
        if task:
            dataset["cases"] = [case for case in dataset["cases"] if task_for(case) == task]
        tasks = {task_for(case) for case in dataset["cases"]}
        if len(tasks) > 1 and target["provider"] == "local-contract-probe" and target["model"] == "none":
            tasks = {"contract_probe"}
        if len(tasks) > 1 or "mixed" in tasks:
            raise EvalSuiteError("每次运行只允许一种任务，请明确选择任务类型")
        if not dataset["cases"]:
            raise EvalSuiteError("所选分组没有案例")
        if len(dataset["cases"]) * repetitions > 500:
            raise EvalSuiteError("单次评测最多 500 个 trial，请缩小范围或减少重复次数")
        used = {grader for case in dataset["cases"] for grader in case["grader_ids"]}
        graders = deepcopy([grader for grader in workspace["graders"] if grader["id"] in used])
        signature = {"policy": policy_sha256, "dataset_id": dataset["id"], "dataset_version": dataset["version"],
                     "cases": sorted([{key: case.get(key) for key in ("assertion", "id", "input", "reference", "split", "grader_ids")} for case in dataset["cases"]], key=lambda case: case["id"]),
                     "graders": sorted([{key: value for key, value in grader.items() if key != "name"} for grader in graders], key=lambda grader: grader["id"]),
                     "split": split, "repetitions": repetitions, "pass_threshold": pass_threshold}
        fingerprint = sha256(json.dumps(signature, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        trials: list[EvalTrial] = [
            {"id": f"{case['id']}:{attempt}", "case_id": case["id"], "attempt": attempt, "status": "pending_output",
             "output": None, "trace": "", "artifacts": [], "latency_ms": None, "cost": None, "error": "", "judgements": []}
            for case in dataset["cases"] for attempt in range(1, repetitions + 1)
        ]
        return cls({"id": run_id, "policy_sha256": policy_sha256, "task": next(iter(tasks)), "name": name, "revision": 1, "created_at": now, "updated_at": now,
                    "status": "running", "dataset": dataset, "target": target, "graders": graders,
                    "fingerprint": fingerprint, "split": split, "repetitions": repetitions,
                    "pass_threshold": pass_threshold, "trials": trials})

    def assert_revision(self, revision: int) -> None:
        if self.data["revision"] != revision:
            raise EvalSuiteError("此执行记录已更新，请刷新后重试；当前输入仍保留在表单中", 409)

    def trial(self, trial_id: str) -> EvalTrial:
        trial = next((trial for trial in self.data["trials"] if trial["id"] == trial_id), None)
        if trial is None:
            raise EvalSuiteError("执行项不存在", 404)
        return trial

    def submit(self, trial_id: str, output: str | None, error: str, trace: str, artifacts: list[str],
               latency_ms: float | None, cost: float | None, artifact_checks: dict[str, bool] | None = None) -> None:
        self._writable()
        trial = self.trial(trial_id)
        if trial["status"] != "pending_output":
            raise EvalSuiteError("此项已有结果；需要重试时请先重置此项，旧结果会保留在修订历史中", 409)
        if output is None and not error.strip():
            raise EvalSuiteError("请提交实际输出或明确的执行错误")
        if output is not None and error.strip():
            raise EvalSuiteError("输出和执行错误不能同时提交")
        trial.update(output=output, error=error, trace=trace, artifacts=artifacts, latency_ms=latency_ms, cost=cost)
        if error.strip():
            trial["status"] = "error"
        else:
            case = next(case for case in self.data["dataset"]["cases"] if case["id"] == trial["case_id"])
            trial["judgements"] = [EvalGraderValue(grader).grade(output or "", case, artifact_checks) for grader in self.data["graders"] if grader["id"] in case["grader_ids"]]
            self._trial_status(trial)
        self._status()

    def review(self, trial_id: str, grader_id: str, score: float, evidence: str, reviewer: str) -> None:
        if self.data["status"] not in {"running", "completed"}:
            raise EvalSuiteError("请先恢复运行再提交评审")
        trial = self.trial(trial_id)
        grader = next((grader for grader in self.data["graders"] if grader["id"] == grader_id), None)
        judgement = next((item for item in trial["judgements"] if item["grader_id"] == grader_id), None)
        if grader is None or judgement is None or grader["kind"] not in {"manual", "model"}:
            raise EvalSuiteError("只能对已提交输出的人工／模型评分项提交评审")
        if not evidence.strip() or not reviewer.strip():
            raise EvalSuiteError("评审必须填写具体证据和实际评审人／模型")
        judgement.update(status="pass" if score >= grader["threshold"] else "fail", score=score, evidence=evidence, reviewer=reviewer)
        self._trial_status(trial)
        self._status()

    def change_status(self, action: str, trial_id: str = "") -> None:
        status = self.data["status"]
        if action == "pause" and status == "running":
            self.data["status"] = "paused"
        elif action == "resume" and status == "paused":
            self.data["status"] = "running"
            self._status()
        elif action == "cancel" and status in {"running", "paused"}:
            self.data["status"] = "cancelled"
        elif action == "retry" and status in {"running", "completed"}:
            trial = self.trial(trial_id)
            same = [item for item in self.data["trials"] if item["case_id"] == trial["case_id"]]
            if any(item["status"] == "pending_output" for item in same) or len(self.data["trials"]) >= 500:
                raise EvalSuiteError("请先完成已有执行，单轮最多 500 项", 409)
            attempt = max(item["attempt"] for item in same) + 1
            self.data["trials"].append({**trial, "id": f"{trial['case_id']}:{attempt}", "attempt": attempt,
                                        "status": "pending_output", "output": None, "error": "", "trace": "",
                                        "artifacts": [], "latency_ms": None, "cost": None, "judgements": []})
            self.data["status"] = "running"
        else:
            raise EvalSuiteError("当前状态不支持此操作", 409)

    def _writable(self) -> None:
        if self.data["status"] != "running":
            raise EvalSuiteError("当前评测不在运行中", 409)

    def _trial_status(self, trial: EvalTrial) -> None:
        statuses = [item["status"] for item in trial["judgements"]]
        case = next(c for c in self.data["dataset"]["cases"] if c["id"] == trial["case_id"])
        graders = [g for g in self.data["graders"] if g["id"] in case["grader_ids"]]
        trial["status"] = "awaiting_review" if "pending" in statuses else EvalPolicyValue(case, graders).decide(trial["output"] or "")[0]

    def _status(self) -> None:
        self.data["status"] = "completed" if all(trial["status"] in {"pass", "fail", "error", "inconclusive", "invalid", "not_applicable"} for trial in self.data["trials"]) else "running"
