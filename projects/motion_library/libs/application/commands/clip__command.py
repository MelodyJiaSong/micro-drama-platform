import json
from pathlib import Path
import shutil

from libs.application.dtos.clip__dto import ClipCdto
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.domain.value_objects.catalog__valueobject import pending_visual
from libs.infrastructure.clients.media__client import MediaClient
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter


class ClipCommand:
    def __init__(self, reader: CatalogReader, writer: CatalogWriter, mapper: CatalogMapper, media: MediaClient):
        self.reader = reader
        self.writer = writer
        self.mapper = mapper
        self.media = media

    def create(self, plan_path: str) -> ClipCdto:
        plans = self.reader.read_json(plan_path)
        result = ClipCdto()
        catalog = self.mapper.to_entity(self.reader.load())
        quarantine = self.writer.resolve("quarantine/clips")
        if quarantine.is_dir():
            for path in quarantine.iterdir():
                if path.is_dir() and path.name.startswith("clip_"):
                    catalog.reserve_clip_id(path.name)
        for plan in plans:
            clip = None
            try:
                source = catalog._source(plan["source_id"])
                review = source["visual_review"]
                if any(review[key] != "pass" for key in ("full_body", "occlusion", "stability")) or not review["evidence"]:
                    raise ValueError(f"source {source['source_id']} lacks visual approval")
                duration = source.get("technical", {}).get("duration")
                if duration is not None and plan["end_seconds"] > duration:
                    raise ValueError(f"clip end {plan['end_seconds']} exceeds source duration {duration}")
                clip = catalog.add_clip({
                    "schema_version": 1, "source_id": source["source_id"],
                    "start_seconds": plan["start_seconds"], "end_seconds": plan["end_seconds"],
                    "category": plan["category"], "tags": plan.get("tags", {}),
                    "participant_count": plan["participant_count"], "status": "pending_review",
                    "visual_review": pending_visual(), "origin": "pilot", "phases": plan.get("phases", []),
                    "conversion_recipe": {
                        "working_fps": 30, "rife": False, "mode": "rgbmocap_standard",
                        "source_fps": source.get("technical", {}).get("fps"),
                    },
                })
                output = self.writer.resolve(f"clips/{clip['clip_id']}/clip.mp4")
                self.media.cut(Path(source["media_path"]), output, clip["start_seconds"], clip["end_seconds"])
                catalog.update_clip(clip["clip_id"], media_path=str(output), sha256=self.reader.sha256(output))
                self._save(catalog)
                result.clip_ids.append(clip["clip_id"])
            except Exception as error:
                if clip is not None:
                    catalog.remove_clip(clip["clip_id"])
                    report = self.writer.write_bytes(
                        f"quarantine/clips/{clip['clip_id']}/create_error.json",
                        json.dumps({"plan": plan, "error": str(error)}, ensure_ascii=False, indent=2).encode("utf-8"),
                    )
                    result.errors[str(plan.get("source_id", "unknown"))] = f"{error}; quarantine: {report}"
                else:
                    result.errors[str(plan.get("source_id", "unknown"))] = str(error)
        return result

    def delete(self, clip_ids: list[str]) -> ClipCdto:
        result = ClipCdto()
        catalog = self.mapper.to_entity(self.reader.load())
        for clip_id in clip_ids:
            try:
                catalog.remove_clip(clip_id)
                self._save(catalog)
                for relative in (f"clips/{clip_id}", f"previews/{clip_id}", f"workspaces/{clip_id}", f"exports/{clip_id}", f"qc/{clip_id}"):
                    path = self.writer.resolve(relative)
                    if path.is_dir():
                        shutil.rmtree(path)
                result.clip_ids.append(clip_id)
            except Exception as error:
                result.errors[clip_id] = str(error)
        return result

    def probe(self) -> ClipCdto:
        catalog = self.mapper.to_entity(self.reader.load())
        result = ClipCdto()
        for clip in catalog.clips:
            if clip.get("origin") != "pilot" or not clip.get("media_path") or clip.get("status") == "rejected":
                continue
            try:
                probe_path = self.writer.resolve(f"previews/{clip['clip_id']}/probe.json")
                technical = self.media.probe(Path(clip["media_path"]), probe_path)
                sheet_path = self.writer.resolve(f"previews/{clip['clip_id']}/contact_sheet.jpg")
                if not sheet_path.is_file() or self.reader.sha256(Path(clip["media_path"])) != clip.get("sha256"):
                    self.media.contact_sheet(Path(clip["media_path"]), sheet_path, technical["duration"])
                catalog.update_clip(clip["clip_id"], technical=technical, probe_path=str(probe_path), contact_sheet_path=str(sheet_path))
                self._save(catalog)
                result.clip_ids.append(clip["clip_id"])
            except Exception as error:
                result.errors[clip["clip_id"]] = str(error)
        return result

    def review(self, review_path: str) -> ClipCdto:
        reviews = self.reader.read_json(review_path)
        catalog = self.mapper.to_entity(self.reader.load())
        result = ClipCdto()
        for review in reviews:
            visual = {key: review[key] for key in ("full_body", "occlusion", "stability", "reviewer", "reviewed_at", "evidence")}
            if any(visual[key] not in ("pass", "fail", "pending") for key in ("full_body", "occlusion", "stability")):
                raise ValueError("invalid clip visual status")
            passed = all(visual[key] == "pass" for key in ("full_body", "occlusion", "stability")) and visual["reviewer"] and visual["reviewed_at"] and visual["evidence"]
            failed = any(visual[key] == "fail" for key in ("full_body", "occlusion", "stability"))
            visual["evidence_sha256"] = self._evidence_hashes(visual["evidence"])
            status = "candidate" if passed else "rejected" if failed else "pending_review"
            catalog.update_clip(review["clip_id"], visual_review=visual, status=status, clip_report_path=review_path)
            result.clip_ids.append(review["clip_id"])
        self._save(catalog)
        return result

    def recipes(self) -> ClipCdto:
        catalog = self.mapper.to_entity(self.reader.load())
        result = ClipCdto()
        for clip in catalog.clips:
            if clip.get("origin") != "pilot" or clip.get("status") != "candidate":
                continue
            source = catalog._source(clip["source_id"])
            catalog.update_clip(clip["clip_id"], conversion_recipe={
                "working_fps": 30, "rife": False, "mode": "rgbmocap_standard",
                "source_fps": clip.get("technical", {}).get("fps", source.get("technical", {}).get("fps")),
            })
            result.clip_ids.append(clip["clip_id"])
        self._save(catalog)
        return result

    def _evidence_hashes(self, evidence: list[str]) -> dict[str, str]:
        hashes = {}
        for item in evidence:
            path = Path(item)
            if path.is_file():
                hashes[item] = self.reader.sha256(path)
        return hashes

    def _save(self, catalog) -> None:
        catalog.validate()
        self.writer.save(self.mapper.to_dao(catalog))
