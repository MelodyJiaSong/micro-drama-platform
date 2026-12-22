from __future__ import annotations

from dataclasses import dataclass

from libs.common.eval_evidence import EvalEvidence, EvalVisualGraderDefinition
from libs.common.eval_suite import EvalRun


@dataclass(frozen=True)
class EvalReviewedGraderValue:
    definition: EvalVisualGraderDefinition

    def grade(self, run: EvalRun, evidence: EvalEvidence, source_problems: list[str]) -> dict:
        trial = next(t for t in run["trials"] if t["id"] == evidence["trial_id"])
        kinds = {item["id"]: item["kind"] for item in run["graders"]}
        opinions = [j for j in trial["judgements"] if kinds.get(j["grader_id"]) in {"manual", "model"}
                    and j["score"] is not None and j["reviewer"].strip() and j["evidence"].strip()]
        checks = []
        if self.definition["defect_code"] == "material_identity_overlay":
            values = {m["id"]: m["value"] for m in evidence["measurements"]}
            count = values.get(self.definition["measurement_id"])
            if count and any(j["status"] == "pass" for j in opinions):
                source_problems = [*source_problems, "报告列出正文违规，验收却判通过，需核对矛盾。"]
            if count is not None and not source_problems:
                checks.append({"id": "count", "name": "原报告计数", "status": "pass",
                               "evidence": f"原报告标记 {int(count)} 个正文违规镜头。仅复核报告计数。"})
            if values.get("full_temporal_coverage") != 1:
                checks.append({"id": "coverage", "name": "完整性", "status": "inconclusive",
                               "evidence": "未证明完整观看，不能推断全片无违规。"})
        if source_problems:
            return {"status": "invalid", "checks": [{"id": "sources", "name": "证据一致性", "status": "invalid",
                    "evidence": "；".join(source_problems)}]}
        checks.append({"id": "opinions", "name": "语义验收", "status": "inconclusive",
                       "evidence": f"收到 {len(opinions)} 项人工或模型意见。未独立证明画面语义，意见不参与自动判定。"})
        return {"status": "inconclusive", "checks": checks}
