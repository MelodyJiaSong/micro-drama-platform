from copy import deepcopy
import hashlib
import json
from typing import Any

from libs.common.constants import MOTION_STATUSES
from libs.common.record_schema import ID_KEYS, validate_evidence_records
from libs.domain.errors.catalog__error import CatalogConflictError, CatalogValidationError
from libs.domain.value_objects.catalog__valueobject import normalize_sha, normalize_url, require_keys
from libs.domain.value_objects.record_rules__valueobject import missing_approval_evidence, validate_clip, validate_motion, validate_source


class CatalogEntity:
    def __init__(self, sources=None, clips=None, motions=None):
        self.sources = deepcopy(sources or [])
        self.clips = deepcopy(clips or [])
        self.motions = deepcopy(motions or [])
        self._allocated_clip_ids = {item["clip_id"] for item in self.clips}
        self.validate()

    def validate(self) -> None:
        for kind, records in (("src", self.sources), ("clip", self.clips), ("motion", self.motions)):
            for item in records:
                require_keys(item, {ID_KEYS[kind]}, kind)
            ids = [item[ID_KEYS[kind]] for item in records]
            if len(ids) != len(set(ids)):
                raise CatalogConflictError(f"duplicate {kind} IDs")
        for source in self.sources:
            validate_source(source)
        for clip in self.clips:
            validate_clip(clip)
            self._source(clip["source_id"])
        for motion in self.motions:
            validate_motion(motion)
            clip = self._clip(motion["clip_id"])
            if motion["status"] == "approved" and clip["category"] == "pair" and not motion["artifacts"].get("shared_scene"):
                raise CatalogValidationError("approved pair motion requires a shared scene")
            if motion["status"] == "approved" and clip["category"] == "weapon" and not all(motion["artifacts"].get(key) for key in ("props", "grips")):
                raise CatalogValidationError("approved weapon motion requires props and grips")
            if motion["status"] == "approved" and motion["qc"].get("approval_fingerprint") != self._fingerprint(motion):
                raise CatalogValidationError("approved motion has stale evidence")

    def find_source(self, page_url: str = "", original_url: str = "", sha256: str = "") -> dict[str, Any] | None:
        page_url = normalize_url(page_url) if page_url else ""
        original_url = normalize_url(original_url) if original_url else ""
        sha256 = normalize_sha(sha256) if sha256 else ""
        for source in self.sources:
            urls = [(source["page_url"], source["original_url"])]
            urls.extend((alias.get("page_url", ""), alias.get("original_url", "")) for alias in source.get("aliases", []))
            if any(page_url and urls_page == page_url or original_url and urls_original == original_url for urls_page, urls_original in urls):
                return source
            if sha256 and source.get("sha256") == sha256:
                return source
        return None

    def merge_source(self, target_id: str, duplicate_id: str, alias: dict[str, Any]) -> None:
        target = self._source(target_id)
        duplicate = self._source(duplicate_id)
        target.setdefault("aliases", []).append(alias)
        self.sources.remove(duplicate)
        self.validate()

    def add_source(self, data: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        record = deepcopy(data)
        record["source_id"] = "src_0000"
        for key in ("page_url", "original_url"):
            record[key] = normalize_url(record[key])
        if "sha256" in record:
            record["sha256"] = normalize_sha(record["sha256"])
        validate_source(record)
        for existing in self.sources:
            same_url = any(record.get(key) and record[key] == existing.get(key) for key in ("page_url", "original_url"))
            if same_url:
                if record.get("sha256") and existing.get("sha256") and record["sha256"] != existing["sha256"]:
                    raise CatalogConflictError("source URL returned different content")
                return existing, False
            if record.get("sha256") and record["sha256"] == existing.get("sha256"):
                return existing, False
        record["source_id"] = self._next_id("src", self.sources)
        self.sources.append(record)
        return record, True

    def remove_source(self, source_id: str) -> None:
        if any(clip["source_id"] == source_id for clip in self.clips):
            raise CatalogConflictError("cannot remove source with clips")
        source = self._source(source_id)
        self.sources.remove(source)

    def update_source(self, source_id: str, **changes: Any) -> None:
        source = self._source(source_id)
        source.update(changes)
        if "page_url" in changes:
            source["page_url"] = normalize_url(source["page_url"])
        if "original_url" in changes:
            source["original_url"] = normalize_url(source["original_url"])
        if "sha256" in changes:
            source["sha256"] = normalize_sha(source["sha256"])
        self.validate()

    def add_clip(self, data: dict[str, Any]) -> dict[str, Any]:
        record = deepcopy(data)
        record["clip_id"] = self._next_id("clip", self.clips)
        validate_clip(record)
        self._source(record["source_id"])
        self.clips.append(record)
        self._allocated_clip_ids.add(record["clip_id"])
        return record

    def reserve_clip_id(self, clip_id: str) -> None:
        self._allocated_clip_ids.add(clip_id)

    def update_clip(self, clip_id: str, **changes: Any) -> None:
        clip = self._clip(clip_id)
        clip.update(changes)
        self.validate()

    def remove_clip(self, clip_id: str) -> None:
        if any(motion["clip_id"] == clip_id for motion in self.motions):
            raise CatalogConflictError("cannot remove clip with motions")
        clip = self._clip(clip_id)
        self.clips.remove(clip)

    def add_motion(self, data: dict[str, Any]) -> dict[str, Any]:
        record = deepcopy(data)
        record["motion_id"] = self._next_id("motion", self.motions)
        validate_motion(record)
        self._clip(record["clip_id"])
        self.motions.append(record)
        return record

    def transition_motion(self, motion_id: str, status: str, evidence: list[dict[str, Any]]) -> None:
        motion = self._motion(motion_id)
        if status not in MOTION_STATUSES:
            raise CatalogValidationError("unknown motion status")
        try:
            validate_evidence_records(evidence)
        except ValueError as error:
            raise CatalogValidationError(str(error)) from error
        if status == "approved":
            if motion["status"] not in ("raw", "cleaned") or not evidence:
                raise CatalogValidationError("approved requires current evidence")
            if motion["qc"]["automatic"] != "pass" or motion["qc"]["visual"] != "pass":
                raise CatalogValidationError("approved requires automatic and visual pass")
            if missing_approval_evidence(motion["qc"]["evidence"] + evidence):
                raise CatalogValidationError("approved requires Blender reimport and dual-screen visual evidence")
        for item in evidence:
            if item not in motion["qc"]["evidence"]:
                motion["qc"]["evidence"].append(item)
        motion["status"] = status
        if status == "approved":
            motion["qc"]["approval_fingerprint"] = self._fingerprint(motion)
        else:
            motion["qc"].pop("approval_fingerprint", None)
        self.validate()

    def _fingerprint(self, motion: dict[str, Any]) -> str:
        clip = self._clip(motion["clip_id"])
        source = self._source(clip["source_id"])
        motion_data = deepcopy(motion)
        motion_data.pop("status")
        motion_data["qc"].pop("approval_fingerprint", None)
        payload = json.dumps({"source": source, "clip": clip, "motion": motion_data}, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def _next_id(self, prefix: str, records: list[dict[str, Any]]) -> str:
        key = ID_KEYS[prefix]
        allocated = {item[key] for item in records}
        if prefix == "src":
            allocated.update(alias["source_id"] for source in self.sources for alias in source.get("aliases", []) if "source_id" in alias)
        if prefix == "clip":
            allocated.update(self._allocated_clip_ids)
        numbers = [int(item.rsplit("_", 1)[1]) for item in allocated]
        return f"{prefix}_{max(numbers, default=0) + 1:04d}"

    def _source(self, source_id: str) -> dict[str, Any]:
        return next((item for item in self.sources if item["source_id"] == source_id), None) or self._missing("source", source_id)

    def _clip(self, clip_id: str) -> dict[str, Any]:
        return next((item for item in self.clips if item["clip_id"] == clip_id), None) or self._missing("clip", clip_id)

    def _motion(self, motion_id: str) -> dict[str, Any]:
        return next((item for item in self.motions if item["motion_id"] == motion_id), None) or self._missing("motion", motion_id)

    @staticmethod
    def _missing(kind: str, value: str):
        raise CatalogConflictError(f"unknown {kind}: {value}")
