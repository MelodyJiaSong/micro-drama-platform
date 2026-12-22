from __future__ import annotations

from dataclasses import dataclass

from libs.common.eval_evidence import EvalEvidence, EvalVisualGraderDefinition


@dataclass(frozen=True)
class EvalVisualGraderValue:
    definition: EvalVisualGraderDefinition

    def grade(self, evidence: EvalEvidence, source_problems: list[str], measurement_verified: bool | None) -> dict:
        checks = []
        if source_problems or measurement_verified is False:
            return {"status": "invalid", "checks": [{"id": "sources", "name": "来源与测量", "status": "invalid",
                    "evidence": "；".join(source_problems) or "无法从原图复算照片面积。"}]}
        if measurement_verified:
            item = next(m for m in evidence["measurements"] if m["id"] == self.definition["measurement_id"])
            w, h = item["inputs"]["canvas_size"]
            if w * 16 != h * 9:
                return {"status": "not_applicable", "checks": [{"id": "scope", "name": "画幅", "status": "not_applicable",
                        "evidence": f"实测画布 {w}×{h}，仅适用于 9:16。"}]}
            checks.append({"id": "area", "name": "照片矩形面积", "status": "pass",
                           "evidence": f"像素匹配，矩形占画布 {item['value']:.2%}。仅限所附图像。"})
        else:
            checks.append({"id": "area", "name": "照片矩形面积", "status": "inconclusive", "evidence": "缺少可复核的面积或画幅。"})
        shot = self.definition["focus_shot"]
        focused = [item for item in evidence["observations"] if shot in item["shots"]]
        matches = sum(item["issue_code"] == self.definition["defect_code"] for item in focused)
        checks.append({"id": "detection", "name": "审查输出", "status": "inconclusive",
                       "evidence": f"原文中 {len(focused)} 条观察标有 {shot}，其中 {matches} 条带目标代码。字段有无不能证明语义正确或吸引力。"})
        return {"status": "inconclusive", "checks": checks}
