from libs.application.dtos.game_capture__dto import GameCaptureQdto
from libs.common.game_capture import CaptureDataError
from libs.infrastructure.readers.game_music__reader import GameMusicReader


class GameMusicQuery:
    def __init__(self, reader: GameMusicReader) -> None:
        self.reader = reader

    def catalog(self, drama: str) -> GameCaptureQdto:
        return GameCaptureQdto(self.reader.load(drama).view())

    def edit(self, drama: str, episode: str, scene: str) -> GameCaptureQdto:
        data = self.reader.load(drama).edit(episode, scene)
        for cue in data["cues"]:
            if cue["track"] and self.reader.capture.media.issue(self.reader.capture.root / cue["file"], cue["sha256"]):
                raise CaptureDataError("所选音乐已经变化，请重选。", 409)
        return GameCaptureQdto(data)
