from copy import deepcopy
from pathlib import Path

from libs.application.dtos.motion__dto import MotionCdto
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter


class MotionCommand:
    def __init__(self, reader: CatalogReader, writer: CatalogWriter, mapper: CatalogMapper):
        self.reader = reader
        self.writer = writer
        self.mapper = mapper

    def register(self, plan_path: str) -> MotionCdto:
        plans = self.reader.read_json(plan_path)
        catalog = self.mapper.to_entity(self.reader.load())
        result = MotionCdto()
        for plan in plans:
            try:
                clip = catalog._clip(plan["clip_id"])
                if clip["status"] != "candidate":
                    raise ValueError("motion registration requires a candidate clip")
                if any(item["clip_id"] == clip["clip_id"] and item["model"] == plan["model"] for item in catalog.motions):
                    raise ValueError("motion already registered for clip and model")
                if not Path(plan["workspace"]).is_dir():
                    raise ValueError("motion workspace does not exist")
                for path in plan["artifacts"].values():
                    if not Path(path).exists():
                        raise ValueError(f"motion artifact does not exist: {path}")
                motion = catalog.add_motion({
                    "schema_version": 1,
                    "clip_id": clip["clip_id"],
                    "model": plan["model"],
                    "status": "raw",
                    "workspace": plan["workspace"],
                    "artifacts": plan["artifacts"],
                    "pipeline": plan["pipeline"],
                    "qc": {"automatic": "not_run", "visual": "pending", "evidence": []},
                })
                self._save(catalog)
                result.motion_ids.append(motion["motion_id"])
            except Exception as error:
                result.errors[str(plan.get("clip_id", "unknown"))] = str(error)
        return result

    def review(self, review_path: str) -> MotionCdto:
        reviews = self.reader.read_json(review_path)
        catalog = self.mapper.to_entity(self.reader.load())
        result = MotionCdto()
        for review in reviews:
            motion = None
            original = None
            try:
                motion = catalog._motion(review["motion_id"])
                original = deepcopy(motion)
                automatic = review.get("automatic", "not_run")
                visual = review.get("visual", "pending")
                if automatic not in ("not_run", "pass", "fail") or visual not in ("pending", "pass", "fail"):
                    raise ValueError("invalid motion QC status")
                if visual == "pass" and (not review.get("reviewer") or not review.get("reviewed_at")):
                    raise ValueError("visual pass requires reviewer and reviewed_at")
                evidence = [self._evidence(item) for item in review.get("evidence", [])]
                motion["qc"]["automatic"] = automatic
                motion["qc"]["visual"] = visual
                motion["qc"]["evidence"] = evidence
                eligible = review.get("eligible", True)
                if not isinstance(eligible, bool):
                    raise ValueError("eligible must be boolean")
                if automatic == "fail" or visual == "fail":
                    catalog.transition_motion(motion["motion_id"], "rejected", evidence)
                    self._save(catalog)
                elif eligible and automatic == "pass" and visual == "pass":
                    catalog.transition_motion(motion["motion_id"], "approved", evidence)
                    self._save(catalog)
                else:
                    if motion["status"] == "approved":
                        catalog.transition_motion(motion["motion_id"], "raw", [])
                    self._save(catalog)
                result.motion_ids.append(motion["motion_id"])
            except Exception as error:
                if motion is not None and original is not None:
                    motion.clear()
                    motion.update(original)
                result.errors[str(review.get("motion_id", "unknown"))] = str(error)
        return result

    def _evidence(self, item: dict) -> dict:
        path = Path(item["path"])
        if not path.is_file():
            raise ValueError(f"QC evidence does not exist: {path}")
        record = {"type": item["type"], "path": str(path), "sha256": self.reader.sha256(path)}
        if item.get("sha256") and item["sha256"].lower() != record["sha256"]:
            raise ValueError(f"QC evidence SHA mismatch: {path}")
        return record

    def _save(self, catalog) -> None:
        catalog.validate()
        self.writer.save(self.mapper.to_dao(catalog))
