from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from libs.common.episode_workflow import MODULES, fingerprint
from libs.domain.errors.episode_workflow__error import EpisodeWorkflowError


@dataclass
class EpisodeWorkflowEntity:
    """Story editing and read-only views of indexed scenes and bound inputs."""

    documents: dict[str, dict[str, Any]]

    def revision(self, module: str) -> str:
        doc = self.documents[module]
        return fingerprint({"content": doc["content"], "source_revision": doc["source_revision"]})

    @staticmethod
    def upstream(module: str) -> str | None:
        index = MODULES.index(module)
        return MODULES[index - 1] if index else None

    def status(self, module: str) -> str:
        doc = self.documents[module]
        if module == "story":
            if not doc["content"]["text"].strip():
                return "empty"
            return "approved" if doc["approved_revision"] == self.revision(module) else "draft"
        if doc.get("problem"):
            return "stale"
        scenes = doc["content"]["scenes"]
        if not scenes:
            return "empty"
        if module == "prompts" and any(not shot["text"] for scene in scenes for shot in scene["shots"]):
            return "blocked"
        return "registered"

    def change_story(self, operation: str, expected: str, content: dict[str, Any] | None) -> None:
        doc = self.documents["story"]
        if fingerprint(doc) != expected:
            raise EpisodeWorkflowError("内容已被其他会话修改，请刷新后重试", 409)
        if operation == "save" and content is not None:
            if set(content) != {"brief", "text"} or not all(isinstance(v, str) for v in content.values()):
                raise EpisodeWorkflowError("故事仅包含故事方向和正文")
            doc["content"] = content
            if doc["approved_revision"] != self.revision("story"):
                doc["approved_revision"] = None
        elif operation == "approve" and self.status("story") in {"draft", "approved"}:
            doc["approved_revision"] = self.revision("story")
        else:
            raise EpisodeWorkflowError("请先保存完整故事内容")
