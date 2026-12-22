from __future__ import annotations

from typing import Any, Literal, TypedDict

EvalSplit = Literal["development", "holdout", "regression"]
GraderKind = Literal["contains", "not_contains", "exact", "line_count", "json_keys", "artifact_exists", "manual", "model"]


PLAN = "shot-plan-shape-v1"
PLAN_GRADER = "json-plan"
PLAN_RULE = "shots,duration"
PLAN_INPUT = "返回一个 JSON 对象，包含 shots 数组和 duration 字段，不要 Markdown 围栏。"
PLAN_SCOPE = "仅验证提交文本是 JSON 对象、shots 为数组且存在 duration 键。不验证时长值、镜头内容或生成来源。"

class CaseOptions(TypedDict, total=False):
    assertion: str


class EvalCase(CaseOptions):
    id: str
    name: str
    input: str
    reference: str
    tags: list[str]
    split: EvalSplit
    grader_ids: list[str]


class EvalDataset(TypedDict):
    id: str
    name: str
    description: str
    version: str
    cases: list[EvalCase]


class CalibrationSample(TypedDict):
    id: str
    output: str
    reference: str
    expected_pass: bool
    observed_score: float | None
    evidence: str


class EvalGrader(TypedDict):
    id: str
    name: str
    kind: GraderKind
    rule: str
    rubric: str
    threshold: float
    weight: float
    critical: bool
    calibration: list[CalibrationSample]


class EvalTarget(TypedDict):
    id: str
    name: str
    version: str
    provider: str
    model: str
    prompt: str
    tools: list[str]
    parameters: dict[str, Any]
    notes: str


class EvalWorkspace(TypedDict):
    revision: int
    datasets: list[EvalDataset]
    targets: list[EvalTarget]
    graders: list[EvalGrader]


class EvalJudgement(TypedDict):
    grader_id: str
    status: str
    score: float | None
    evidence: str
    reviewer: str


class EvalTrial(TypedDict):
    id: str
    case_id: str
    attempt: int
    status: str
    output: str | None
    trace: str
    artifacts: list[str]
    latency_ms: float | None
    cost: float | None
    error: str
    judgements: list[EvalJudgement]


class RunOptions(TypedDict, total=False):
    policy_sha256: str
    task: str


class EvalRun(RunOptions):
    id: str
    name: str
    revision: int
    created_at: str
    updated_at: str
    status: str
    dataset: EvalDataset
    target: EvalTarget
    graders: list[EvalGrader]
    fingerprint: str
    split: str
    repetitions: int
    pass_threshold: float
    trials: list[EvalTrial]


def starter_workspace() -> EvalWorkspace:
    return {
        "revision": 0,
        "datasets": [{
            "id": "starter", "name": "短剧与 Agent 入门案例集", "version": "1",
            "description": "可编辑的任务示例；没有预生成输出或评测分数。保留测试集用于最终验证，不用于反复调 prompt。",
            "cases": [
                {"id": "dialogue", "name": "六句争执对白", "input": "A 不知道 B 已经辞职。两人在办公室争执。写 6 句对白，每句单独一行。",
                 "reference": "可以有多种合格答案。A 不应提前知道 B 已辞职，争执原因应清楚。", "tags": ["对白", "人物信息"],
                 "split": "development", "grader_ids": ["six-lines", "knowledge", "clarity"]},
                {"id": "shot-json", "assertion": PLAN, "name": "结构化剪辑方案", "input": PLAN_INPUT,
                 "reference": "", "tags": ["格式", "边界"], "split": "holdout", "grader_ids": [PLAN_GRADER]},
            ],
        }],
        "targets": [],
        "graders": [
            {"id": "six-lines", "name": "恰好六句", "kind": "line_count", "rule": "6", "rubric": "忽略空行，恰好六个非空行。", "threshold": 1, "weight": 1, "critical": False, "calibration": []},
            {"id": "knowledge", "name": "人物信息一致", "kind": "model", "rule": "", "rubric": "逐句检查 A 是否泄露其不知道的辞职信息。指出角色、原句和判断依据；不能只做关键词匹配。", "threshold": 1, "weight": 2, "critical": True, "calibration": []},
            {"id": "clarity", "name": "冲突表达清楚", "kind": "manual", "rule": "", "rubric": "读者能从对白理解双方在争什么。指出具体句子，合格为 1，不合格为 0。", "threshold": 1, "weight": 1, "critical": False, "calibration": []},
            {"id": PLAN_GRADER, "name": "剪辑 JSON 必需字段", "kind": "json_keys", "rule": PLAN_RULE, "rubric": PLAN_SCOPE, "threshold": 1, "weight": 1, "critical": True, "calibration": []},
        ],
    }
