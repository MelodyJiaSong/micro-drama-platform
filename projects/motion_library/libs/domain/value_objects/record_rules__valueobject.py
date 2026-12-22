from typing import Any

from libs.common.constants import CATEGORIES, MODELS, MOTION_STATUSES, VISUAL_STATUSES
from libs.common.record_schema import (
    ARTIFACT_KEYS, CLIP_KEYS, CLIP_OPTIONAL, MOTION_KEYS, PIPELINE_KEYS, QC_KEYS, SOURCE_KEYS, TECHNICAL_KEYS,
    VISUAL_KEYS, VISUAL_REQUIRED, validate_evidence_records, validate_source_fields, validate_technical_fields,
    validate_visual_fields,
)
from libs.domain.errors.catalog__error import CatalogValidationError
from libs.domain.value_objects.catalog__valueobject import reject_unknown, require_keys, valid_id, validate_interval


def _domain_check(function, value) -> None:
    try:
        function(value)
    except ValueError as error:
        raise CatalogValidationError(str(error)) from error


def validate_visual(value: dict[str, Any]) -> None:
    reject_unknown(value, VISUAL_KEYS, "visual_review")
    require_keys(value, VISUAL_REQUIRED, "visual_review")
    if any(value[key] not in VISUAL_STATUSES for key in ("full_body", "occlusion", "stability")):
        raise CatalogValidationError("invalid visual review status")
    _domain_check(validate_visual_fields, value)


def validate_source(record: dict[str, Any]) -> None:
    reject_unknown(record, SOURCE_KEYS, "source")
    require_keys(record, {"schema_version", "source_id", "page_url", "original_url", "title", "creator", "license", "retrieved_at", "visual_review"}, "source")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1 or not valid_id(record["source_id"], "src"):
        raise CatalogValidationError("invalid source identity")
    if "technical" in record:
        reject_unknown(record["technical"], TECHNICAL_KEYS, "technical")
    validate_visual(record["visual_review"])
    _domain_check(validate_source_fields, record)


def validate_clip(record: dict[str, Any]) -> None:
    reject_unknown(record, CLIP_KEYS, "clip")
    require_keys(record, CLIP_KEYS - CLIP_OPTIONAL, "clip")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1 or not valid_id(record["clip_id"], "clip") or record["category"] not in CATEGORIES:
        raise CatalogValidationError("invalid clip identity or category")
    if not isinstance(record["tags"], dict):
        raise CatalogValidationError("clip tags must be an object")
    if "technical" in record:
        _domain_check(validate_technical_fields, record["technical"])
    validate_interval(record["start_seconds"], record["end_seconds"])
    if isinstance(record["participant_count"], bool) or not isinstance(record["participant_count"], int) or record["participant_count"] < 1:
        raise CatalogValidationError("invalid participant count")
    validate_visual(record["visual_review"])


def missing_approval_evidence(records: list[dict[str, Any]]) -> set[str]:
    types = {record["type"] for record in records if isinstance(record, dict)}
    return {"blender_reimport", "dual_screen_visual"} - types


def validate_motion(record: dict[str, Any]) -> None:
    reject_unknown(record, MOTION_KEYS, "motion")
    require_keys(record, MOTION_KEYS, "motion")
    reject_unknown(record["qc"], QC_KEYS, "qc")
    require_keys(record["qc"], {"automatic", "visual", "evidence"}, "qc")
    reject_unknown(record["artifacts"], ARTIFACT_KEYS, "artifacts")
    reject_unknown(record["pipeline"], PIPELINE_KEYS, "pipeline")
    require_keys(record["pipeline"], PIPELINE_KEYS, "pipeline")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1 or not valid_id(record["motion_id"], "motion"):
        raise CatalogValidationError("invalid motion identity")
    if record["model"] not in MODELS or record["status"] not in MOTION_STATUSES:
        raise CatalogValidationError("invalid motion model or status")
    if record["qc"]["visual"] not in VISUAL_STATUSES:
        raise CatalogValidationError("invalid motion visual QC")
    _domain_check(validate_evidence_records, record["qc"]["evidence"])
    if record["status"] == "approved" and (
        record["qc"]["automatic"] != "pass" or record["qc"]["visual"] != "pass" or missing_approval_evidence(record["qc"]["evidence"])
    ):
        raise CatalogValidationError("approved requires automatic, Blender reimport and dual-screen visual evidence")
