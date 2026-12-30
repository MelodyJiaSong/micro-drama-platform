from __future__ import annotations

import json
import re
from pathlib import Path

from libs.common.drama_ref import split_drama_rel
from libs.common.episode_workflow import WORKFLOW_MARKER, empty_document
from libs.common.safe_resolve import SafeResolver
from libs.infrastructure.daos.episode_workflow__dao import EpisodeWorkflowDao


class EpisodeWorkflowReader:
    def __init__(self, repo_root: Path) -> None:
        self.root = repo_root
        self.resolver = SafeResolver(repo_root)

    def resolve(self, episode_path: str) -> Path:
        path = self.resolver.resolve(episode_path)
        split = split_drama_rel(self.root, episode_path)
        if path is None or not path.is_dir() or not split:
            raise FileNotFoundError("找不到剧集")
        drama, parts = split
        if len(parts) != 2 or parts[0] != "episodes" or not re.fullmatch(r"ep\d{2,}", parts[1]):
            raise FileNotFoundError("无效的剧集路径")
        # A registered episode has the same contract with or without the historical project marker.
        selected = self.resolver.resolve(f"{episode_path}/_internal/scene_assets.json")
        if selected is None and (path / "_internal").exists():
            raise FileNotFoundError("无效的分集选包路径")
        if not selected or not selected.is_file():
            marker = self.resolver.resolve(f"{drama}/{WORKFLOW_MARKER}")
            config = json.loads(marker.read_bytes()) if marker and marker.is_file() else None
            if not isinstance(config, dict) or not isinstance(config.get("workflow"), str) or not config["workflow"].strip():
                raise FileNotFoundError("未登记剧集")
        return path

    def story(self, episode_path: str) -> dict:
        file = self.resolver.resolve(f"{episode_path}/story.json")
        if file is None:
            raise FileNotFoundError("无效故事路径")
        doc = json.loads(file.read_bytes()) if file.exists() else empty_document("story")
        if (not isinstance(doc, dict) or set(doc) != {"content", "source_revision", "approved_revision"}
                or not isinstance(doc["content"], dict) or set(doc["content"]) != {"brief", "text"}
                or not all(isinstance(v, str) for v in doc["content"].values())
                or doc["source_revision"] is not None
                or (doc["approved_revision"] is not None and not isinstance(doc["approved_revision"], str))):
            raise ValueError("无效故事内容或版本")
        return doc

    def read(self, episode_path: str) -> EpisodeWorkflowDao:
        from tools.episode_shots import read_episode

        directory = self.resolve(episode_path)
        documents = {"story": self.story(episode_path), "filming": empty_document("filming"),
                     "prompts": empty_document("prompts")}
        result = EpisodeWorkflowDao(directory.relative_to(self.root).as_posix(), documents)
        if not (directory / "_internal/scene_assets.json").is_file():
            return result
        timeline = read_episode(directory, root=self.root, navigation=True)
        if timeline["problems"]:
            documents["prompts"]["problem"] = "、".join(timeline["problems"]) + " 正式输入失效"
        for scene in timeline["scenes"].values():
            filming = {key: scene[key] for key in ("id", "title", "location", "time", "purpose")}
            filming.update(background=scene["selection"]["stage"]["instance"], shots=[])
            prompts = {"id": scene["id"], "shots": []}
            for row in scene["shots"]:
                key = row["productionKey"]
                shot = {field: row.get(field, "") for field in
                        ("id", "productionKey", "action", "dialogue", "camera", "blocking", "beats", "lighting",
                         "cast", "characterPackages", "environment")}
                shot["duration"] = row.get("duration")
                if row.get("props"):
                    shot["props"] = row["props"]
                filming["shots"].append(shot)
                entry = {"id": key, "text": "", "refs": [],
                         "problem": timeline["problems"].get(scene["id"], "本镜尚未绑定正式输入")}
                if row.get("promptPath"):
                    entry.update(text=row["promptText"], refs=row["inputs"],
                                 promptPath=row["promptPath"], problem="")
                prompts["shots"].append(entry)
            documents["filming"]["content"]["scenes"].append(filming)
            documents["prompts"]["content"]["scenes"].append(prompts)
        return result
