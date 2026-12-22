from libs.application.dtos.game_capture__dto import GameCaptureQdto
from libs.infrastructure.readers.game_music__reader import GameMusicReader
from libs.infrastructure.writers.game_music__writer import GameMusicWriter


class GameMusicCommand:
    def __init__(self, reader: GameMusicReader, writer: GameMusicWriter) -> None:
        self.reader = reader
        self.writer = writer

    def choose(self, drama: str, track: int, version: str | None, revision: str) -> GameCaptureQdto:
        with self.writer.lock:
            music = self.reader.load(drama)
            music.choose(track, version, revision)
            self.writer.save(drama, music.choices)
            return GameCaptureQdto(music.view())
