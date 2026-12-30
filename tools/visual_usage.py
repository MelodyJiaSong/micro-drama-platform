"""短剧新批次的图像和视频用途检查。草稿不授予任何上传权限。"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Iterator

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.preview_handoff import ROOT, digest, probe, require
from tools.reference_use import ReferencePolicy, batch_policy

PREVIEW = 'preview-only'
REFERENCE = 'generation-reference'
PURPOSES = {
    'identity': '人物定妆', 'plate': '场景外观', 'prop': '道具', 'layout': '空间位置',
    'motion': '动作走位', 'continuity': '接戏', 'style': '美术风格', 'frame': '首尾帧',
}
LOCAL = {'cut': '剪辑审看', 'board': '分镜审看', 'comparison': '画面对照',
         'calibration': '机位校准', 'blocking': '走位预演', 'design': '造型审看'}
IMAGES = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.avif', '.tif', '.tiff', '.heic'}
VIDEOS = {'.mp4', '.mov', '.mkv', '.webm', '.avi', '.m4v', '.mpeg', '.mpg'}


def groups(data: dict) -> Iterator[dict]:
    for group in data['seedance']['groups']:
        yield group
        yield from group.get('alternatives', [])


def preview_files(node: dict | list, purpose: str = 'board') -> Iterator[tuple[str, str, str]]:
    """Include nested originals and player renditions, never prompt text or navigation."""
    if isinstance(node, list):
        for child in node:
            if isinstance(child, (list, dict)):
                yield from preview_files(child, purpose)
        return
    contexts = {'pairedPreview': 'comparison', 'images': 'comparison', 'cast': 'design',
                'localReferences': 'calibration', 'wide': 'calibration', 'motionStudy': 'blocking',
                'actionFrames': 'blocking', 'referencePacks': 'design'}
    for key, value in node.items():
        if key in ('visualUsage', 'inputs', 'alternatives', 'navigation', 'audioTracks'):
            continue
        if isinstance(value, (list, dict)):
            yield from preview_files(value, contexts.get(key, purpose))
        elif isinstance(value, str) and value and key in (
                'image', 'original', 'video', 'path', 'file', 'source', 'sourceFrame'):
            suffix = Path(value).suffix.lower()
            if key in ('image', 'video', 'original') or suffix in IMAGES | VIDEOS:
                kind = 'video' if key == 'video' or suffix in VIDEOS else 'image'
                yield value, kind, purpose


class VisualUsage:
    def __init__(self, root: Path, source: Path, data: dict) -> None:
        self.root = root.resolve()
        self.registry = batch_policy(self.root, source)
        self.data = data
        self.usage: dict[str, dict] = data['seedance'].get('visualUsage', {})
        self.files: dict[str, dict] = {}
        self.by_group: dict[str, set[str]] = {}
        self.local_labels: dict[str, dict[str, dict]] = {}
        self.shared: set[str] = set()
        self.uploads: list[tuple[dict, dict]] = []
        self._collect()

    def _add(self, name: str, kind: str, purpose: str = '') -> None:
        if name in self.files:
            old = self.files[name]
            require(old['kind'] == kind and bool(purpose) == (old['referenceUse'] == PREVIEW),
                    f'{name} 图像类型或预览与上传用途冲突')
            return
        path = (self.root / name).resolve()
        require(path.is_relative_to(self.root) and path.is_file() and path.stat().st_size > 0,
                f'找不到仓库内的素材原件 {name}')
        self.files[name] = dict(kind=kind, sha256=digest(path),
                                referenceUse=PREVIEW if purpose else None, purpose=purpose or None)

    def _collect(self) -> None:
        for group in groups(self.data):
            gid = group['id']
            local = self.by_group[gid] = set()
            self.local_labels[gid] = {
                ref['path']: ref for ref in group.get('space', {}).get('localReferences', [])
            }
            for ref in group['inputs']:
                self.uploads.append((group, ref))
                if ref['kind'] != 'audio':
                    self._add(ref['path'], ref['kind'])
            for name, kind, purpose in preview_files(group):
                ref = self.local_labels[gid].get(name, {})
                if ref.get('tag') == '本地机位':
                    purpose = 'blocking'
                require(ref.get('referenceUse', PREVIEW) in (PREVIEW, 'review-only'),
                        f'{gid} 本地校准素材不能声明为生成参考 {name}')
                self._add(name, kind, purpose)
                local.add(name)
        for group in groups(self.data):
            for shot in group['shots']:
                item = self.data['items'][shot['item'] - 1]
                for name, kind, purpose in preview_files(item):
                    # Audio boards may display the actual upload original in the player.
                    if (not self.data.get('video') and item.get('referenceUse') not in ('review-only', PREVIEW)
                            and item.get(kind) == name and any(r['path'] == name for r in group['inputs'])):
                        continue
                    self._add(name, kind, purpose)
                    self.by_group[group['id']].add(name)
        shared = {k: v for k, v in self.data.items() if k not in ('items', 'seedance', 'video')}
        for name, kind, purpose in preview_files(shared):
            self._add(name, kind, purpose)
            self.shared.add(name)
        if self.data.get('video'):
            self._add(self.data['video'], 'video', 'cut')
            self.shared.add(self.data['video'])

    def register_previews(self) -> int:
        """Only add denials. Never infer a generation approval from the proposed inputs."""
        path = self.registry
        before = path.read_bytes() if path.exists() else None
        data = json.loads(before) if before is not None else {'batchOnly': True, 'review': {}, 'allowed': {}}
        review = data['review']
        require(isinstance(review, dict), '仅预览登记需为摘要到路径的映射')
        original = len(review)
        for name, entry in self.files.items():
            if entry['referenceUse'] == PREVIEW:
                sha = entry['sha256']
                require(sha not in data['allowed'], f'{name} 已获准用于生成，不能同时登记为仅预览')
                review.setdefault(sha, name)
        if len(review) != original:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(f'.{uuid.uuid4().hex}.tmp')
            try:
                tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')
                require((path.read_bytes() if path.exists() else None) == before, '素材登记已被更新，请重新核对')
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        return len(review) - original

    def check(self) -> None:
        require(isinstance(self.usage, dict), 'seedance.visualUsage 应为原件路径到用途的映射')
        policy = ReferencePolicy.load(self.registry)
        local = {v['sha256'] for v in self.files.values() if v['referenceUse'] == PREVIEW}
        blocked = [f"{g['id']} {ref['tag']}（{ref['sha256'][:12]}）" for g, ref in self.uploads
                   if ref['sha256'] in local or ref['sha256'] in policy.review]
        if blocked:
            raise ValueError('、'.join(blocked[:8]) + f' 等 {len(blocked)} 项命中仅预览文件，禁止上传')
        checked: set[tuple[str, str]] = set()
        for group, ref in self.uploads:
            label = f"{group['id']} {ref['tag']} {ref['name']}"
            name, kind = ref['path'], ref['kind']
            path = (self.root / name).resolve()
            require(path.is_relative_to(self.root) and path.is_file(), f'{label} 原件缺失')
            sha = digest(path) if kind == 'audio' else self.files[name]['sha256']
            require(sha == ref['sha256'], f'{label} 原件已变化')
            if kind != 'audio':
                entry = self._declaration(name, REFERENCE, label)
                purpose = entry['purpose']
                require(ref.get('referenceUse', REFERENCE) == REFERENCE and ref.get('purpose', purpose) == purpose,
                        f'{label} 文件声明与清单用途冲突')
                policy.require(sha, purpose, label)
                self._binding(group, ref, purpose, label)
            if (sha, kind) not in checked:
                self._media(path, kind, label)
                checked.add((sha, kind))
        for name, actual in self.files.items():
            if actual['referenceUse'] == PREVIEW:
                self._declaration(name, PREVIEW, name)
                sha = actual['sha256']
                require(sha in policy.review and sha not in policy.allowed, f'{name} 缺少独立的仅预览登记或用途冲突')
        extra = self.usage.keys() - self.files.keys()
        if extra:
            raise ValueError(f'用途表含本包未引用的文件 {min(extra)}')

    def _declaration(self, name: str, use: str, label: str) -> dict:
        entry = self.usage.get(name)
        actual = self.files[name]
        require(isinstance(entry, dict) and entry.keys() == actual.keys(),
                f'{label} 缺少或错误填写 seedance.visualUsage，请逐份声明素材用途')
        require(entry['kind'] == actual['kind'] and entry['sha256'] == actual['sha256'],
                f'{label} 用途登记与原件类型或版本不符')
        require(entry['referenceUse'] == use and entry['purpose'] in (LOCAL if use == PREVIEW else PURPOSES),
                f'{label} 用途冲突或未填写具体用途，应为 {use}')
        if use == PREVIEW:
            require(entry['purpose'] == actual['purpose'], f'{label} 预览用途不符，应为 {actual["purpose"]}')
        return entry

    @staticmethod
    def _binding(group: dict, ref: dict, purpose: str, label: str) -> None:
        space = group.get('space', {})
        master = space.get('master', {})
        position = any(s.get('staging', {}).get('view') == ref['tag'] for s in group['shots'])
        if space.get('purpose') == 'camera-view' and master.get('wide'):
            require(master.get('tag') != ref['tag'] and not position,
                    f'{label} 校准导出的空景和机位图须留在本地，请另备实景外观')
        if position:
            expected = 'layout' if ref['kind'] == 'image' else 'motion'
            require(purpose == expected, f'{label} 空间参考用途应为 {expected}')
        if ref['role'].startswith('场景外观') or master.get('tag') == ref['tag']:
            require(purpose == 'plate', f'{label} 场景外观用途应为 plate')

    @staticmethod
    def _media(path: Path, kind: str, label: str) -> None:
        if kind == 'image':
            from PIL import Image
            with Image.open(path) as picture:
                require(getattr(picture, 'n_frames', 1) == 1, f'{label} 动图不能作为静态图')
                picture.verify()
        else:
            streams = probe(path)['streams']
            kinds = {s['codec_type'] for s in streams}
            require((kind == 'audio' and 'audio' in kinds and 'video' not in kinds)
                    or (kind == 'video' and 'video' in kinds and path.suffix.lower() in VIDEOS
                        and any(s['codec_type'] == 'video' and float(s.get('duration', 0)) > 0 for s in streams)),
                    f'{label} 文件内容与媒体类型不符')

    def inputs(self, group: dict) -> list[dict]:
        return [{**ref, **self.usage.get(ref['path'], {})} for ref in group['inputs']]

    def previews(self, gid: str | None = None) -> list[dict]:
        names = self.shared if gid is None else self.by_group[gid]
        labels = self.local_labels.get(gid, {}) if gid is not None else {}
        files = []
        for name in sorted(names):
            ref = labels.get(name, {})
            files.append(dict(path=name, name=ref.get('name') or Path(name).name, tag=ref.get('tag', ''),
                              role=ref.get('role', ''), **self.usage[name]))
        return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='preview.json 或 audio_preview.json')
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--draft', action='store_true', help='输出 visualUsage 草稿，拟上传项逐份填写')
    action.add_argument('--register-previews', action='store_true', help='只追加结构上仅供预览的文件摘要')
    args = parser.parse_args()
    path = args.source.resolve()
    try:
        require(path.is_relative_to(ROOT) and path.name in ('preview.json', 'audio_preview.json'), '请指定仓库内预览文件')
        usage = VisualUsage(ROOT, path, json.loads(path.read_bytes()))
        if args.draft:
            print(json.dumps(usage.files, ensure_ascii=False, indent=2))
        elif args.register_previews:
            print(f'新增仅预览登记 {usage.register_previews()} 份，未批准上传。')
        else:
            usage.check()
            print(f'{len(usage.files)} 份图像或视频用途一致。仅检查素材用途，未送审。')
    except (ValueError, KeyError, OSError, TypeError, IndexError, subprocess.CalledProcessError) as exc:
        sys.exit(f'素材用途检查未通过，{exc}')


if __name__ == '__main__':
    main()
