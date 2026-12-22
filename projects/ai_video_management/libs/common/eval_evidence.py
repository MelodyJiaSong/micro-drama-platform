from __future__ import annotations

from typing import Any, Literal, TypedDict

EvidenceStatus = Literal["measured", "derived", "not_measured"]
CheckStatus = Literal["pass", "fail", "pending", "invalid", "not_applicable", "inconclusive"]
PHOTO_AREA_FORMULA = "(right-left)*(bottom-top)/(canvas_width*canvas_height)"
BODY_OVERLAY_COUNT_FORMULA = "len(unique(issues.shot where issue_code=material_identity_overlay and exception_applicable=false))"


class EvalEvidenceSource(TypedDict):
    id: str
    path: str
    sha256: str


class EvalObservation(TypedDict):
    id: str
    shots: list[str]
    statement: str
    viewer_effect: str
    issue_code: str | None
    source_id: str
    pointer: str
    observer: str
    observed_at: str | None


class EvalMeasurement(TypedDict):
    id: str
    name: str
    value: float | None
    unit: str
    status: EvidenceStatus
    method: str
    formula: str
    inputs: dict[str, Any]
    source_ids: list[str]
    limitations: list[str]


class EvalEvidence(TypedDict):
    id: str
    run_id: str
    trial_id: str
    run_revision: int
    output_source_id: str
    output_sha256: str
    recorded_at: str
    capture_mode: Literal["at_execution", "retrospective"]
    observations: list[EvalObservation]
    measurements: list[EvalMeasurement]
    sources: list[EvalEvidenceSource]
    notes: list[str]


class EvalVisualGraderDefinition(TypedDict):
    id: str
    version: str
    name: str
    focus_shot: str
    defect_code: str
    measurement_id: str
    description: str


class EvalEvidenceCheck(TypedDict):
    id: str
    name: str
    status: CheckStatus
    evidence: str


class AssessmentBinding(TypedDict, total=False):
    evidence_sha256: str
    policy_sha256: str
    trial_sha256: str


class EvalAssessment(AssessmentBinding):
    id: str
    run_id: str
    evidence_id: str
    created_at: str
    kind: str
    target_rerun: bool
    definition: EvalVisualGraderDefinition
    definition_sha256: str
    implementation_sha256: str
    implementation_path: str
    status: str
    checks: list[EvalEvidenceCheck]
