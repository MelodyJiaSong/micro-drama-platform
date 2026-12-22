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


def accepts(catalog: dict[str, set[str] | list[str]], submitted: list[tuple[str, str]]) -> bool:
    """A catalog maps trusted source digests to sets of authorized purposes."""
    return bool(submitted) and all(
        purpose and purpose != 'review' and purpose in catalog.get(identity, ())
        for identity, purpose in submitted
    )


def measure(folder):
    data = read(folder / 'input.json')
    catalog = {}
    for path, role in data['permissions'].items():
        catalog.setdefault(fingerprint(folder / path), set()).add(role)
    submitted = [(fingerprint(folder / 'pack' / item['file']), item['use']) for item in data['refs']]
    return accepts(catalog, submitted)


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
