"""先记录请求再执行；日志不可写时禁止调用外部服务。"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import time
import uuid
import urllib.request
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TypeVar
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from projects.ai_video_management.libs.common.production_key import BACKGROUND_DIR_NAME

T = TypeVar("T")
REQUEST_LOG_NAME = "request_log.md"


class RequestLog:
    def __init__(self, target: Path | str) -> None:
        self.target = Path(target).resolve()
        self.path = self.resolve(self.target)

    @staticmethod
    def resolve(target: Path) -> Path:
        standalone = Path(__file__).resolve().parents[1] / ".audit" / "service_requests"
        if target.is_relative_to(standalone) and target != standalone:
            return standalone / target.relative_to(standalone).parts[0] / REQUEST_LOG_NAME
        parts = target.parts
        if "edu_videos" in parts:
            start = parts.index("edu_videos") + 1
            if start >= len(parts) - 1:
                raise ValueError("不能把请求记在 edu_videos 根目录；指定 系列/知识点 下的目标路径")
            if (len(parts) > start + 3 and re.fullmatch(r'\d{4}-\d{2}-\d{2}', parts[start + 1])
                    and parts[start + 2] in {'02_topic', '03_production'}
                    and re.fullmatch(r't\d+_.+', parts[start + 3])):
                return Path(*parts[:start + 4]) / "_internal" / REQUEST_LOG_NAME
            topic_root = (len(parts) - start == 2 and
                          (re.fullmatch(r't\d+_.+', parts[start + 1]) or parts[start + 1] == '_shared'))
            return Path(*parts[:start + (2 if len(parts) - start > 2 or topic_root else 1)]) / "_internal" / REQUEST_LOG_NAME
        if "ai_videos" not in parts:
            raise ValueError("请求缺少剧/集/资产或系列/知识点归属；指定 ai_videos 或 edu_videos 下的目标路径")
        start = parts.index("ai_videos") + 1
        if start >= len(parts):
            raise ValueError("不能把请求记在 ai_videos 根目录")
        for i in range(start, len(parts)):
            if re.fullmatch(r"ep\d+", parts[i]):
                return Path(*parts[:i + 1]) / "_internal" / REQUEST_LOG_NAME
        for i in range(start, len(parts)):
            if parts[i] in {"characters", BACKGROUND_DIR_NAME, "scenes", "props", "equipment", "voices", "music", "skills", "bgm"}:
                return Path(*parts[:i + 1]) / "_internal" / REQUEST_LOG_NAME
        owner = Path(*parts[:start + 1])
        if (owner / "series.json").is_file() and len(parts) > start + 1:
            owner /= parts[start + 1]
        return owner / "_internal" / REQUEST_LOG_NAME

    @classmethod
    def sanitize(cls, value: Any, name: str = "") -> Any:
        if re.search(r"(?:api.?key|authorization|cookie|(?:access|refresh|session).?token|device.?code|user.?code|secret|password)", name, re.I):
            return "[REDACTED]"
        if isinstance(value, dict):
            return {str(k): cls.sanitize(v, str(k)) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            result = []
            redact_next = False
            for item in value:
                if redact_next:
                    result.append('[REDACTED]')
                    redact_next = False
                    continue
                result.append(cls.sanitize(item))
                if isinstance(item, str) and re.fullmatch(r'--(?:xi-api-key|api[_-]key|(?:access|refresh|session)[_-]?token|device[_-]?code|user[_-]?code|secret|password)', item, re.I):
                    redact_next = True
            return result
        if isinstance(value, bytes):
            return {"bytes": len(value), "sha256": hashlib.sha256(value).hexdigest()}
        if isinstance(value, io.IOBase):
            position = value.tell()
            try:
                value.seek(0)
                h, size = hashlib.sha256(), 0
                while chunk := value.read(1024 * 1024):
                    data = chunk.encode() if isinstance(chunk, str) else chunk
                    h.update(data)
                    size += len(data)
                return {"name": str(getattr(value, "name", "inline")), "bytes": size, "sha256": h.hexdigest()}
            finally:
                value.seek(position)
        if isinstance(value, Path):
            return cls.file(value)
        if isinstance(value, str):
            if name.endswith("base64"):
                return cls.sanitize(base64.b64decode(value))
            value = re.sub(r"(?i)(Bearer\s+|(?:xi-api-key|api_key|access_token|refresh_token|device_code|user_code|secret|password)[\"']?\s*[:=]\s*[\"']?)[^\s\"']+", r"\1[REDACTED]", value)
            for key, secret in os.environ.items():
                if secret and len(secret) > 8 and re.search(r"(?:API_KEY|SECRET|ACCESS_TOKEN)$", key):
                    value = value.replace(secret, "[REDACTED]")
            def redact_url(match: re.Match[str]) -> str:
                u = urlsplit(match.group())
                safe = [(k, "[REDACTED]" if re.search(r"token|signature|credential|secret|key|sig$", k, re.I)
                         or re.search(r"(?:user|device)[_-]?code", v, re.I) else v) for k, v in parse_qsl(u.query)]
                netloc = "[REDACTED]@" + u.netloc.rsplit("@", 1)[1] if "@" in u.netloc else u.netloc
                return urlunsplit((u.scheme, netloc, u.path, urlencode(safe), u.fragment))
            return re.sub(r"(?:https?|wss?)://[^\s\"'<>\\)]+", redact_url, value)
        if value is None or isinstance(value, (int, float, bool)):
            return value
        return str(value)

    @staticmethod
    def file(path: Path) -> dict[str, Any]:
        resolved = path.resolve()
        item: dict[str, Any] = {"path": str(resolved), "exists": resolved.is_file()}
        if resolved.is_file():
            h = hashlib.sha256()
            with resolved.open("rb") as f:
                for chunk in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(chunk)
            item.update(bytes=resolved.stat().st_size, sha256=h.hexdigest())
        return item

    def append(self, event: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        event = self.sanitize(event)
        body = (f"\n## {event['time']} — {event['provider']} / {event['operation']} — {event['event']}\n\n"
                + "```json\n" + json.dumps(event, ensure_ascii=False, indent=2) + "\n```\n").encode("utf-8")
        with self.path.open("a+b") as f:
            if os.name == "nt":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                f.seek(0, os.SEEK_END)
                if f.tell() == 0:
                    f.write("# 外部服务请求日志\n\n请求先落盘，结果按 request_id 追加关联；未确认的费用记为未知。\n".encode("utf-8"))
                f.write(body)
                f.flush()
                os.fsync(f.fileno())
            finally:
                if os.name == "nt":
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(f.fileno(), fcntl.LOCK_UN)

    def invoke(self, provider: str, operation: str, request: dict[str, Any], call: Callable[[], T]) -> T:
        op = operation.lower()
        if provider.lower() == "dreamina" and (op in {"text2image", "image2image", "imagegen", "generate_image"} or op.startswith("post ") and "image" in op):
            from tools.image_engine import reject_dreamina_image   # 即梦只用于视频（follow-up 270）
            reject_dreamina_image(self.target, str(request.get("prompt", "")))
        common = {"request_id": uuid.uuid4().hex, "provider": provider, "operation": operation,
                  "target": str(self.target), "pid": os.getpid()}
        clock = lambda: datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        fingerprint = hashlib.sha256(json.dumps(self.sanitize(request), sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        common["request_fingerprint"] = fingerprint
        self.append({**common, "time": clock(), "event": "request", "request": request})
        started = time.monotonic()
        from tools.production_checklist import VIDEO_TARGET, VideoSubmissionGate
        token = VIDEO_TARGET.set(str(self.target))
        try:
            if op in VideoSubmissionGate.VIDEO_COMMANDS or op in {'generate_video', 'creative_generate_video'} or (op.startswith('post ') and 'video' in op):
                VideoSubmissionGate.require(self.target)
            result = call()
        except BaseException as e:
            self.append({**common, "time": clock(), "event": "error", "elapsed_s": round(time.monotonic() - started, 3),
                         "error_type": type(e).__name__, "error": str(e)})
            raise
        finally:
            VIDEO_TARGET.reset(token)
        response: Any = result
        if isinstance(result, subprocess.CompletedProcess):
            response = {"returncode": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
        elif hasattr(result, "status_code"):
            try:
                body = result.json()
            except ValueError:
                body = result.content
            response = {"http_status": result.status_code, "headers": dict(result.headers), "body": body}
        self.append({**common, "time": clock(), "event": "result", "elapsed_s": round(time.monotonic() - started, 3),
                     "response": response})
        return result

    def http(self, provider: str, request: urllib.request.Request, *, timeout: float, context: Any = None) -> tuple[bytes, dict[str, str], int]:
        def call() -> tuple[bytes, dict[str, str], int]:
            if provider in {'hyper3d','elevenlabs','dreamina'}:
                import base64
                from tools.media_client import MediaClient
                info={'url':request.full_url,'headers':dict(request.header_items()),'method':request.get_method(),
                      'data':base64.b64encode(request.data).decode() if request.data else None}
                result=MediaClient().provider('transport','http',(provider,info),{'timeout':timeout})
                return base64.b64decode(result['data_base64']),result['headers'],result['status']
            options = {"context": context} if context is not None else {}
            with urllib.request.urlopen(request, timeout=timeout, **options) as r:
                return r.read(), dict(r.headers.items()), r.status
        return self.invoke(provider, request.get_method() + " " + urlsplit(request.full_url).path,
            {"url": request.full_url, "headers": dict(request.header_items()),
             "body": json.loads(request.data) if request.data else None, "timeout_s": timeout}, call)

    def download(self, provider: str, url: str, dest: Path, *, timeout: int, attempt: int = 1) -> int:
        def call() -> dict[str, Any]:
            if provider in {'hyper3d','elevenlabs','dreamina'}:
                from tools.media_client import MediaClient
                MediaClient().provider('transport','download',(provider,url,dest),{'timeout':timeout,'attempt':attempt})
                return {'http_status':200,'headers':{},'file':self.file(dest)}
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            dest.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(req, timeout=timeout) as r, dest.open("wb") as f:
                status, headers = r.status, dict(r.headers.items())
                while chunk := r.read(1024 * 1024):
                    f.write(chunk)
            return {"http_status": status, "headers": headers, "file": self.file(dest)}
        response = self.invoke(provider, "GET artifact",
            {"url": url, "output": str(dest), "timeout_s": timeout, "attempt": attempt}, call)
        return response["file"]["bytes"]

    def cli(self, command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        if len(command) > 1 and command[1] in {"text2image", "image2image"}:
            from tools.image_engine import reject_dreamina_image   # 即梦只用于视频（follow-up 270）
            reject_dreamina_image(self.target)
        files = []
        for i, arg in enumerate(command):
            flag, _, value = arg.partition("=")
            if flag in {"--image", "--images", "--video", "--audio", "--first_frame", "--last_frame"}:
                value = value or (command[i + 1] if i + 1 < len(command) else "")
                files.extend(Path(p) for p in value.split(",") if p)
        return self.invoke("dreamina", command[1], {"argv": command, "files": files, "timeout_s": kwargs.get("timeout"),
                           "attempt": 1, "internal_polling": "CLI --poll 参数控制；内部HTTP不可逐条观测"},
                           lambda: self._remote_cli(command, **kwargs))

    @staticmethod
    def _remote_cli(command, **kwargs):
        from tools.media_client import MediaClient
        values=[]
        for arg in command[1:]:
            if '=' in arg and arg.startswith('--'):
                flag,value=arg.split('=',1);values.extend([flag,value])
            else:values.append(arg)
        encoded=[]
        for arg in values:
            if not arg.startswith('--') and len(arg)<512 and Path(arg).is_file():encoded.append(Path(arg))
            elif ',' in arg and all(Path(x).is_file() for x in arg.split(',')):encoded.append({'$file_list':[Path(x) for x in arg.split(',')]})
            else:encoded.append(arg)
        result=MediaClient().provider('transport','dreamina',tuple(encoded),{'timeout':kwargs.get('timeout',600)})
        return subprocess.CompletedProcess(command,result['returncode'],result['stdout'],result['stderr'])
