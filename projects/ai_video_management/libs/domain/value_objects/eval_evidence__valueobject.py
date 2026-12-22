from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from libs.common.eval_evidence import EvalEvidence, EvalEvidenceSource, EvalObservation, EvalMeasurement
from libs.domain.errors.eval_suite__error import EvalSuiteError


@dataclass(frozen=True)
class EvalEvidenceValue:
    data: EvalEvidence

    def validate(self) -> None:
        data = self.data
        if set(data) != EvalEvidence.__required_keys__:
            raise EvalSuiteError("证据记录字段不完整或包含未支持字段")
        for collection, schema in ((data["sources"], EvalEvidenceSource), (data["observations"], EvalObservation), (data["measurements"], EvalMeasurement)):
            if any(set(item) != schema.__required_keys__ for item in collection):
                raise EvalSuiteError("来源、观察或测量包含缺失/未支持字段")
        if data["capture_mode"] not in {"at_execution", "retrospective"}:
            raise EvalSuiteError("必须明确观察记录是运行时采集还是事后补录")
        for collection in (data["sources"], data["observations"], data["measurements"]):
            ids = [item["id"] for item in collection]
            if len(ids) != len(set(ids)):
                raise EvalSuiteError("同类证据ID不能重复")
        sources = {source["id"] for source in data["sources"]}
        if data["output_source_id"] not in sources:
            raise EvalSuiteError("必须明确绑定本trial原始输出的来源")
        for source in data["sources"]:
            if len(source["sha256"]) != 64 or any(char not in "0123456789abcdef" for char in source["sha256"]):
                raise EvalSuiteError("来源必须绑定完整SHA256")
        for item in data["observations"]:
            if not isinstance(item["shots"], list) or not all(isinstance(shot, str) for shot in item["shots"]):
                raise EvalSuiteError("镜头必须是字符串列表")
            if item["source_id"] not in sources or not item["statement"].strip() or not item["observer"].strip():
                raise EvalSuiteError("观察必须有原文、观察者及有效来源")
        for item in data["measurements"]:
            if not item["unit"] or not item["method"] or not set(item["source_ids"]).issubset(sources):
                raise EvalSuiteError("测量必须有单位、方法和有效来源")
            if item["status"] == "not_measured":
                if item["value"] is not None or not item["limitations"]:
                    raise EvalSuiteError("未测项必须为空值并说明原因，不能填0")
            elif item["status"] in {"measured", "derived"}:
                if type(item["value"]) not in (int, float) or not isfinite(item["value"]) or not item["source_ids"]:
                    raise EvalSuiteError("已测项必须有有限数值及来源")
                if item["status"] == "derived" and not item["formula"]:
                    raise EvalSuiteError("推导值必须明确公式")
            else:
                raise EvalSuiteError("未知测量状态")
