from libs.application.dtos.game_capture__dto import GameCaptureQdto
from libs.application.mappers.game_capture__mapper import GameCaptureMapper
from libs.common.game_capture import CaptureDataError
from libs.infrastructure.readers.game_capture__reader import GameCaptureReader


class GameCaptureQuery:
    def __init__(self, reader: GameCaptureReader) -> None:
        self._reader = reader

    def scene(self, drama: str, scene: str | None) -> GameCaptureQdto:
        return GameCaptureMapper.project(GameCaptureMapper.select(self._reader, drama, scene))

    def casting(self, drama: str, scene: str) -> GameCaptureQdto:
        # Cast photos have their own manifest and hashes. No gameplay or review data is exposed.
        entry = next((s for s in self._reader.catalog(drama).scenes if s.id == scene), None)
        if entry is None:
            raise CaptureDataError("未登记该游戏场景。", 404)
        photos = self._reader.casting(drama, entry.id)
        if photos is None:
            raise CaptureDataError("本场暂无选角照。", 404)
        return GameCaptureQdto({"scene": entry.model_dump(), "casting": GameCaptureMapper.portraits(photos)})
