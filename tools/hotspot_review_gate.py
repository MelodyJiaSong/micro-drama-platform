"""热点追踪三项独立观众审查的版本闸门；不替代真实审稿。

check <期目录> --stage pre_audio|pre_video|delivery
record <期目录> --item <职责> --record <审稿人冻结JSON> --reviewer <本人上下文ID>
记录格式与材料权限见 hotspot-tracking/references/production-audience-reviews.md。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if __package__ in {None, ''}:
    sys.path.insert(0, str(REPO))
STATE = 'production/audience_reviews.json'
SCORES = {
    'language': ('naturalness', 'logical_flow', 'no_ai_tone'),
    'content': ('event_fit', 'curiosity', 'information_progress', 'two_payoffs', 'audience_relevance'),
    'visual': ('information', 'appeal', 'continuity', 'effects_rhythm', 'readability'),
}
CONCEPT_SCORES = ('clarity', 'coherence', 'context_sufficiency', 'conciseness')
INPUTS = {
    'language.zh': {'script_zh'}, 'language.en': {'script_en'},
    'content.script': {'script_zh', 'script_en', 'event_contract', 'event_map', 'selling_points'},
    'visual.design': {'storyboard', 'references', 'event_map'},
    'content.final': {'video', 'edit_timeline', 'event_contract', 'event_map', 'selling_points'},
    'visual.final': {'video', 'edit_timeline', 'subtitles'},
}


class HotspotReviewError(ValueError):
    pass


def sha(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


class HotspotReviewGate:
    def __init__(self, root: Path = REPO):
        self.root = root.resolve()

    def path(self, name: str | Path) -> Path:
        p = (self.root / name).resolve()
        if not p.is_relative_to(self.root):
            raise HotspotReviewError(f'材料须在仓库内：{name}')
        return p

    def episode(self, target: str | Path) -> Path | None:
        p = (self.root / target).resolve()
        if not p.is_relative_to(self.root):
            return None
        for owner in (p, *p.parents):
            if not owner.is_relative_to(self.root):
                break
            if not re.match(r'^t\d+_', owner.name):
                continue
            for series in owner.parents:
                if not series.is_relative_to(self.root):
                    break
                marker = series / 'hotspot_tracking.json'
                if marker.is_file():
                    if self.load(marker).get('workflow') == 'hotspot-tracking':
                        return owner
                if series == self.root / 'ai_videos/edu_videos/redian_xiangying':
                    return owner
        return None

    @staticmethod
    def load(path: Path) -> dict:
        try:
            data = json.loads(path.read_text(encoding='utf-8-sig'))
            if not isinstance(data, dict):
                raise ValueError('须为对象')
            return data
        except (OSError, ValueError) as exc:
            raise HotspotReviewError(f'缺少或损坏的热点三审材料：{path}: {exc}') from exc

    def binding(self, ref: dict) -> Path:
        if not isinstance(ref, dict) or not ref.get('path') or not ref.get('sha256'):
            raise HotspotReviewError('审查材料缺路径/SHA256')
        p = self.path(ref['path'])
        if not p.is_file() or sha(p) != ref['sha256']:
            raise HotspotReviewError(f'热点审查材料已变或缺失：{ref["path"]}')
        return p

    def planning_required(self, owner: Path) -> bool:
        for folder in owner.parents:
            if not folder.is_relative_to(self.root):
                break
            marker = folder / 'hotspot_tracking.json'
            if marker.is_file():
                return self.load(marker).get('require_module2_plan_confirmation') is True
        return False

    def creative_plan(self, owner: Path, data: dict) -> None:
        if not self.planning_required(owner):
            return
        if owner.parent.name != '03_production':
            raise HotspotReviewError('共同策划模式须先建立当前模块2详细方案，不能沿旧制作包直接续跑')
        topic = owner.parent.parent / '02_topic' / owner.name
        state_path = topic / '_internal/creative_plan.json'
        if not state_path.is_file():
            raise HotspotReviewError('模块2缺共同策划定案，尚未获得用户详细方案确认')
        plan = self.load(state_path)
        confirmation = plan.get('user_confirmation') or {}
        final = plan.get('final_plan') or {}
        revision = plan.get('revision')
        if (plan.get('status') != 'confirmed' or type(revision) is not int or revision < 1
                or plan.get('open_questions') or not confirmation.get('quote', '').strip()
                or not confirmation.get('at') or confirmation.get('revision') != revision
                or not final.get('sha256') or confirmation.get('plan_sha256') != final['sha256']):
            raise HotspotReviewError('模块2详细方案尚未由用户确认当前版本；方向选择或旧试听不算定案')
        path = self.binding(final)
        if path != topic / '03_handoff.md' or self.path(data.get('inputs', {}).get('creative_plan', '')) != path:
            raise HotspotReviewError('模块3未引用当前模块2详细定案')
        expected = {'revision': revision, 'path': final['path'], 'sha256': final['sha256']}
        if self.load(owner / 'production/state.json').get('module2_creative_plan') != expected:
            raise HotspotReviewError('模块3方案版本绑定缺失或过期，须按当前定案重新交接')

    def validate_record(self, owner: Path, data: dict, item: str, review: dict) -> None:
        if item not in INPUTS:
            raise HotspotReviewError(f'未知审查职责：{item}')
        family = item.split('.')[0]
        reviewer = review.get('reviewer')
        if not reviewer or reviewer == data.get('author') or review.get('attested_by') != reviewer:
            raise HotspotReviewError(f'{item}须由独立审稿人本人登记，作者不能代勾')
        if review.get('runtime') != data.get('runtime') or review.get('runtime') not in {'codex', 'kimi'}:
            raise HotspotReviewError(f'{item}运行时与本次制作不一致')
        if review.get('status') != 'passed' or review.get('blockers') != [] or not review.get('frozen_at'):
            raise HotspotReviewError(f'{item}未通过、未冻结或尚有必改')
        scores = review.get('scores', {})
        concept_review = data.get('mechanism_version') == 2 and family == 'content'
        if not concept_review and any(type(scores.get(k)) not in {int, float} or not 2 <= scores[k] <= 3 for k in SCORES[family]):
            raise HotspotReviewError(f'{item}评分缺失或未达2/3')
        if data.get('mechanism_version') == 2:
            if review.get('mechanism_version') != 2:
                raise HotspotReviewError(f'{item}未按当前三审职责审查，旧报告不能自动继承')
            concept_scores = review.get('concept_scores', {})
            if family == 'content' and any(
                type(concept_scores.get(k)) not in {int, float} or not 2 <= concept_scores[k] <= 3
                for k in CONCEPT_SCORES
            ):
                raise HotspotReviewError(f'{item}概念清晰/连贯/上下文/简练评分缺失或未达2/3')
        refs = review.get('inputs', {})
        required_inputs = set(INPUTS[item])
        if concept_review:
            required_inputs = {'script_zh', 'script_en'}
            if item.endswith('.final'):
                required_inputs |= {'video', 'edit_timeline', 'subtitles'}
        if family in {'content', 'visual'} and not concept_review and self.planning_required(owner):
            required_inputs |= {'creative_plan'}
        if not required_inputs <= refs.keys():
            raise HotspotReviewError(f'{item}缺少必读输入：{sorted(required_inputs - refs.keys())}')
        for key, ref in refs.items():
            p = self.binding(ref)
            expected = data.get('inputs', {}).get(key)
            if not expected or p != self.path(expected):
                raise HotspotReviewError(f'{item}绑定了错误版本的位置：{key}')
            fixed = {'script_zh': owner / 'script.md', 'script_en': owner / 'script.en.md',
                     'event_map': owner / 'production/event_map.json'}.get(key)
            if fixed and p != fixed:
                raise HotspotReviewError(f'{item}不能用归档文件替代当前{key}')
            if key in {'references', 'subtitles', 'phone_frames', 'video_phone_frames'}:
                files = self.load(p).get('files')
                if not isinstance(files, list) or not files:
                    raise HotspotReviewError(f'{key}须列出实际文件与SHA256')
                for file in files:
                    self.binding(file)
        self.binding(review.get('report', {}))
        if family == 'visual':
            self.phone_visual_record(owner, data, item, review)
        if item == 'content.script' and not concept_review and review.get('counterfactual') != 'passed':
            raise HotspotReviewError('内容审缺少本次热点替换测试')
        if item.endswith('.final'):
            coverage = review.get('coverage', {})
            if coverage.get('scope') != 'actual_video' or not coverage.get('method') or not coverage.get('ranges'):
                raise HotspotReviewError(f'{item}须审实际成片并说明覆盖')
            if coverage.get('unverified') != [] or (family == 'visual' and coverage.get('motion_reviewed') is not True):
                raise HotspotReviewError(f'{item}动态/实际成片范围尚未审完')
            duration = coverage.get('duration_seconds', 0)
            end = 0.0
            for start, stop in sorted(coverage['ranges']):
                if start > end + .1 or stop <= start:
                    raise HotspotReviewError(f'{item}观看时段有未覆盖区间')
                end = max(end, stop)
            if duration <= 0 or end < duration - .1:
                raise HotspotReviewError(f'{item}观看时段不足整片')

    def phone_visual_record(self, owner: Path, data: dict, item: str, review: dict) -> None:
        state = owner / 'production/state.json'
        if not state.is_file() or not self.load(state).get('require_phone_visual_review'):
            return
        from PIL import Image
        key = 'video_phone_frames' if item.endswith('.final') else 'phone_frames'
        ref = review.get('inputs', {}).get(key)
        observation = review.get('phone_review', {})
        if not ref or not observation.get('method') or observation.get('size') != [360, 640]:
            raise HotspotReviewError('视觉审查缺360×640手机整图及真实查看记录')
        manifest = self.load(self.binding(ref))
        files = manifest.get('files', [])
        languages = self.load(state).get('phone_review_languages', ['zh', 'en'])
        shots = {row['key'] for row in self.load(self.path(data['inputs']['storyboard'])).get('shots', [])}
        expected = {(lang, shot) for lang in languages for shot in shots}
        covered = set()
        actual = set()
        for row in files:
            path = self.binding(row)
            with Image.open(path) as picture:
                if picture.size != (360, 640):
                    raise HotspotReviewError('手机审查材料必须是360×640完整画面')
            actual.add((row.get('language'), row.get('shot'), row['path']))
        for row in observation.get('coverage', []):
            entry = (row.get('language'), row.get('shot'), row.get('path'))
            if entry not in actual or not row.get('observed', '').strip():
                raise HotspotReviewError('手机逐镜观察缺实际材料或具体所见')
            covered.add(entry[:2])
        if not expected or covered != expected:
            raise HotspotReviewError('手机整图审查未覆盖当前全部镜头与制作语言')

    def event_map(self, data: dict) -> None:
        contract = self.load(self.path(data['inputs']['event_contract']))
        mapping = self.load(self.path(data['inputs']['event_map']))
        scripts = [self.path(data['inputs'][f'script_{lang}']).read_text(encoding='utf-8') for lang in ['zh', 'en']]
        line_ids = set.intersection(*(set(re.findall(r'^\s*-\s+(l\d+):', s, re.M)) for s in scripts))
        shot_ids = {s['key'] for s in self.load(self.path(data['inputs']['storyboard'])).get('shots', [])}
        if not contract.get('event_id') or mapping.get('event_id') != contract['event_id']:
            raise HotspotReviewError('本次热点事件ID缺失或不一致')
        facts = {f['id'] for f in contract.get('facts', []) if f.get('current_event') is True and f.get('sources')}
        points = contract.get('selling_points', [])
        if len(points) != 2 or len({p.get('id') for p in points}) != 2:
            raise HotspotReviewError('事件合同须恰好两个不同卖点')
        for point in points:
            used = set(point.get('fact_ids', [])) & facts
            rows = [r for r in mapping.get('mappings', []) if r.get('point_id') == point['id']]
            if any(not set(r.get('line_ids', [])) <= line_ids or not set(r.get('shot_ids', [])) <= shot_ids for r in rows):
                raise HotspotReviewError(f'{point["id"]}映射引用不存在的台词或镜头')
            if not used or not point.get('asset_ids') or not any(
                set(r.get('fact_ids', [])) & used and r.get('line_ids') and r.get('shot_ids') for r in rows
            ):
                raise HotspotReviewError(f'{point.get("id")}缺本次事实→台词/镜头映射或素材')

    def check(self, target: str | Path, stage: str = 'pre_audio') -> None:
        owner = self.episode(target)
        if owner is None:
            return
        if stage not in {'pre_audio', 'pre_video', 'delivery'}:
            raise HotspotReviewError(f'未知关卡：{stage}')
        data = self.load(owner / STATE)
        self.creative_plan(owner, data)
        for folder in owner.parents:
            if not folder.is_relative_to(self.root):
                break
            marker = folder / 'hotspot_tracking.json'
            if marker.is_file():
                required_version = self.load(marker).get('require_three_review_version')
                if required_version is not None and data.get('mechanism_version') != required_version:
                    raise HotspotReviewError('本系列要求新版三审机制，须按当前职责独立复审')
                break
        if data.get('schema_version') != 1 or not data.get('author') or data.get('runtime') not in {'codex', 'kimi'}:
            raise HotspotReviewError('热点三审缺当前作者/运行时/格式版本')
        required = ['language.zh', 'language.en', 'content.script', 'visual.design']
        if stage == 'delivery':
            required += ['content.final', 'visual.final']
        identities: dict[str, set[str]] = {}
        for item in required:
            record = data.get('reviews', {}).get(item)
            if not isinstance(record, dict):
                raise HotspotReviewError(f'热点三审缺少：{item}')
            self.validate_record(owner, data, item, record)
            identities.setdefault(item.split('.')[0], set()).add(record['reviewer'])
        if any(identities[a] & identities[b] for a, b in [('language', 'content'), ('language', 'visual'), ('content', 'visual')]):
            raise HotspotReviewError('台词/内容/视觉必须为三个独立上下文，不能一人包办')
        try:
            self.event_map(data)
        except (KeyError, TypeError) as exc:
            raise HotspotReviewError(f'本次热点合同或映射格式不完整：{exc}') from exc

    def check_speech(self, target: str | Path, spec: dict) -> None:
        """把真正送去配音的文字与当前受审稿对应，避免新审查配旧清单。"""
        owner = self.episode(target)
        if owner is None:
            return
        def normalized(text: str) -> str:
            return re.sub(r'\s+', ' ', text).strip()
        allowed = set()
        by_line: dict[tuple[str, str], set[str]] = {}
        for lang, script in [('zh', 'script.md'), ('en', 'script.en.md')]:
            manifest = self.load(owner / f'_internal/audio_manifest.{lang}.json')
            texts = [ln['text'] for scene in manifest['scenes'] for shot in scene['shots'] for ln in shot['lines']]
            pairs = re.findall(r'^\s*-\s+(l\d+):\s*(.+)$', (owner / script).read_text(encoding='utf-8'), re.M)
            current = [text for _, text in pairs]
            current = [re.sub(r'\s*\[(?:停|pause)\s*[\d.]+\]\s*$', '', s) for s in current]
            if list(map(normalized, texts)) != list(map(normalized, current)):
                raise HotspotReviewError(f'{lang}配音清单与当前已审台词不一致')
            for (line_id, _), text in zip(pairs, texts):
                variants = {normalized(text)}
                allowed.add(normalized(text))
                text = re.sub(r'\{[^|{}]*\|([^{}]*)\}', r'\1', text)
                text = re.sub(r'[（(][^）)]*[）)]', '', text)
                for display, reading in manifest.get('say', {}).items():
                    text = text.replace(display, reading)
                allowed.add(normalized(text))
                variants.add(normalized(text))
                by_line[(lang, line_id)] = variants
        submitted = [ln['text'] for scene in spec['scenes'] for shot in scene['shots'] for ln in shot['lines']] if 'scenes' in spec else [ln['text'] for ln in spec.get('items', [])]
        # A remote engine may require shorter utterances. Accept only an explicit,
        # complete, ordered partition of one currently approved line, never arbitrary substrings.
        for contract in spec.get('speech_segments', []):
            if not isinstance(contract, dict):
                raise HotspotReviewError('分句配音需当前原句与完整有序分段合同')
            parts = contract.get('segments')
            source = by_line.get((contract.get('lang'), contract.get('source_line')))
            if (not source or not isinstance(parts, list) or not 2 <= len(parts) <= 8
                    or any(not isinstance(p, str) or not p.strip() for p in parts)
                    or normalized(''.join(parts)) not in source
                    or not set(map(normalized, parts)) <= set(map(normalized, submitted))):
                raise HotspotReviewError('分句配音必须完整、按原序拼回当前已审原句，并列出全部实际分段')
            allowed.update(map(normalized, parts))
        if any(normalized(t) not in allowed for t in submitted):
            raise HotspotReviewError('实际配音文字不属于当前已审台词；旧清单不可沿用新通过')

    def record(self, target: str | Path, item: str, source: Path, reviewer: str) -> None:
        owner = self.episode(target)
        if owner is None:
            raise HotspotReviewError('目标不是热点追踪的一期')
        from tools.review_run import RunLock
        with RunLock(owner / 'production', timeout=30):
            data = self.load(owner / STATE)
            review = self.load(source)
            if reviewer != review.get('reviewer') or reviewer != review.get('attested_by'):
                raise HotspotReviewError('登记者与冻结记录的审稿人不一致')
            self.validate_record(owner, data, item, review)
            existing = data.setdefault('reviews', {}).get(item)
            if existing:
                raise HotspotReviewError('已有审查不得覆写；修订时先归档当前登记再建新轮')
            data['reviews'][item] = review
            (owner / STATE).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['check', 'record'])
    parser.add_argument('episode')
    parser.add_argument('--stage', choices=['pre_audio', 'pre_video', 'delivery'], default='pre_audio')
    parser.add_argument('--item', choices=list(INPUTS))
    parser.add_argument('--record', type=Path)
    parser.add_argument('--reviewer')
    args = parser.parse_args()
    gate = HotspotReviewGate()
    try:
        if args.action == 'record':
            if not args.item or not args.record or not args.reviewer:
                parser.error('record需要--item、--record与--reviewer')
            gate.record(args.episode, args.item, args.record, args.reviewer)
        else:
            gate.check(args.episode, args.stage)
        print('热点三审版本检查通过（语义与实际观看以独立报告为准）')
        return 0
    except (HotspotReviewError, KeyError, TypeError) as exc:
        print(f'热点三审未通过：{exc}')
        return 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
