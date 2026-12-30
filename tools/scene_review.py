"""按场追加看片记录。prepare 仅创建等待用户明确出片授权的本机清单。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import uuid
from pathlib import Path
from typing import Any

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import video_review as review

Data = dict[str, Any]
BASE = '/video-review/scenes'
EPISODES = '/video-review/episodes'
PREFIXES = {'xianjian_retake': 'XJ'}


def read(path: Path) -> Data:
    return json.loads(path.read_text(encoding='utf8'))


def local(name: str) -> Path:
    p = (review.ROOT / name).resolve()
    p.relative_to((review.ROOT / 'ai_videos').resolve())
    return p


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as file:
        for block in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


class Scene:
    def __init__(self, drama: str, episode: str, scene: str):
        if not (re.fullmatch(r'[\w-]+', drama) and re.fullmatch(r'ep\d+', episode)
                and re.fullmatch(r's\d+', scene)):
            raise ValueError('剧、集或场编号无效')
        self.key = [drama, episode, scene]
        self.episode = local(f'ai_videos/{drama}/episodes/{episode}')
        self.folder = self.episode / '_internal/scene_reviews' / scene
        self.url = BASE + '/' + '/'.join(self.key)
        self.rounds = [read(p) for p in sorted(self.folder.glob('[0-9][0-9][0-9][0-9].json'))]
        self.latest = {i['id']: i for r in self.rounds for i in r['issues']}
        # Append-only rounds keep each id's first insertion position, even when updated.
        prefix = f"{PREFIXES.get(drama, 'D_'+drama)}-{episode.upper()}-{scene.upper()}"
        self.codes = {uid: f'{prefix}-{n:02}' for n, uid in enumerate(self.latest, 1)}
        self.receipts: dict[str, str] = {}
        self.receipt_history: dict[tuple[str, int], str] = {}
        versions = {i['id']: n for n, r in enumerate(self.rounds, 1) for i in r['issues']}
        for p in review.QUEUE.glob('*/clicked.json'):
            record = review.load(p.parent.name)
            info = record.get('episode', {}).get('scenes', {}).get(scene, record.get('scene', {}))
            if info.get('key') == self.key:
                for uid, n in info['issues'].items():
                    self.receipt_history[uid, n] = p.parent.name
                    if versions.get(uid) == n:
                        self.receipts[uid] = p.parent.name
        self.pending = [i for i in self.latest.values() if i['state'] == 'pending' and i['id'] not in self.receipts]
        self.binding = dict(key=self.key, revision=review.fingerprint(self.rounds),
                            issues={i['id']: versions[i['id']] for i in self.pending})
        self.name = next((r['name'] for r in reversed(self.rounds) if r.get('name')), '')
        self.part = self.rounds[-1]['before'].get('part', episode) if self.rounds else episode

    def storyboard(self, name: str) -> Data:
        if not re.fullmatch(r'[\w-]+', name):
            raise ValueError('无效的故事板预览目录')
        folder = self.episode / 'previews' / name
        data = read(folder / 'audio_preview.json')
        if not any(i.get('chapter') == self.key[-1] for i in data['items']):
            raise ValueError('故事板预览中缺少本场')
        return dict(path=folder.relative_to(review.ROOT).as_posix(), sha256=sha(local(data['audio'])))

    def preview(self, name: str, shots: list[str]) -> Data:
        if not re.fullmatch(r'[\w-]+', name):
            raise ValueError('无效预览名')
        p = self.episode / 'previews' / name
        data = read(p / 'preview.json')
        if sha(local(data['video'])) != data['sha256']:
            raise ValueError('预览视频指纹不符')
        items = {}
        for key in shots:
            matches = [i for i in data['items'] if i.get('key', i.get('shot')) == key
                       or f"{i.get('chapter')}_{i.get('shot')}" == key]
            if len(matches) != 1:
                raise ValueError(f'{name} 需唯一定位 {key}')
            items[key] = {k: matches[0].get(k, '') for k in
                          ('title', 'detail', 'image', 'subtitle', 't', 'end')}
        result = dict(path=p.relative_to(review.ROOT).as_posix(), video=data['video'],
                      sha256=data['sha256'], items=items)
        if re.fullmatch('ep[0-9]+', str(data.get('part', ''))):
            result['part'] = data['part']
        return result

    def append(self, entry: Data) -> None:
        ids: set[str] = set()
        shots: dict[str, None] = {}
        for issue in entry['issues']:
            uid = issue['id']
            if uid in ids or not re.fullmatch(r'[\w-]+', uid):
                raise ValueError('同轮问题编号不得重复或为空')
            ids.add(uid)
            if (issue['origin'] not in ('user', 'review') or issue['state'] not in
                    ('edited', 'pending', 'closed', 'noted') or not issue['shots'] or
                    not all(issue[k].strip() for k in ('problem', 'solution'))):
                raise ValueError('需来源、状态、镜号、问题与方案')
            for key in issue['shots']:
                if not re.fullmatch(self.key[-1] + r'_st\d+[a-z]?', key):
                    raise ValueError('同一页只收录这一场')
                shots[key] = None
            if not issue.get('materials') and not issue.get('missing'):
                raise ValueError('需列出实用素材或注明缺件')
            analysis = issue.get('analysis')
            fields = ('cause', 'precheck', 'miss', 'prevention', 'decision', 'rationale', 'evidence')
            if not isinstance(analysis, dict) or not all(
                isinstance(analysis.get(k), str) and analysis[k].strip() for k in fields
            ):
                raise ValueError('问题缺少四项复盘或依据。需明确视频生成前能判断什么，未执行的检查须注明')
            for m in issue.get('materials', []):
                if 'take' in m:
                    p = local(m['take'])
                    p.relative_to(self.episode / 'scenes' / self.key[-1])
                    g = read(p / 'generation.json')
                    m.update(prompt=(p/'prompt.txt').relative_to(review.ROOT).as_posix(),
                             video=(p/g['video']).relative_to(review.ROOT).as_posix(),
                             label=g['key']+' · '+g['take'], model=g['model'],
                             spec=f"{g['duration_s']} 秒 · {g['resolution']} · {g['ratio']}",
                             refs=[dict(tag=f['tag'], role=f['role'], kind=f['kind'],
                                        path=m.get('archive', {}).get(f['tag'], f['src']),
                                        sha256=f['sha256']) for f in g['refs']])
                if 'prompt' in m:
                    m['promptHash'] = sha(local(m['prompt']))
                if 'video' in m:
                    m['videoHash'] = sha(local(m['video']))
                for f in m['refs']:
                    if sha(local(f['path'])) != f['sha256']:
                        raise ValueError(f"参考文件已变 {f['path']}")
        if not ids or not entry['title'].strip():
            raise ValueError('需轮次标题及问题')
        if entry.get('storyboard'):
            entry['storyboard'] = self.storyboard(entry['storyboard'])
        elif self.rounds and self.rounds[-1].get('storyboard'):
            previous = self.rounds[-1]['storyboard']
            entry['storyboard'] = self.storyboard(Path(previous['path']).name)
            if entry['storyboard'] != previous:
                raise ValueError('原故事板音频已改变，请指定新版本')
        else:
            raise ValueError('请在 storyboard 指定本集有声预览目录')
        for field in ('before', 'after'):
            if entry.get(field):
                entry[field] = self.preview(entry[field], list(shots))
        if not entry.get('before') or (any(i['state']=='edited' for i in entry['issues']) and not entry.get('after')):
            raise ValueError('已剪辑的问题需提供修改前后版本')
        entry['at'] = review.now()
        self.folder.mkdir(exist_ok=True, parents=True)
        dest = self.folder / f'{len(self.rounds)+1:04}.json'
        tmp = self.folder / (uuid.uuid4().hex + '.tmp')
        try:
            tmp.write_text(json.dumps(entry, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
            dest.hardlink_to(tmp)
        finally:
            tmp.unlink(missing_ok=True)


class Episode:
    def __init__(self, drama: str, episode: str):
        if not re.fullmatch(r'[\w-]+', drama) or not re.fullmatch(r'ep\d+', episode):
            raise ValueError('剧或集编号无效')
        self.key = [drama, episode]
        self.episode = local(f'ai_videos/{drama}/episodes/{episode}')
        self.url = EPISODES + '/' + '/'.join(self.key)
        folder = self.episode / '_internal/scene_reviews'
        keys = [p.parent.name for p in folder.glob('s*/0001.json') if re.fullmatch('s[0-9]+',p.parent.name)]
        scenes = [Scene(drama, episode, key) for key in sorted(keys, key=lambda k: int(k[1:]))]
        # Several displayed episodes can share one physical production folder.
        self.related = [s for s in scenes if s.part != episode and not s.receipt_history
                        and all(i['state'] == 'noted' for i in s.latest.values())]
        self.scenes = [s for s in scenes if s not in self.related]
        self.pending = [i for s in self.scenes for i in s.pending]
        self.receipts = {batch for s in self.scenes for batch in s.receipt_history.values()}
        self.binding = dict(key=self.key, scenes={s.key[-1]:s.binding for s in self.scenes})
        self.pointer = review.active_file(None, self.binding)

    def reasons(self) -> dict[str, str]:
        reasons: dict[str, list[str]] = {}
        for scene in self.scenes:
            for i in scene.pending:
                code = scene.codes[i['id']]
                if not i.get('groups'):
                    raise ValueError(f'{code} 未指定重出组')
                for group in dict.fromkeys(i['groups']):
                    reasons.setdefault(group, []).append(f"{code}　{i['problem']}。{i['solution']}")
        if not reasons:
            raise ValueError('本集没有待重出的问题')
        return {g: '\n'.join(lines) for g, lines in reasons.items()}

    def validate(self, plan: Data) -> None:
        local(plan['source']).relative_to(self.episode)
        reasons = self.reasons()
        if {r['group']: r['reason'] for r in plan['rows']} != reasons:
            raise ValueError('生成清单与本集待处理问题不一致')
        members = {}
        for row in plan['rows']:
            group = row['group']
            allowed = {k for i in self.pending if group in i['groups'] for k in i['shots']}
            actual = {s['key'].removeprefix('ep'+str(int(self.key[1][2:]))+'_') for s in row['shots']}
            if group in members or not actual <= allowed or len(actual) != len(row['shots']):
                raise ValueError('清单只能包含明确列出的镜头，组号不可重复')
            members[group] = actual
        for issue in self.pending:
            shots = set(issue['shots'])
            parts = [members[g] & shots for g in issue['groups']]
            if not all(parts) or set.union(*parts) != shots:
                raise ValueError('清单没有覆盖待处理镜头')

    def prepare(self, source: str) -> str:
        plan = review.snapshot(source, self.reasons())
        self.validate(plan)
        old = self.current()
        if old and old[1]['plan'] == plan:
            return old[0]
        return review.save(plan, episode=self.binding)

    def current(self) -> tuple[str, Data] | None:
        if not self.pointer.is_file():
            return None
        batch = self.pointer.read_text(encoding='ascii')
        record = review.load(batch)
        if record.get('episode') != self.binding or not review.current(batch, record['plan']):
            return None
        self.validate(record['plan'])
        return batch, record


def active(batch: str, record: Data) -> bool:
    if 'episode' not in record:
        return 'scene' not in record
    pair = Episode(*record['episode']['key']).current()
    return bool(pair and pair[0] == batch)


def lookup(code: str) -> Data:
    prefix, ep, scene, number = code.strip().rsplit('-', 3)
    aliases = {v:k for k,v in PREFIXES.items()}
    drama = prefix[2:] if prefix.startswith('D_') else aliases.get(prefix.upper(), '')
    s = Scene(drama, ep.lower(), scene.lower())
    canonical = f"{PREFIXES.get(drama, 'D_'+drama)}-{ep.upper()}-{scene.upper()}-{number}"
    uid = next((uid for uid, key in s.codes.items() if key == canonical), None)
    if not uid:
        raise ValueError('未找到此问题编号')
    history = [dict(round=n, title=r['title'], shots=i['shots'], problem=i['problem'],
                    solution=i['solution'], state=i['state'], analysis=i.get('analysis'))
               for n,r in enumerate(s.rounds, 1) for i in r['issues'] if i['id']==uid]
    return dict(code=canonical, id=uid, scene=s.key, history=history, receipt=s.receipts.get(uid),
                url='http://127.0.0.1:8766'+s.url+'#'+canonical)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('lookup', help='按复盘编号回查历次反馈').add_argument('code')
    for action in ('append', 'prepare'):
        cmd = actions.add_parser(action)
        cmd.add_argument('drama')
        cmd.add_argument('episode')
        if action == 'append':
            cmd.add_argument('scene')
        cmd.add_argument('source', help='本轮问题 JSON 或已验收的拟出片预览 JSON')
    a = parser.parse_args()
    if a.action == 'lookup':
        try:
            print(json.dumps(lookup(a.code), ensure_ascii=False, indent=2))
        except ValueError:
            parser.error('问题编号无效或不存在')
        return
    if a.action == 'append':
        Scene(a.drama, a.episode, a.scene).append(read(Path(a.source)))
    ep = Episode(a.drama, a.episode)
    if a.action == 'prepare':
        print('仅送审', ep.prepare(a.source))
    print('http://127.0.0.1:8766' + ep.url)


if __name__ == '__main__':
    main()
