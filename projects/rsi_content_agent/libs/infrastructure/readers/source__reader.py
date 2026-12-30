import hashlib
import json
from pathlib import Path

from projects.rsi_content_agent.libs.common.config import CREATION_SOURCE_NAMES


class SourceReader:
    def __init__(self, root: Path, paths: tuple[str, ...], directory: Path | None = None):
        self.root, self.base_paths, self.directory = root.resolve(), paths, directory

    @property
    def paths(self):
        manifest = self.directory / 'sources.json' if self.directory else None
        extras = json.loads(manifest.read_text(encoding='utf-8')) if manifest and manifest.exists() else []
        return tuple(dict.fromkeys([*self.base_paths, *extras]))

    def read(self, path: str) -> dict:
        if path not in self.paths:
            raise ValueError('来源不在显式导入清单内')
        target = (self.root / path).resolve()
        if not target.is_relative_to(self.root) or target.is_symlink():
            raise ValueError('来源超出工作区')
        area = self.root / 'ai_videos'
        # Revalidate persisted imports before reading their bytes. Keep a tombstone for revision history.
        if path not in self.base_paths and (
            not target.is_relative_to(area) or target.name not in CREATION_SOURCE_NAMES
            or target.relative_to(self.root).as_posix() != path
        ):
            return {'path': path, 'status': 'retired'}
        if target.is_relative_to(area) and any((p / 'OBSOLETE.md').exists() for p in target.parents if p.is_relative_to(area)):
            return {'path': path, 'status': 'retired'}
        if not target.is_file():
            return {'path': path, 'status': 'missing'}
        if target.stat().st_size > 700000:
            raise ValueError('单份知识来源超过 700KB')
        raw = target.read_bytes()
        text = raw.decode('utf-8-sig')
        title = next((x.lstrip('# ').strip() for x in text.splitlines() if x.startswith('# ')), target.stem)
        return {'path': path, 'sha': hashlib.sha256(raw).hexdigest(), 'text': text, 'title': title, 'status': 'current'}

    def fingerprint(self) -> str:
        return hashlib.sha256(''.join(self.read(p).get('sha', 'missing:' + p) for p in self.paths).encode()).hexdigest()

    def request_audit(self, offset: int, limit: int) -> dict:
        path = self.root / '.audit/service_requests/rsi_content_agent/request_log.md'
        if not path.exists():
            return {'text': '', 'next_offset': None, 'total': 0}
        # Text pagination keeps the complete audit independently readable without loading it in every poll.
        content = path.read_text(encoding='utf-8-sig')
        end = min(offset + limit, len(content))
        return {'text': content[offset:end], 'next_offset': end if end < len(content) else None, 'total': len(content)}

