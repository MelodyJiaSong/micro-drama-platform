"""教学原生音轨试片、最终音轨与局部修补的版本化检查包。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from difflib import SequenceMatcher
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class NativeReviewError(ValueError):
    pass


class NativeMediaReview:
    def __init__(self, episode: Path):
        self.episode = episode.resolve()

    @staticmethod
    def load(path: Path) -> Any:
        return json.loads(path.read_text(encoding='utf-8'))

    @staticmethod
    def save(path: Path, value: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    @staticmethod
    def sha(path: Path) -> str:
        with path.open('rb') as stream:
            return hashlib.file_digest(stream, 'sha256').hexdigest()

    def path(self, value: str | Path) -> Path:
        relative = Path(value)
        if relative.parts and relative.parts[0] == 'reviews':
            relative = Path('_internal') / relative
        path = (self.episode / relative).resolve()
        if not path.is_relative_to(self.episode):
            raise NativeReviewError('检查包、媒体和证据须在本期目录内')
        return path

    def lexicon(self) -> dict[str, Any]:
        path = self.episode / 'pronunciation.json'
        if not path.is_file():
            raise NativeReviewError('缺 pronunciation.json：先列术语和代表原生试片')
        spec = self.load(path)
        if set(spec) != {'version', 'terms', 'pilots', 'no_terms_reason'} or spec['version'] != 1:
            raise NativeReviewError('pronunciation.json 字段或版本不符')
        identifiers = set()
        for term in spec['terms']:
            if set(term) != {'id', 'lang', 'display', 'spoken', 'asr_forms', 'shots', 'speakers'}:
                raise NativeReviewError('术语须含 id/lang/display/spoken/asr_forms/shots/speakers')
            if term['id'] in identifiers or not all(term.get(k) for k in ('id', 'lang', 'display', 'spoken', 'asr_forms', 'shots', 'speakers')):
                raise NativeReviewError('术语字段为空或 id 重复')
            identifiers.add(term['id'])
        if not spec['terms'] and not str(spec['no_terms_reason']).strip():
            raise NativeReviewError('无术语也须写明 no_terms_reason')
        for lang, pilot in spec['pilots'].items():
            if set(pilot) != {'keys', 'review'} or not pilot['keys'] or not pilot['review']:
                raise NativeReviewError('每种语言须指定代表片段 keys 和检查包 review')
            if any(len(key.split('/')) != 3 or key.split('/')[1] != lang for key in pilot['keys']):
                raise NativeReviewError('试片 key 须为 shot/lang/segment_NN')
            if (spec['terms'] and any(t['lang'] == lang for t in spec['terms'])
                    and not any(t['lang'] == lang and any(k.split('/')[0] in t['shots'] for k in pilot['keys'])
                                for t in spec['terms'])):
                raise NativeReviewError(f'{lang} 试片必须覆盖至少一个难读术语')
            self.path(pilot['review'])
        return spec

    def notes(self, lang: str, shot: str, dialogue: str | None = None, speakers: list[str] | None = None) -> str:
        if not (self.episode / 'pronunciation.json').exists():
            return ''
        terms = [t for t in self.lexicon()['terms'] if t['lang'] == lang and shot in t['shots']]
        if dialogue is not None:
            folded = dialogue.casefold()
            terms = [t for t in terms if t['display'].casefold() in folded]
        aliases = {'林': '林', 'Lin': '林', '阿凯': '阿凯', 'Kai': '阿凯'}
        actual_speakers = {aliases.get(name, name) for name in speakers} if speakers is not None else None
        rows = []
        for term in terms:
            names = term['speakers']
            if actual_speakers is not None:
                names = [name for name in names if aliases.get(name, name) in actual_speakers]
            if names:
                rows.append(f'发音提示（不显示在画面）：{term["display"]}读作{term["spoken"]}；说话者：{", ".join(names)}。')
        return '\n'.join(rows)

    def best_effort_override(self, lang: str, signature: str) -> bool:
        path = self.episode / 'native_generation_override.json'
        if not path.is_file():
            return False
        data = self.load(path)
        return (data.get('version') == 1
                and data.get('scope') == 'generate_remaining_best_effort_draft'
                and data.get('audio_qc_pass') is False
                and data.get('not_final_qc') is True
                and bool(str(data.get('user_exact_words', '')).strip())
                and bool(data.get('known_issues'))
                and lang in data.get('allowed_languages', [])
                and data.get('pilot_signatures', {}).get(lang) == signature)

    def targeted_revision_override(self, key: str, signature: str) -> bool:
        path = self.episode / 'native_revision_authorization.json'
        if not path.is_file():
            return False
        data = self.load(path)
        lang = key.split('/')[1]
        return (data.get('version') == 1
                and data.get('scope') == 'final_targeted_visual_retake'
                and data.get('audio_qc_pass') is False
                and data.get('not_final_qc') is True
                and bool(str(data.get('user_exact_words', '')).strip())
                and key in data.get('allowed_keys', [])
                and data.get('pilot_signatures', {}).get(lang) == signature)

    def allow_submit(self, key: str, signature: str) -> None:
        lang = key.split('/')[1]
        pilot = self.lexicon()['pilots'].get(lang)
        if not pilot:
            raise NativeReviewError(f'{lang} 缺代表原生试片配置')
        if key in pilot['keys']:
            return
        package = self.path(pilot['review'])
        data = self.load(package / 'package.json') if (package / 'package.json').is_file() else {}
        if data.get('pilot_signature') != signature or set(data.get('pilot_keys', [])) != set(pilot['keys']):
            raise NativeReviewError(f'{lang} 原生试片未验或资料已变化；先检查 {pilot["keys"]}')
        if self.best_effort_override(lang, signature) or self.targeted_revision_override(key, signature):
            return
        self.gate(package, visual=False)

    def prepare(self, video: str, timeline: str, lang: str, output: str,
                changed: list[str], ledger: str | None = None, pilot_signature: str | None = None,
                pilot_keys: list[str] | None = None) -> dict[str, Any]:
        self.lexicon()
        destination = self.path(output)
        if (destination / 'package.json').exists():
            raise NativeReviewError('检查包已存在；新版本请另起目录，避免覆盖证据')
        movie, timeline_path = self.path(video), self.path(timeline)
        media = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                                          '-show_entries', 'stream=avg_frame_rate', '-of', 'json', str(movie)],
                                         check=True, capture_output=True, text=True).stdout)
        frame_margin = 1 / float(Fraction(media['streams'][0]['avg_frame_rate'])) + 0.001
        cut = self.load(timeline_path)
        if cut.get('lang') != lang:
            raise NativeReviewError('时间线语言与检查语言不符')
        rows = cut['shots']
        ids = [row['id'] for row in rows]
        if len(ids) != len(set(ids)) or set(changed) - set(ids):
            raise NativeReviewError('镜头 id 重复或 changed 不在当前时间线')
        if pilot_keys:
            actual_keys = {part['key'] for row in rows for part in row.get('segments', [])}
            if set(pilot_keys) != actual_keys:
                raise NativeReviewError('试片时间线须准确包含配置的原生片段，不能拿别的成片代替')
        indices = {j for i, key in enumerate(ids) if key in changed for j in (i - 1, i, i + 1) if 0 <= j < len(ids)}
        scope = [row for i, row in enumerate(rows) if not changed or i in indices]
        destination.mkdir(parents=True, exist_ok=True)
        audio = destination / 'encoded_audio.flac'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(movie), '-vn', '-ac', '1', '-ar', '16000', str(audio)], check=True)
        sources = self.load(self.path(ledger)) if ledger else self.sources(rows)
        material = self.materials(sources)
        if {row['shot'] for row in material} != set(ids):
            raise NativeReviewError('实际片源表须覆盖当前时间线全部镜头，不得漏记或多记')
        duplicates = []
        for index, left in enumerate(material):
            for right in material[index + 1:]:
                if left['sha256'] == right['sha256'] and left['shot'] != right['shot'] and max(left['in'], right['in']) < min(left['out'], right['out']):
                    duplicates.append({'id': f'reuse{len(duplicates) + 1}', 'shots': [left['shot'], right['shot']], 'source': left['path'], 'notes': [left['note'], right['note']]})
        frames = []
        for row in scope:
            start, duration = float(row['offset']), float(row['duration'])
            for number, fraction in enumerate((0.05, 0.5, 0.95)):
                target = destination / f'{row["id"]}_{number}.jpg'
                timestamp = start + min(fraction * duration, max(0, duration - frame_margin))
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(timestamp), '-i', str(movie), '-frames:v', '1', '-vf', 'scale=640:-2,format=yuvj420p', str(target)], check=True)
                if not target.is_file():
                    raise NativeReviewError(f'抽帧失败：{row["id"]}；检查时间线与实际媒体时长')
                frames.append(target.relative_to(self.episode).as_posix())
        inputs = {value: self.sha(self.path(value)) for value in (video, timeline, 'pronunciation.json')}
        if ledger:
            inputs[ledger] = self.sha(self.path(ledger))
        for source in material:
            inputs[source['path']] = source['sha256']
        result = {'version': 1, 'lang': lang, 'video': video, 'timeline': timeline, 'inputs': inputs,
                  'audio': audio.relative_to(self.episode).as_posix(), 'audio_sha256': self.sha(audio),
                  'scope': [r['id'] for r in scope], 'changed': changed, 'sources': material,
                  'duplicates': duplicates, 'frames': frames,
                  'pilot_signature': pilot_signature, 'pilot_keys': pilot_keys or [],
                  'checks': {'remote_asr': 'not_run', 'listening': 'not_reviewed', 'visual': 'not_reviewed'},
                  'limits': ['抽帧只供定位；整镜及相邻镜头须连续观看。', '片源登记不能发现已烘焙在不同文件中的相同画面。', 'ASR不证明声调、音色、自然度或口型。']}
        self.save(destination / 'package.json', result)
        self.save(destination / 'review_template.json', {
            'video_sha256': inputs[video], 'by': '', 'audio': 'not_reviewed', 'visual': 'not_reviewed',
            'evidence': '', 'term_dispositions': {}, 'reuse_dispositions': {}})
        return result

    @staticmethod
    def sources(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result = []
        for row in rows:
            for part in row.get('segments') or [row]:
                source = part.get('source') or part.get('video')
                if not source:
                    raise NativeReviewError(f'{row["id"]}缺实际片源，请提供 --ledger')
                start = float(part.get('source_in', 0))
                result.append({'shot': row['id'], 'path': source, 'in': start,
                               'out': float(part.get('source_out', start + float(part['duration']))), 'note': ''})
        return result

    def materials(self, sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result = []
        for row in sources:
            if set(row) != {'shot', 'path', 'in', 'out', 'note'} or not 0 <= row['in'] < row['out']:
                raise NativeReviewError('片源登记须含 shot/path/in/out/note 和有效区间')
            result.append(row | {'sha256': self.sha(self.path(row['path']))})
        return result

    def current(self, package: Path) -> dict[str, Any]:
        data = self.load(package / 'package.json')
        for value, digest in data['inputs'].items():
            if self.sha(self.path(value)) != digest:
                raise NativeReviewError(f'检查材料已失效：{value}')
        if self.sha(self.path(data['audio'])) != data['audio_sha256']:
            raise NativeReviewError('最终编码音轨提取物已变化')
        return data

    def transcribe(self, package: Path, authorization: str) -> None:
        from tools.media_client import MediaClient
        from tools.service_request import RequestLog
        data = self.current(package)
        target = package / 'transcript.json'
        if target.exists():
            raise NativeReviewError('已有转写记录；请核对或恢复，不能自动重提')
        client, log = MediaClient(), RequestLog(self.episode)
        argv = ['transcribe', '--audio', str(self.path(data['audio'])), '--out', str(target), '--authorization', authorization]
        log.invoke('media_generation_service', 'creation transcribe', {'argv': argv}, lambda: client.provider_cli('creation', argv))
        transcript = self.load(target)
        if transcript.get('http_status') != 200 or transcript.get('source_sha256') != data['audio_sha256']:
            raise NativeReviewError('远程转写未完成或源指纹不符；保留记录，不重提')
        data['checks']['remote_asr'] = 'completed'
        data['transcript'] = {'path': target.relative_to(self.episode).as_posix(), 'sha256': self.sha(target)}
        words = transcript['actual_transcription'].get('words', [])
        timeline = self.load(self.path(data['timeline']))
        data['term_flags'] = []
        data['dialogue_comparison'] = []
        normalize = lambda text: re.sub(r'[^\w]', '', text).casefold()
        for term in self.lexicon()['terms']:
            if term['lang'] != data['lang']:
                continue
            for shot in timeline['shots']:
                if shot['id'] not in term['shots'] or shot['id'] not in data['scope']:
                    continue
                expected = ''.join(line['text'] for line in timeline.get('subtitles', []) if line.get('shot') == shot['id'])
                if normalize(term['display']) not in normalize(expected):
                    continue
                start, end = float(shot['offset']), float(shot['offset']) + float(shot['duration'])
                text = ''.join(w.get('text', '') for w in words if float(w.get('end', 0)) > start and float(w.get('start', 0)) < end)
                if not any(normalize(form) in normalize(text) for form in term['asr_forms']):
                    data['term_flags'].append(f'{shot["id"]}:{term["id"]}')
        for shot in timeline['shots']:
            if shot['id'] not in data['scope']:
                continue
            start, end = float(shot['offset']), float(shot['offset']) + float(shot['duration'])
            actual = ''.join(w.get('text', '') for w in words if float(w.get('end', 0)) > start and float(w.get('start', 0)) < end)
            expected = ''.join(line['text'] for line in timeline.get('subtitles', []) if line.get('shot') == shot['id'])
            similarity = SequenceMatcher(None, normalize(expected), normalize(actual)).ratio()
            data['dialogue_comparison'].append({'shot': shot['id'], 'expected': expected, 'actual_asr': actual,
                                                'similarity': similarity, 'status': 'flag' if similarity < 0.9 else 'matched_text_only'})
            if similarity < 0.9:
                data['term_flags'].append(f'{shot["id"]}:dialogue')
        self.save(package / 'package.json', data)

    def record(self, package: Path, receipt: str) -> None:
        data = self.current(package)
        review = self.load(self.path(receipt))
        required = {'video_sha256', 'by', 'audio', 'visual', 'evidence', 'term_dispositions', 'reuse_dispositions'}
        if set(review) != required or review['video_sha256'] != data['inputs'][data['video']] or not str(review['by']).strip():
            raise NativeReviewError('回听/观看记录字段、审核者或视频指纹不符')
        if not all(isinstance(review[key], dict) for key in ('term_dispositions', 'reuse_dispositions')):
            raise NativeReviewError('术语与复用处理须按疑点 id 填写说明')
        for key in ('audio', 'visual'):
            if review[key] not in {'pass', 'fail', 'not_reviewed', 'unavailable'}:
                raise NativeReviewError('审查状态必须明确')
        evidence = self.path(review['evidence'])
        review['evidence_sha256'] = self.sha(evidence)
        review['receipt_path'] = receipt
        review['receipt_sha256'] = self.sha(self.path(receipt))
        self.save(package / 'review.json', review)
        data['checks']['listening'] = review['audio']
        data['checks']['visual'] = review['visual']
        self.save(package / 'package.json', data)

    def gate(self, package: Path, visual: bool = True) -> None:
        data = self.current(package)
        review = self.load(package / 'review.json') if (package / 'review.json').exists() else {}
        if data['checks']['remote_asr'] != 'completed':
            raise NativeReviewError('实际编码音轨远程ASR未完成，不能标记检查通过')
        if self.sha(self.path(data['transcript']['path'])) != data['transcript']['sha256']:
            raise NativeReviewError('ASR证据已变化')
        if review.get('audio') != 'pass' or (visual and review.get('visual') != 'pass'):
            raise NativeReviewError('实际回听或整镜及相邻镜头观看未通过')
        for name in ('evidence', 'receipt'):
            value = review['evidence'] if name == 'evidence' else review['receipt_path']
            if self.sha(self.path(value)) != review[name + '_sha256']:
                raise NativeReviewError('审查证据已变化')
        if review['video_sha256'] != data['inputs'][data['video']]:
            raise NativeReviewError('审查视频指纹不符')
        for flags, dispositions in ((data.get('term_flags', []), review['term_dispositions']),
                                    ([row['id'] for row in data['duplicates']], review['reuse_dispositions'])):
            if any(not str(dispositions.get(flag, '')).strip() for flag in flags):
                raise NativeReviewError('术语疑点或重复片源缺逐项处理说明')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'transcribe', 'record', 'gate'])
    parser.add_argument('episode', type=Path)
    parser.add_argument('--package', required=True)
    parser.add_argument('--video')
    parser.add_argument('--timeline')
    parser.add_argument('--lang', default='zh')
    parser.add_argument('--changed', nargs='*', default=[])
    parser.add_argument('--ledger')
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--authorization')
    parser.add_argument('--receipt')
    args = parser.parse_args()
    review = NativeMediaReview(args.episode)
    package = review.path(args.package)
    if args.action == 'prepare':
        if not args.video or not args.timeline:
            parser.error('prepare 需要 --video 和 --timeline')
        signature, keys = None, []
        if args.pilot:
            from tools.edu_native_video import NativeVideoProduction
            production = NativeVideoProduction(args.episode)
            signature = production.verified_pilot_signature(args.lang)
            keys = review.lexicon()['pilots'][args.lang]['keys']
        review.prepare(args.video, args.timeline, args.lang, args.package, args.changed, args.ledger, signature, keys)
    elif args.action == 'transcribe':
        if not args.authorization:
            parser.error('transcribe 需要真实 --authorization；仅经媒体服务调用远程ASR')
        review.transcribe(package, args.authorization)
    elif args.action == 'record':
        if not args.receipt:
            parser.error('record 需要 --receipt 实际回听/观看记录')
        review.record(package, args.receipt)
    else:
        review.gate(package)
    print(f'{args.action}: {package}')
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
