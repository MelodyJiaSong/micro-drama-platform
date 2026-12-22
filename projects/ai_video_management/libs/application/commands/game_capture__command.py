from datetime import datetime, timezone

from libs.application.dtos.game_capture__dto import GameCaptureCdto, GameCaptureQdto
from libs.application.mappers.game_capture__mapper import GameCaptureMapper
from libs.common.game_capture import CaptureDataError, Feedback
from libs.infrastructure.readers.game_capture__reader import GameCaptureReader
from libs.infrastructure.writers.game_capture__writer import GameCaptureWriter


class GameCaptureCommand:
    def __init__(self, reader: GameCaptureReader, writer: GameCaptureWriter) -> None:
        self.reader = reader
        self.writer = writer

    def change(self, request: GameCaptureCdto) -> GameCaptureQdto:
        with self.writer.lock:
            data = GameCaptureMapper.select(self.reader, request.drama, request.scene)
            if request.revision != data.revision:
                raise CaptureDataError("素材或审阅结论已更新，请刷新后重试。", 409)
            entity = GameCaptureMapper.entity(data)
            if data.review_after and request.action == "approve":
                raise CaptureDataError(f"请先审阅并通过 {data.review_after}，再确认本场。", 409)
            if entity.status == "approved" and data.scene != data.index.scenes[-1]:
                raise CaptureDataError("后续场景已登记，历史场景只读。", 409)
            now = datetime.now(timezone.utc).isoformat()
            if request.action == "ingest":
                if request.target != entity.next_batch or request.note:
                    raise CaptureDataError(f"请只提交当前批次 {entity.next_batch}。", 409)
                entity.ingest(self.reader.prepare(data, entity.next_batch, now))
            else:
                entity.review(Feedback(date=now, target=request.target, action=request.action,
                                       note=request.note, fingerprint=data.fingerprint))
            fresh = self.reader.load(request.drama, data.index, data.scene)
            if fresh.revision != data.revision:
                raise CaptureDataError("保存时材料已变化，请刷新检查。", 409)
            self.writer.save(data.folder, entity.register)
            return GameCaptureMapper.project(GameCaptureMapper.select(self.reader, request.drama, request.scene))
