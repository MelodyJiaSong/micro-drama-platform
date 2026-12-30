"""按内容摘要隔离仅供审看的素材与获准的生成参考。"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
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
        purpose and purpose != 'review' and isinstance(catalog.get(identity), (list, set))
        and purpose in catalog[identity]
        for identity, purpose in submitted
    )


def isolated(restricted: set[str], uploads: list[Path]) -> bool:
    """Include both the original and each registered rendition, regardless of file name."""
    return all(fingerprint(path) not in restricted for path in uploads)


def policy_for(episode: Path) -> Path:
    return episode / '_internal' / 'reference_use.json'


def batch_policy(root: Path, source: Path) -> Path:
    parts = source.resolve().relative_to(root.resolve()).parts
    if len(parts) < 3 or parts[0].lower() != 'ai_videos' or parts[1].lower() == 'edu_videos':
        raise ValueError('素材登记需要短剧制作归属')
    owner = root.joinpath(*parts[:2])
    episode = next((p for p in source.resolve().parents
                    if p.parent.name.lower() == 'episodes' and p.is_relative_to(owner)), owner)
    path = policy_for(episode)
    if path.is_symlink() or not path.resolve().is_relative_to(episode):
        raise ValueError('素材登记须保存在本集或本剧内部目录')
    return path


@dataclass(frozen=True)
class ReferencePolicy:
    review: frozenset[str]
    allowed: dict[str, list[str]]

    @classmethod
    def load(cls, path: Path) -> ReferencePolicy:
        if not path.is_file():
            raise ValueError(f'缺少素材用途登记 {path}，请先登记仅预览文件并逐份核准生成参考')
        data = json.loads(path.read_bytes())
        if (not isinstance(data, dict) or not isinstance(data.get('review'), (dict, list))
                or not isinstance(data.get('allowed'), dict)):
            raise ValueError(f'素材登记须包含 review 和 allowed {path}')
        return cls(frozenset(data['review']), data['allowed'])

    def require(self, digest: str, purpose: str, label: str) -> None:
        if digest in self.review:
            raise ValueError(f'{label} 命中仅预览文件，禁止上传（{digest[:12]}）')
        if not accepts(self.allowed, [(digest, purpose)]):
            raise ValueError(f'{label} 未按 {purpose} 核准本次上传原件（{digest[:12]}）')


def inspect_pack(repo: Path, episode: Path, pack: Path, manifest: dict) -> list[str]:
    policy = policy_for(episode)
    if not policy.is_file():
        return []
    try:
        data = json.loads(policy.read_text(encoding='utf8'))
        restricted = set(data['review'])
        assets = data.get('assets')
        if assets is None and data.get('batchOnly') is not True:
            return ['单镜参考素材登记缺少 assets']
        allowed = data['allowed']
        visuals = []
        files = []
        listed = set()
        for ref in manifest['refs']:
            upload = (pack / ref['upload']).resolve()
            if not upload.is_relative_to((pack / 'upload').resolve()) or upload in listed:
                return ['上传目录或文件重复异常']
            listed.add(upload)
            if ref['kind'] not in {'image', 'video'}:
                continue
            source = repo / ref['src']
            original = pack / ref['file']
            if assets is None:
                files.extend([source, original])
                continue
            asset = assets[ref['src']]
            identity = fingerprint(source)
            key = manifest['key']
            use = asset['use']
            if (identity != asset['sha256'] or fingerprint(original) != identity
                    or fingerprint(upload) != asset['upload']
                    or [ref['key'], ref['role']] not in asset['bindings']
                    or (use == 'layout' and key not in asset['shots'])):
                return [f"{ref['key']} 的原图、用途、镜头或上传副本未匹配获准版本"]
            visuals.append((identity, use))
            files.append(original)
        actual = {p.resolve() for p in (pack / 'upload').rglob('*') if p.is_file()}
        if actual != listed:
            return ['上传文件与实际引用清单不一致']
        if not isolated(restricted, files + list(actual)):
            return ['仅审片的分镜或其已登记副本进入了生成参考']
        if visuals and not accepts(allowed, visuals):
            return ['图片或视频用途与登记不符']
        return []
    except (ValueError, OSError, KeyError, TypeError) as error:
        return [f'参考素材登记缺失或无法核实，请复核后更新登记 {error}']

