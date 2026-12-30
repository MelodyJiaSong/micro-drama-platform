from __future__ import annotations

from typing import Any

from libs.application.dtos.episode_workflow__dto import EpisodeWorkflowCdto
from libs.domain.entities.episode_workflow__entity import EpisodeWorkflowEntity
from libs.domain.errors.episode_workflow__error import EpisodeWorkflowError
from libs.infrastructure.readers.episode_workflow__reader import EpisodeWorkflowReader
from libs.infrastructure.writers.episode_workflow__writer import EpisodeWorkflowWriter


class EpisodeWorkflowCommand:
    def __init__(self, reader: EpisodeWorkflowReader, writer: EpisodeWorkflowWriter) -> None:
        self.reader = reader
        self.writer = writer

    def change(self, episode_path: str, module: str, operation: str, expected: str,
               source: str | None, content: dict[str, Any] | None = None) -> EpisodeWorkflowCdto:
        if module != "story" or source is not None:
            raise EpisodeWorkflowError("仅可修改故事。分镜与正式输入由分集主版和逐镜选包提供")
        with self.writer.lock:
            try:
                self.reader.resolve(episode_path)
                story = self.reader.story(episode_path)
            except FileNotFoundError as exc:
                raise EpisodeWorkflowError(str(exc), 404) from exc
            except ValueError as exc:
                raise EpisodeWorkflowError("故事文件格式无效，请检查内容") from exc
            EpisodeWorkflowEntity({"story": story}).change_story(operation, expected, content)
            self.writer.write_story(episode_path, story)
        return EpisodeWorkflowCdto("story")
