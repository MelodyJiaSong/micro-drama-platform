import hashlib
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg

from libs.common.game_capture import CaptureDataError, FORMATS
from libs.common.safe_resolve import SafeResolver


_DEMUXERS = {
    ".png": "png_pipe", ".jpg": "jpeg_pipe", ".jpeg": "jpeg_pipe", ".webp": "webp_pipe",
    ".wav": "wav", ".mp3": "mp3", ".m4a": "mov", ".ogg": "ogg", ".flac": "flac",
    ".mp4": "mov", ".webm": "matroska",
}


class CaptureMediaReader:
    def __init__(self, root: Path) -> None:
        self.resolver = SafeResolver(root)

    def safe(self, path: Path) -> Path:
        root = self.resolver.root
        if not path.is_relative_to(root) or self.resolver.resolve(path.relative_to(root).as_posix()) != path:
            raise CaptureDataError("取材路径不可用，请检查目录、链接或文件名。", 404)
        for part in [path, *path.parents]:
            if part == root:
                break
            if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
                raise CaptureDataError("取材库不能使用链接或目录联接。", 404)
        return path

    def digest(self, path: Path) -> str:
        self.safe(path)
        if not path.is_file() or not path.stat().st_size:
            raise CaptureDataError(f"{path.name} 缺失或为空")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def issue(self, path: Path, expected: str) -> str:
        try:
            return "" if self.digest(path) == expected else "文件与登记指纹不符"
        except (OSError, CaptureDataError):
            return "文件缺失或不可访问"

    def inspect(self, path: Path, kind: str, focus: list[int] | None = None) -> str:
        media = "image" if kind == "dialogue" else kind
        if path.suffix not in FORMATS[media]:
            raise CaptureDataError(f"{path.name} 格式与 {kind} 不符，请使用 {' / '.join(FORMATS[media])}")
        digest = self.digest(path)
        track = "a" if media == "audio" else "v"
        try:
            # Check a local frame/packet before accepting a recording, including unfinished MP4s.
            result = subprocess.run(
                [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-v", "error", "-xerror",
                 "-protocol_whitelist", "file", "-f", _DEMUXERS[path.suffix],
                 "-i", str(path), "-map", f"0:{track}:0", f"-frames:{track}", "1",
                 "-abort_on", "empty_output", "-f", "framehash" if focus else "null", "-"],
                check=True, timeout=18, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except (OSError, subprocess.SubprocessError, RuntimeError) as exc:
            raise CaptureDataError(f"{path.name} 无法解码为所需媒体，请检查录制是否结束及本机 FFmpeg。") from exc
        if focus:
            dims = re.search(rb"#dimensions\s+0:\s*(\d+)x(\d+)", result.stdout)
            x, y, width, height = focus
            if not dims or x + width > int(dims[1]) or y + height > int(dims[2]):
                raise CaptureDataError(f"{path.name} 放大范围超出了原图尺寸。")
        return digest
