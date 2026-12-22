import math
import re

SOURCE_KEYS = {"schema_version", "source_id", "page_url", "original_url", "title", "creator", "license", "license_url", "retrieved_at", "original_response_path", "attribution_path", "media_path", "sha256", "bytes", "technical", "visual_review", "aliases", "probe_path", "contact_sheet_path", "download_receipt_path"}
CLIP_KEYS = {"schema_version", "clip_id", "source_id", "start_seconds", "end_seconds", "category", "tags", "participant_count", "status", "visual_review", "origin", "phases", "media_path", "sha256", "clip_report_path", "technical", "probe_path", "contact_sheet_path", "conversion_recipe"}
CLIP_OPTIONAL = {"phases", "media_path", "sha256", "clip_report_path", "technical", "probe_path", "contact_sheet_path", "conversion_recipe"}
MOTION_KEYS = {"schema_version", "motion_id", "clip_id", "model", "status", "workspace", "artifacts", "pipeline", "qc"}
VISUAL_KEYS = {"full_body", "occlusion", "stability", "reviewer", "reviewed_at", "evidence", "evidence_sha256"}
VISUAL_REQUIRED = {"full_body", "occlusion", "stability", "reviewer", "reviewed_at", "evidence"}
QC_KEYS = {"automatic", "visual", "evidence", "approval_fingerprint"}
ARTIFACT_KEYS = {"fbx", "blend", "preview", "contacts", "source", "native", "in_place", "shared_scene", "props", "grips"}
PIPELINE_KEYS = {"engine", "model", "version", "parameters"}
TECHNICAL_KEYS = {"container", "codec", "width", "height", "fps", "duration", "frames"}
RECIPE_KEYS = {"working_fps", "rife", "mode", "source_fps"}
EVIDENCE_KEYS = {"type", "path", "sha256"}
EVIDENCE_TYPES = {"blender_reimport", "dual_screen_visual", "automatic_qc", "contact_review", "sequence_review", "other"}
ID_KEYS = {"src": "source_id", "clip": "clip_id", "motion": "motion_id"}
REQUIRED = {
    "sources": {"schema_version", "source_id", "page_url", "original_url", "title", "creator", "license", "retrieved_at", "visual_review"},
    "clips": CLIP_KEYS - CLIP_OPTIONAL,
    "motions": MOTION_KEYS,
}


def validate_visual_fields(value: dict) -> None:
    if not isinstance(value, dict) or not VISUAL_REQUIRED.issubset(value) or not set(value).issubset(VISUAL_KEYS):
        raise ValueError("invalid visual_review")
    if not isinstance(value["evidence"], list):
        raise ValueError("visual_review.evidence must be an array")
    if "evidence_sha256" in value and not isinstance(value["evidence_sha256"], dict):
        raise ValueError("visual_review.evidence_sha256 must be an object")


def validate_technical_fields(value: dict) -> None:
    if not isinstance(value, dict) or not set(value).issubset(TECHNICAL_KEYS):
        raise ValueError("invalid technical")
    if "duration" in value and (isinstance(value["duration"], bool) or not isinstance(value["duration"], (int, float)) or not math.isfinite(value["duration"])):
        raise ValueError("technical.duration must be finite numeric")
    for key in ("width", "height"):
        if key in value and (isinstance(value[key], bool) or not isinstance(value[key], int)):
            raise ValueError(f"technical.{key} must be integer")
    if "frames" in value and value["frames"] is not None and (isinstance(value["frames"], bool) or not isinstance(value["frames"], int)):
        raise ValueError("technical.frames must be integer or null")


def validate_source_fields(record: dict) -> None:
    for key in ("page_url", "title", "creator", "license", "retrieved_at"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f"source.{key} must be a non-empty string")
    if not isinstance(record.get("original_url"), str):
        raise ValueError("source.original_url must be a string")
    if "sha256" in record and record["sha256"] and not re.fullmatch(r"[0-9a-fA-F]{64}", record["sha256"]):
        raise ValueError("invalid source SHA-256")
    if "aliases" in record and not isinstance(record["aliases"], list):
        raise ValueError("source.aliases must be an array")
    validate_visual_fields(record["visual_review"])
    if "technical" in record:
        validate_technical_fields(record["technical"])


def validate_evidence_records(records: list) -> None:
    if not isinstance(records, list):
        raise ValueError("qc.evidence must be an array")
    for record in records:
        if not isinstance(record, dict) or set(record) != EVIDENCE_KEYS or record["type"] not in EVIDENCE_TYPES:
            raise ValueError("invalid QC evidence record")
        if not isinstance(record["path"], str) or not re.fullmatch(r"[0-9a-fA-F]{64}", record["sha256"]):
            raise ValueError("invalid QC evidence path or SHA-256")


def validate_catalog_structure(payload: dict) -> None:
    if set(payload) != {"schema_version", "sources", "clips", "motions"} or type(payload["schema_version"]) is not int or payload["schema_version"] != 1:
        raise ValueError("invalid catalog envelope")
    for group, keys in (("sources", SOURCE_KEYS), ("clips", CLIP_KEYS), ("motions", MOTION_KEYS)):
        for record in payload[group]:
            if not isinstance(record, dict) or not REQUIRED[group].issubset(record) or not set(record).issubset(keys):
                raise ValueError(f"invalid {group} record")
            if group == "sources":
                validate_source_fields(record)
            if group == "clips":
                validate_visual_fields(record["visual_review"])
                if "technical" in record:
                    validate_technical_fields(record["technical"])
                if "conversion_recipe" in record and (not isinstance(record["conversion_recipe"], dict) or not set(record["conversion_recipe"]).issubset(RECIPE_KEYS)):
                    raise ValueError("invalid conversion_recipe")
            if group == "motions":
                _strict_nested(record["qc"], QC_KEYS, "qc", required=False)
                if not {"automatic", "visual", "evidence"}.issubset(record["qc"]):
                    raise ValueError("invalid qc")
                validate_evidence_records(record["qc"]["evidence"])
                _strict_nested(record["artifacts"], ARTIFACT_KEYS, "artifacts", required=False)
                _strict_nested(record["pipeline"], PIPELINE_KEYS, "pipeline")


def _strict_nested(record: dict, keys: set[str], name: str, required: bool = True) -> None:
    if not isinstance(record, dict) or not set(record).issubset(keys) or (required and set(record) != keys):
        raise ValueError(f"invalid {name}")
