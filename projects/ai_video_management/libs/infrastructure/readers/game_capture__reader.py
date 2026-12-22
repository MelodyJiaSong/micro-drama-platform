from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import TypeVar

from pydantic import ValidationError

from libs.common.drama_ref import drama_depth
from libs.common.drama_layout import characters_dir
from libs.common.episode_workflow import WORKFLOW_MARKER, WORKFLOW_ID
from libs.common.game_capture import (
    Batch, CAPTURE_INDEX, CAPTURE_KEY, CaptureDataError, CaptureIndex, CapturePlan,
    CastingIndex, Continuity, LEDGER, Receipt, Record, Register, Scene,
)
from libs.infrastructure.daos.game_capture__dao import CastingDao, GameCaptureDao
from libs.infrastructure.readers.capture_media__reader import CaptureMediaReader

T = TypeVar("T", bound=Record)


class GameCaptureReader:
    def __init__(self, repo_root: Path) -> None:
        self.root = repo_root.resolve()
        self.media = CaptureMediaReader(self.root)

    def _text(self, path: Path) -> str:
        self.media.safe(path)
        if not path.is_file():
            raise CaptureDataError(f"未找到 {path.name}", 404)
        try:
            return path.read_text(encoding="utf-8-sig")
        except (UnicodeError, OSError) as exc:
            raise CaptureDataError(f"无法读取 {path.name}，请保存为 UTF-8。") from exc

    def _record(self, path: Path, model: type[T]) -> T:
        try:
            return model.model_validate_json(self._text(path))
        except ValidationError as exc:
            first = exc.errors(include_input=False)[0]
            key = ".".join(str(p) for p in first["loc"])
            raise CaptureDataError(f"{path.name} 的 {key or 'JSON'} 格式有误 · {first['msg']}") from exc

    def catalog(self, drama: str) -> CaptureIndex:
        if not re.fullmatch(r"ai_videos/[a-z0-9][a-z0-9_-]*(/[a-z0-9][a-z0-9_-]*)?", drama):
            raise CaptureDataError("剧目录无效", 404)
        base = self.media.safe(self.root / drama)
        parts = drama.split("/")
        if drama_depth(self.root, parts) != len(parts) or (base / "OBSOLETE.md").exists():
            raise CaptureDataError("请指定在用的剧目录", 404)
        try:
            config = json.loads(self._text(base / WORKFLOW_MARKER))
        except ValueError as exc:
            raise CaptureDataError("工作流配置无法读取") from exc
        if not isinstance(config, dict) or config.get("workflow") != WORKFLOW_ID or config.get(CAPTURE_KEY) != CAPTURE_INDEX:
            raise CaptureDataError("这部剧未启用游戏取材", 404)
        catalog = self._record(base / CAPTURE_INDEX, CaptureIndex)
        if any(s.id != f"G{i:03d}" for i, s in enumerate(catalog.scenes, 1)):
            raise CaptureDataError("场景须依次登记为 G001、G002…")
        return catalog

    def _continuity(self, folder: Path, register: Register) -> Continuity | None:
        path = folder / "continuity.json"
        if not path.exists():
            return None
        data = self._record(path, Continuity)
        receipt = next((r for r in register.receipts if r.batch == data.batch), None)
        if not receipt:
            raise CaptureDataError("动作对照缺少对应的实录批次。")
        entries = {e.id: e for e in receipt.manifest.items}
        if data.adaptation and not data.adaptation.links.keys() <= entries.keys():
            raise CaptureDataError("试片引用了未登记的素材。")
        for key, action in data.actions.items():
            entry = entries.get(key)
            if not entry or entry.category != "motion" or entry.end_ms is None:
                raise CaptureDataError("动作对照缺少对应的动作片段。")
            last = -1
            for moment in action.moments:
                if moment.at_ms <= last or not any(
                    e.category == "record" and e.at_ms <= moment.at_ms < (e.end_ms or 0)
                    for e in entries.values()
                ):
                    raise CaptureDataError("动作对照的帧序或实录时码不合法。")
                last = moment.at_ms
                if self.media.issue(folder / "continuity" / data.batch / moment.file, moment.sha256):
                    raise CaptureDataError(f"动作对照图 {moment.file} 已改变或不可读。")
        return data

    def casting(self, drama: str, scene: str) -> CastingDao | None:
        characters = characters_dir(self.root / drama)
        base = characters / "_internal" / "casting" / scene
        if not (base / "index.json").is_file():
            return None
        index = self._record(base / "index.json", CastingIndex)
        if index.scene != scene:
            raise CaptureDataError("试镜表与当前场号不符。")
        folder = self.media.safe(base / index.edition)
        ids = [role.character for role in index.roles]
        codes = [o.code for role in index.roles for o in role.options]
        if len(set(ids)) != len(ids) or len(set(codes)) != len(codes):
            raise CaptureDataError("试镜表含重复人物或编号。")
        originals = {}
        for role in index.roles:
            existing = self.media.safe(characters / role.character / f"{role.character}.png")
            if existing.is_file():
                originals[role.character] = self.media.digest(existing)
            for option in role.options:
                if self.media.issue(folder / f"{option.code}.png", option.sha256):
                    raise CaptureDataError(f"{option.code} 的试镜原图已改变或缺失。")
        bundle = self.media.safe(folder / f"{scene}-cast.zip")
        return CastingDao(index, characters.relative_to(self.root).as_posix(),
                          folder.relative_to(self.root).as_posix(),
                          bundle.name if bundle.is_file() else "", originals)

    def load(self, drama: str, index: CaptureIndex, scene: Scene) -> GameCaptureDao:
        base = (self.root / drama / CAPTURE_INDEX).parent
        folder = self.media.safe(base / scene.id)
        plan = self._record(folder / "plan.json", CapturePlan)
        register_file = self.media.safe(folder / LEDGER)
        register = self._record(register_file, Register) if register_file.exists() else Register()
        problems: dict[str, str] = {}
        for i, record in enumerate(register.receipts, 1):
            if record.batch != f"r{i:02d}" or record.manifest.scene != scene.id:
                raise CaptureDataError("入库记录与场景或轮次不符")
            for item in record.manifest.items:
                issue = self.media.issue(folder / record.batch / item.file, record.hashes.get(item.file, ""))
                if issue:
                    problems[f"{record.batch}/{item.id}"] = issue
        for sample in plan.samples:
            issue = self.media.issue(folder / "samples" / sample.file, sample.sha256)
            if issue:
                problems[f"samples/{sample.file}"] = issue
        content = [drama, index.game, index.edition, scene.model_dump(), plan.model_dump(exclude={"samples", "sample_source"}),
                   [r.model_dump() for r in register.receipts]]
        fingerprint = hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()
        revision = hashlib.sha256((fingerprint + register.model_dump_json() + json.dumps(problems)).encode()).hexdigest()
        guide = self._text(base.parent / "README.md")
        prompt = self._text(base.parent / "采集提示词.md")
        pending = folder / f"r{len(register.receipts)+1:02d}" / "manifest.json"
        try:
            ready = self.media.safe(pending).is_file() if pending.parent.exists() else False
        except (CaptureDataError, OSError):
            # A bad incoming directory cannot block reading the last accepted batch.
            ready = False
        # Regenerating a still strip never changes the review fingerprint of the original play.
        continuity = None
        warning = ""
        try:
            continuity = self._continuity(folder, register)
        except (OSError, CaptureDataError) as exc:
            warning = f"动作与试片对照暂不可用。{exc}"
        casting = None
        casting_issue = ""
        try:
            casting = self.casting(drama, scene.id)
        except (OSError, CaptureDataError) as exc:
            casting_issue = f"人物试镜暂不可用。{exc}"
        return GameCaptureDao(folder, folder.relative_to(self.root).as_posix(), index, scene, plan,
                              register, problems, revision, fingerprint, guide, prompt,
                              ready, continuity, warning, casting, casting_issue)

    def prepare(self, data: GameCaptureDao, batch: str, date: str) -> Receipt:
        folder = self.media.safe(data.folder / batch)
        manifest = self._record(folder / "manifest.json", Batch)
        if manifest.scene != data.scene.id:
            raise CaptureDataError("清单的场景与当前场景不符")
        kinds = {c.id: c.kind for c in data.plan.checks}
        hashes: dict[str, str] = {}
        inspected: set[tuple[str, str]] = set()
        for item in manifest.items:
            if item.category not in kinds:
                raise CaptureDataError(f"{item.id} 未匹配本场采集类别")
            kind = kinds[item.category]
            if item.focus is not None or (item.file, kind) not in inspected:
                hashes[item.file] = self.media.inspect(folder / item.file, kind, item.focus)
                inspected.add((item.file, kind))
        return Receipt(batch=batch, date=date, manifest=manifest, hashes=hashes)
