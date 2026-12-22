from dataclasses import replace
from typing import Any

from libs.application.dtos.game_capture__dto import GameCaptureQdto
from libs.common.game_capture import CaptureDataError
from libs.domain.entities.game_capture__entity import GameCaptureEntity
from libs.infrastructure.daos.game_capture__dao import CastingDao, GameCaptureDao
from libs.infrastructure.readers.game_capture__reader import GameCaptureReader


class GameCaptureMapper:
    @staticmethod
    def portraits(casting: CastingDao) -> dict[str, Any]:
        return {**casting.index.model_dump(), "folder": casting.folder, "download": casting.download,
                "characters": casting.characters, "originals": casting.originals}

    @staticmethod
    def entity(data: GameCaptureDao) -> GameCaptureEntity:
        return GameCaptureEntity(data.scene.id, data.plan, data.register, data.fingerprint, data.issues)

    @classmethod
    def select(cls, reader: GameCaptureReader, drama: str, scene: str | None) -> GameCaptureDao:
        index = reader.catalog(drama)
        key = index.scenes[-1].id if scene is None else scene
        pos = next((i for i, s in enumerate(index.scenes) if s.id == key), -1)
        if pos < 0:
            raise CaptureDataError("没有登记该游戏场景。", 404)
        # An early catalogue entry must not make the review link unusable. Walk back
        # only over pending scenes, without rehashing every historical master video.
        fallback = None
        review_after = ""
        for earlier in reversed(index.scenes[:pos]):
            previous = reader.load(drama, index, earlier)
            status = cls.entity(previous).status
            if status == "approved":
                break
            if scene is not None:
                # Explicitly requested batches can be screened together. Every
                # intermediate scene must be listed and ready for human review.
                adjacent = scene == index.preview_scene and not review_after
                batch = scene in index.preview_scenes and (
                    not review_after or review_after in index.preview_scenes
                )
                if (adjacent or batch) and status == "review":
                    review_after = earlier.id
                    continue
                raise CaptureDataError(f"请先完成 {previous.scene.id} 的采集和人工审阅。", 409)
            fallback = previous
        return fallback or replace(reader.load(drama, index, index.scenes[pos]), review_after=review_after)

    @classmethod
    def project(cls, data: GameCaptureDao) -> GameCaptureQdto:
        entity = cls.entity(data)
        checks = [{**c.model_dump(), "count": len(entity.by_category(c.id)), "skip": entity.skipped.get(c.id, ""),
                   "covered": entity.covered(c.id),
                   "views": [{"subject": s, "seen": entity.views(c.id, s), "missing": entity.missing(c.id, s),
                              "reason": entity.view_limits.get(s, "") if entity.missing(c.id, s) else ""}
                             for s in c.subjects]}
                  for c in data.plan.checks]
        items: list[dict[str, Any]] = []
        batches = []
        for receipt in data.register.receipts:
            meta = receipt.manifest
            batches.append({"id": receipt.batch, "date": receipt.date, "source": meta.source,
                            "resume": meta.resume, "limits": meta.limits})
            for entry in meta.items:
                key = f"{receipt.batch}/{entry.id}"
                review = entity.latest.get(key)
                items.append({**entry.model_dump(), "id": key, "file": f"{receipt.batch}/{entry.file}",
                              "source": meta.source, "sha256": receipt.hashes[entry.file],
                              "kind": entity.checks[entry.category].kind, "issue": data.issues.get(key, ""),
                              "superseded": key not in entity.active, "decision": entity.decision(key),
                              "feedback": review.note if review else ""})
        items.sort(key=lambda item: entity.positions[item["id"]])
        samples = [{**s.model_dump(), "id": f"samples/{s.file}", "file": f"samples/{s.file}",
                    "kind": "image", "source": data.plan.sample_source, "issue": data.issues.get(f"samples/{s.file}", "")}
                   for s in data.plan.samples]
        casting = data.casting
        return GameCaptureQdto({
            **data.index.model_dump(), "scene": data.scene.model_dump(), "folder": data.relative,
            "start": data.plan.start, "stop": data.plan.stop, "place": data.scene.place or data.plan.place,
            "map_ref": data.plan.map_ref,
            "status": entity.status, "revision": data.revision, "checks": checks, "items": items, "samples": samples,
            "batches": batches, "next_batch": entity.next_batch, "gaps": entity.gaps, "blocked": entity.blocked,
            "review_after": data.review_after,
            "scene_note": entity.latest[""].note if "" in entity.latest else "",
            "history": [f.model_dump() for f in data.register.feedback],
            "guide": data.guide, "prompt": data.prompt, "pending": data.pending,
            "continuity": data.continuity.model_dump() if data.continuity else None,
            "continuity_issue": data.continuity_issue,
            "casting": cls.portraits(casting) if casting else None,
            "casting_issue": data.casting_issue,
        })
