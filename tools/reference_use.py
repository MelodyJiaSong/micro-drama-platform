"""Role checks for explicitly scoped projects. No face detection or prompt guessing."""
from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path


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


def isolated(restricted: set[str], uploads: list[Path]) -> bool:
    """Include both the original and each registered rendition, regardless of file name."""
    return all(fingerprint(path) not in restricted for path in uploads)


def policy_for(episode: Path) -> Path:
    return episode / '_internal' / 'reference_use.json'


def inspect_pack(repo: Path, episode: Path, pack: Path, manifest: dict) -> list[str]:
    policy = policy_for(episode)
    if not policy.is_file():
        return []
    try:
        data = json.loads(policy.read_text(encoding='utf8'))
        restricted = set(data['review'])
        assets = data['assets']
        allowed = data['allowed']
        images = []
        files = []
        listed = set()
        for ref in manifest['refs']:
            upload = (pack / ref['upload']).resolve()
            if not upload.is_relative_to((pack / 'upload').resolve()) or upload in listed:
                return ['上传目录或文件重复异常']
            listed.add(upload)
            if ref['kind'] != 'image':
                continue
            asset = assets[ref['src']]
            source = repo / ref['src']
            original = pack / ref['file']
            identity = fingerprint(source)
            key = manifest['key']
            use = asset['use']
            if (identity != asset['sha256'] or fingerprint(original) != identity
                    or fingerprint(upload) != asset['upload']
                    or [ref['key'], ref['role']] not in asset['bindings']
                    or (use == 'layout' and key not in asset['shots'])):
                return [f"{ref['key']} 的原图、用途、镜头或上传副本未匹配获准版本"]
            images.append((identity, use))
            files.append(original)
        actual = {p.resolve() for p in (pack / 'upload').rglob('*') if p.is_file()}
        if actual != listed:
            return ['上传文件与实际引用清单不一致']
        if not isolated(restricted, files + list(actual)):
            return ['仅审片的分镜或其已登记副本进入了生成参考']
        if images and not accepts(allowed, images):
            return ['参考图用途与登记不符']
        return []
    except (ValueError, OSError, KeyError, TypeError) as error:
        return [f'参考图登记缺失或无法核实，请复核后更新登记 {error}']

