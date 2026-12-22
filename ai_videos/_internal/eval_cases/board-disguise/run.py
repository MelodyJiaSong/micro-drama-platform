"""Self-contained regression with verified local inputs only."""
from __future__ import annotations
from pathlib import Path
import hashlib, json
from functools import lru_cache
from PIL import Image

ROOT = Path(__file__).resolve().parent


def read(file):
    return json.loads(file.read_text(encoding="utf8"))


@lru_cache(maxsize=8192)
def _digest(path: Path, identity: tuple) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def fingerprint(path: Path) -> str:
    stat = path.stat()
    return _digest(path, (stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns))


def isolated(restricted: set[str], uploads: list[Path]) -> bool:
    """Include both the original and each registered rendition, regardless of file name."""
    return all(fingerprint(path) not in restricted for path in uploads)


def measure(folder):
    data = read(folder / 'input.json')
    excluded = {fingerprint(folder / item) for item in data['review']}
    files = [p for p in (folder / 'pack').rglob('*') if p.is_file()]
    return isolated(excluded, files)


if __name__ == '__main__':
    manifest = read(ROOT / 'manifest.json')
    for name, expected in manifest.items():
        file = ROOT / name
        if file.is_symlink() or not file.resolve().is_relative_to(ROOT) or fingerprint(file) != expected:
            raise SystemExit("Invalid material: " + name)
        if file.suffix.lower() in {'.png', '.jpg', '.webp'}:
            with Image.open(file) as img:
                img.verify()
    results = {side: measure(ROOT / side) for side in ('before', 'after')}
    print(json.dumps(results, sort_keys=True))
    if results != {'before': False, 'after': True}:
        raise SystemExit('Unexpected result')
