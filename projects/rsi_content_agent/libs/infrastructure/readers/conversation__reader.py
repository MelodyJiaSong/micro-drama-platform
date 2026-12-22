import io
import json
import time
from pathlib import Path
from projects.rsi_content_agent.libs.common.conversation import digest, normalize, visible_text, automated_prompt

class ConversationReader:
    def __init__(self, root: Path, codex: Path, kimi: Path, cache_seconds=0):
        self.root, self.codex, self.kimi = root.resolve(), codex.resolve(), kimi.resolve()
        self._discovery = None
        self._discovered_at = 0
        self.cache_seconds = cache_seconds

    def discover(self) -> list[dict]:
        if self._discovery is not None and time.monotonic() - self._discovered_at < self.cache_seconds:
            # Refresh file sizes for active writers; expensive directory walking is bounded.
            values = []
            for cached in self._discovery:
                try:
                    stat = Path(cached['path']).stat()
                    values.append({**cached, 'mtime': stat.st_mtime_ns, 'size': stat.st_size})
                except OSError:
                    continue
            return values
        files = []
        if self.codex.exists():
            for base in ('sessions', 'archived_sessions'):
                area = self.codex / base
                if area.exists():
                    for p in area.rglob('rollout-*.jsonl*'):
                        if p.name.endswith(('.jsonl', '.jsonl.zst')) and p.resolve().is_relative_to(area.resolve()):
                            files.append(self._descriptor('codex', p))
        area = self.kimi / 'sessions'
        if area.exists():
            for p in area.glob('*/session_*/agents/main/wire.jsonl'):
                if p.resolve().is_relative_to(area.resolve()):
                    files.append(self._descriptor('kimi', p))
        self._discovery = sorted(files, key=lambda d: -d['mtime'])
        self._discovered_at = time.monotonic()
        return list(self._discovery)

    @staticmethod
    def _descriptor(provider: str, path: Path) -> dict:
        stat = path.stat()
        return {'id': digest(str(path.resolve())), 'provider': provider, 'path': str(path.resolve()), 'size': stat.st_size, 'mtime': stat.st_mtime_ns, 'compressed': path.suffix == '.zst'}

    def _open(self, path: Path):
        if path.suffix == '.zst':
            import zstandard
            return io.BufferedReader(zstandard.open(path, 'rb'))
        return path.open('rb')

    def identify(self, source: dict) -> dict:
        path = Path(source['path'])
        metadata = None
        with self._open(path) as stream:
            for i in range(100):
                line = stream.readline(2_000_001)
                if not line or len(line) > 2_000_000:
                    break
                try:
                    data = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(data, dict):
                    continue
                if source['provider'] == 'codex' and data.get('type') == 'session_meta':
                    p = data.get('payload', {})
                    # Child-agent prompts are not direct user requests.
                    if p.get('source') == 'exec' or p.get('originator') == 'codex_exec' or p.get('parent_thread_id') or (p.get('agent_path') and p['agent_path'] != '/root'):
                        return {'status': 'excluded', 'reason': 'subagent'}
                    metadata = {'cwd': p.get('cwd', ''), 'native_session': p.get('id') or p.get('session_id') or path.stem}
                    break
                if source['provider'] == 'kimi' and data.get('type') == 'profile.bind':
                    metadata = {'cwd': data.get('environmentDisclosure', {}).get('cwd', ''), 'native_session': path.parents[2].name}
                    cwd = Path(metadata['cwd']).resolve() if metadata['cwd'] else None
                    if cwd is None or not cwd.is_relative_to(self.root) or cwd.is_relative_to(self.root / '.audit'):
                        return {'status': 'excluded', 'reason': 'outside_workspace_or_generated_call'}
                    continue
                if source['provider'] == 'kimi' and data.get('type') == 'turn.prompt' and data.get('origin', {}).get('kind') == 'user':
                    if automated_prompt(visible_text(data.get('input'))):
                        return {'status': 'excluded', 'reason': 'automation_or_review_prompt_not_feedback'}
                    break
        if not metadata or not metadata['cwd']:
            return {'status': 'unsupported', 'reason': '未找到可确认的工作目录；未读取对话正文'}
        cwd = Path(metadata['cwd']).resolve()
        if not cwd.is_relative_to(self.root) or cwd.is_relative_to(self.root / '.audit'):
            return {'status': 'excluded', 'reason': 'outside_workspace_or_generated_call'}
        return {'status': 'ready', **metadata, 'session_id': source['provider'] + ':' + metadata['native_session']}

    def read_batch(self, source: dict, offset: int, max_bytes: int = 8_000_000) -> dict:
        messages, skipped, errors, position, partial = [], 0, 0, offset, False
        with self._open(Path(source['path'])) as stream:
            if source.get('compressed'):
                remaining = offset
                while remaining:
                    chunk = stream.read(min(remaining, 256_000))
                    if not chunk:
                        raise ValueError('压缩日志短于已保存游标；等待文件更新后重新读取')
                    remaining -= len(chunk)
            else:
                stream.seek(offset)
            started = offset
            while position - started < max_bytes:
                begin = stream.tell()
                line = stream.readline(2_000_001)
                if not line:
                    break
                if len(line) > 2_000_000:
                    # Skip oversized tool payloads without retaining their content.
                    while line and not line.endswith(b'\n'):
                        line = stream.readline(2_000_001)
                    if not line.endswith(b'\n'):
                        partial = True
                        break
                    skipped += 1
                    position = stream.tell()
                    continue
                if not line.endswith(b'\n'):
                    partial = True
                    break  # An active writer may not yet have finished the record.
                position = stream.tell()
                try:
                    record = json.loads(line)
                except (ValueError, UnicodeError):
                    errors += 1
                    continue
                try:
                    value = normalize(source['provider'], record)
                except (TypeError, ValueError, AttributeError, OverflowError):
                    errors += 1
                    continue
                if value:
                    value.update(offset=begin, source_id=source['id'], session_id=source['session_id'], provider=source['provider'])
                    identity = value['native_id'] or value['time'] + value['role'] + value['original_sha256']
                    value['id'] = digest(source['session_id'] + ':' + identity)
                    messages.append(value)
                else:
                    skipped += 1
            more = bool(stream.peek(1))
        return {'messages': messages, 'offset': position, 'more': more, 'partial': partial, 'skipped': skipped, 'errors': errors}

