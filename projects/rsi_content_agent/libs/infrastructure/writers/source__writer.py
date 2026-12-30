import json
import os
from pathlib import Path

from projects.rsi_content_agent.libs.common.config import CREATION_SOURCE_NAMES


class SourceWriter:
    def __init__(self, root: Path, directory: Path):
        self.root, self.directory = root.resolve(), directory

    def register(self, path: str) -> None:
        target = (self.root / path).resolve()
        area = self.root / 'ai_videos'
        if not target.is_relative_to(area) or not target.is_file():
            raise ValueError('只能导入工作区 ai_videos 下已有的创作文件')
        if target.name not in CREATION_SOURCE_NAMES:
            raise ValueError('支持 ' + '、'.join(CREATION_SOURCE_NAMES) + '，不扫描私有配置或日志')
        if target.stat().st_size > 700000:
            raise ValueError('单文件最多 700KB')
        if any((parent / 'OBSOLETE.md').exists() for parent in target.parents if parent.is_relative_to(area)):
            raise ValueError('已废弃的剧不导入当前知识')
        normalized = target.relative_to(self.root).as_posix()
        manifest = self.directory / 'sources.json'
        paths = json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else []
        if normalized not in paths:
            if len(paths) >= 200:
                raise ValueError('首版最多导入 200 份创作文件')
            paths.append(normalized)
        temp = manifest.with_suffix('.tmp')
        temp.write_text(json.dumps(paths, ensure_ascii=False, indent=2), encoding='utf-8')
        os.replace(temp, manifest)

