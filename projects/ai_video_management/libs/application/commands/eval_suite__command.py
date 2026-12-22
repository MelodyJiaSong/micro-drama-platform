from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4
from hashlib import sha256
import inspect
from pathlib import Path

from libs.domain.value_objects.eval_policy__valueobject import digest, EvalPolicyValue
from libs.common.eval_suite import EvalCase, EvalGrader, EvalRun, EvalWorkspace
from libs.common.eval_evidence import EvalEvidence, EvalAssessment, EvalVisualGraderDefinition
from libs.domain.entities.eval_run__entity import EvalRunEntity
from libs.domain.entities.eval_workspace__entity import EvalWorkspaceEntity
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.domain.value_objects.eval_grader__valueobject import EvalGraderValue
from libs.domain.value_objects.eval_evidence__valueobject import EvalEvidenceValue
from libs.domain.value_objects.eval_visual_grader__valueobject import EvalVisualGraderValue
from libs.domain.value_objects.eval_reviewed_grader__valueobject import EvalReviewedGraderValue
from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader
from libs.infrastructure.writers.eval_suite__writer import EvalSuiteWriter


class EvalSuiteCommand:
    def __init__(self, reader: EvalSuiteReader, writer: EvalSuiteWriter) -> None:
        self.reader = reader
        self.writer = writer

    def save(self, workspace: EvalWorkspace) -> EvalWorkspace:
        with self.writer.lock:
            entity = EvalWorkspaceEntity(deepcopy(workspace))
            entity.advance(self.reader.workspace()["revision"])
            self.writer.workspace(entity.data)
            return entity.data

    def create(self, name: str, dataset_id: str, target_id: str, split: str, repetitions: int,
               pass_threshold: float, workspace_revision: int, task: str | None = None) -> EvalRun:
        with self.writer.lock:
            if pass_threshold != 1:
                raise EvalSuiteError("严格判定要求全部必需项通过，禁止使用比例放行")
            workspace = self.reader.workspace()
            if workspace_revision != workspace["revision"]:
                raise EvalSuiteError("案例或版本配置已更新，请刷新后再建立评测", 409)
            EvalWorkspaceEntity(workspace).validate()
            entity = EvalRunEntity.create(workspace, uuid4().hex, self._now(), name, dataset_id, target_id, split, repetitions, pass_threshold, task, self.reader.policy_sha256())
            self.writer.run(entity.data)
            return entity.data

    def calibrate(self, grader: EvalGrader) -> EvalGrader:
        if grader["kind"] in {"manual", "model"}:
            raise EvalSuiteError("人工与模型评审需要导入实际评审结果，不自动生成评分")
        result = deepcopy(grader)
        for sample in result["calibration"]:
            sample["observed_score"] = None
            sample["evidence"] = ""
        EvalWorkspaceEntity({"revision": 0, "datasets": [], "targets": [], "graders": [result]}).validate()
        for sample in result["calibration"]:
            case: EvalCase = {"id": sample["id"], "name": "校准", "input": "", "reference": sample["reference"], "tags": [], "split": "development", "grader_ids": [grader["id"]]}
            if EvalPolicyValue.matches(result):
                status, reason = EvalPolicyValue.shape(sample["output"])
                sample["observed_score"] = {"pass": 1.0, "fail": 0.0}.get(status)
                sample["evidence"] = f"结构断言校准 · {self._now()} · {reason}"
                continue
            checks = {path.strip(): self.reader.artifact_exists(path.strip()) for path in sample["output"].splitlines() if path.strip()} if grader["kind"] == "artifact_exists" else {}
            judgement = EvalGraderValue(result).grade(sample["output"], case, checks)
            sample["observed_score"] = judgement["score"]
            sample["evidence"] = f"程序校准 · {self._now()} · {judgement['evidence']}"
        return result

    def submit(self, run_id: str, revision: int, outputs: list[dict]) -> EvalRun:
        with self.writer.lock:
            entity = self._load(run_id, revision)
            ids = [item["trial_id"] for item in outputs]
            if len(ids) != len(set(ids)):
                raise EvalSuiteError("一次导入不能包含重复的执行项")
            for item in outputs:
                checks = {path: self.reader.artifact_exists(path) for path in item["artifacts"]}
                entity.submit(**item, artifact_checks=checks)
            return self._persist(entity)

    def review(self, run_id: str, revision: int, trial_id: str, grader_id: str, score: float, evidence: str, reviewer: str) -> EvalRun:
        with self.writer.lock:
            entity = self._load(run_id, revision)
            entity.review(trial_id, grader_id, score, evidence, reviewer)
            return self._persist(entity)

    def action(self, run_id: str, revision: int, action: str, trial_id: str) -> EvalRun:
        with self.writer.lock:
            entity = self._load(run_id, revision)
            entity.change_status(action, trial_id)
            return self._persist(entity)

    def regression(self, run_id: str, trial_id: str, dataset_id: str, workspace_revision: int) -> EvalWorkspace:
        with self.writer.lock:
            run = self.reader.run(run_id)
            if run is None or run["id"] != run_id:
                raise EvalSuiteError("评测记录不存在", 404)
            trial = EvalRunEntity(run).trial(trial_id)
            if trial["status"] not in {"fail", "error"}:
                raise EvalSuiteError("只能将已确认失败或执行错误的案例加入回归集")
            workspace = self.reader.workspace()
            if workspace["revision"] != workspace_revision:
                raise EvalSuiteError("案例集已更新，请刷新后重试", 409)
            dataset = next((item for item in workspace["datasets"] if item["id"] == dataset_id), None)
            if dataset is None:
                raise EvalSuiteError("目标案例集不存在", 404)
            source = f"来源:{run_id}:{trial_id}"
            if any(source in case["tags"] for case in dataset["cases"]):
                raise EvalSuiteError("该失败项已经加入此案例集", 409)
            case = deepcopy(next(case for case in run["dataset"]["cases"] if case["id"] == trial["case_id"]))
            case.update(id=f"reg-{uuid4().hex[:12]}", split="regression", tags=list(dict.fromkeys([*case["tags"], "回归", source])))
            dataset["cases"].append(case)
            dataset["version"] = f"{dataset['version']}+r{workspace['revision'] + 1}"
            return self.save(workspace)

    def _load(self, run_id: str, revision: int) -> EvalRunEntity:
        run = self.reader.run(run_id)
        if run is None:
            raise EvalSuiteError("评测记录不存在", 404)
        if run["id"] != run_id or self.reader.run_problems(run, self.reader.policy_sha256()):
            raise EvalSuiteError("执行修订或规则版本不一致，禁止继续写入", 409)
        entity = EvalRunEntity(run)
        entity.assert_revision(revision)
        return entity

    def _persist(self, entity: EvalRunEntity) -> EvalRun:
        entity.data["revision"] += 1
        entity.data["updated_at"] = self._now()
        self.writer.run(entity.data)
        return entity.data

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def record_evidence(self, run_id: str, record: EvalEvidence) -> EvalEvidence:
        with self.writer.lock:
            run = self.reader.run(run_id)
            if run is None or run["id"] != run_id:
                raise EvalSuiteError("评测记录不存在", 404)
            data = deepcopy(record)
            if not data.get("trial_id"):
                raise EvalSuiteError("证据必须指定trial_id")
            trial = EvalRunEntity(run).trial(data["trial_id"])
            if trial["output"] is None:
                raise EvalSuiteError("没有真实输出，不能记录质量观察")
            data.update(id="", run_id=run_id, recorded_at=self._now(), run_revision=run["revision"],
                        output_sha256=sha256(trial["output"].encode()).hexdigest())
            data["id"] = digest({k: v for k, v in data.items() if k != "id"})
            EvalEvidenceValue(data).validate()
            problems = self.reader.run_problems(run, self.reader.policy_sha256()) + self.reader.binding_problems(run, data)
            if problems:
                raise EvalSuiteError("；".join(problems))
            self.writer.evidence(data)
            return data

    def assess_evidence(self, run_id: str, evidence_id: str, definition: EvalVisualGraderDefinition) -> EvalAssessment:
        return self._assess(run_id, evidence_id, definition, reviewed=False)

    def assess_reviewed_evidence(self, run_id: str, evidence_id: str, definition: EvalVisualGraderDefinition) -> EvalAssessment:
        return self._assess(run_id, evidence_id, definition, reviewed=True)

    def _assess(self, run_id: str, evidence_id: str, definition: EvalVisualGraderDefinition, reviewed: bool) -> EvalAssessment:
        with self.writer.lock:
            run = self.reader.run(run_id)
            evidence = next((item for item in self.reader.evidence(run_id) if item["id"] == evidence_id), None)
            if run is None or run["id"] != run_id or evidence is None:
                raise EvalSuiteError("运行或观察记录不存在", 404)
            if set(definition) != EvalVisualGraderDefinition.__required_keys__ or not all(isinstance(v, str) and v.strip() for v in definition.values()):
                raise EvalSuiteError("评分器定义必须完整且无未知字段")
            trial = EvalRunEntity(run).trial(evidence["trial_id"])
            problems = self.reader.run_problems(run, self.reader.policy_sha256()) + self.reader.binding_problems(run, evidence)
            if reviewed:
                if not problems and definition["defect_code"] == "material_identity_overlay" and self.reader.verify_body_overlay_count(evidence, definition["measurement_id"]) is False:
                    problems.append("正文违规镜头计数与原始输出或计算定义不一致")
                result = EvalReviewedGraderValue(definition).grade(run, evidence, problems)
                implementation = EvalReviewedGraderValue
            else:
                measurement = self.reader.verify_photo_measurement(evidence, definition["measurement_id"]) if not problems else None
                result = EvalVisualGraderValue(definition).grade(evidence, problems, measurement)
                implementation = EvalVisualGraderValue
            source = self.reader.code_bytes(Path(inspect.getfile(implementation)).resolve())
            data: EvalAssessment = {"id": "", "run_id": run_id, "evidence_id": evidence_id, "created_at": self._now(),
                "kind": "reviewed_run" if reviewed else "regrade_existing_output", "target_rerun": False,
                "definition": deepcopy(definition), "definition_sha256": digest(definition), "trial_sha256": digest(trial),
                "policy_sha256": self.reader.policy_sha256(), "evidence_sha256": digest(evidence),
                "implementation_sha256": sha256(source).hexdigest(), "implementation_path": self.writer.implementation(source),
                "status": result["status"], "checks": result["checks"]}
            data["id"] = digest({k: v for k, v in data.items() if k != "id"})
            self.writer.assessment(data)
            return data
