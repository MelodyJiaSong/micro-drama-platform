"""Seedance 原生配音分段出片：编译、提交、查询、下载与断点续跑。"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.edu_native_review import NativeMediaReview, NativeReviewError
MODEL = 'seedance2.5'
RESOLUTION = '720p'
RATIO = '16:9'
CAST = {'林': 'lin', '阿凯': 'kai', '凯': 'kai'}
TERMINAL = {'completed', 'failed', 'unknown'}
FAILED_RETRY_IDS = {
    'V18/zh/segment_01': 'e27cff18-a2e1-41cd-b161-7e8c7aea26bb',
    'V36/zh/segment_02': '33926688-3a56-449c-a4e7-3918eeabbe68',
    'V36/en/segment_02': 'e0162395-aee2-4a63-98c6-f96d3a841cc7',
    'V38/zh/segment_01': '94b0967d-d928-4b1e-951d-58ba7d12cc24',
    'V38/en/segment_01': '3fc636e8-7983-4b98-9015-d0b090c2f25b',
}


@dataclass(frozen=True)
class Segment:
    key: str
    shot: str
    lang: str
    number: int
    count: int
    start: float
    end: float
    lines: list[dict[str, Any]]

    @property
    def duration(self) -> int:
        return math.ceil(self.end - self.start)

    @property
    def folder(self) -> Path:
        return Path('renders/production720p') / self.shot / self.lang / f'segment_{self.number:02d}'


class NativeVideoProduction:
    def __init__(self, episode: Path) -> None:
        self.episode = episode.resolve()
        self.target = self.episode.relative_to(ROOT).as_posix()
        self.manifest = self.load(self.episode / 'storyboard/native_audio_manifest.json')
        self.plan = self.load(self.episode / 'storyboard/shot_plan.json')
        self.shots = {s['id']: s for scene in self.plan['scenes'] for s in scene['shots']}
        self.run_path = self.episode / 'production_run.json'

    @staticmethod
    def load(path: Path) -> Any:
        return json.loads(path.read_text(encoding='utf-8'))

    @staticmethod
    def save(path: Path, data: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    def segments(self) -> list[Segment]:
        result = []
        languages = self.manifest.get('submission_languages', ['zh', 'en'])
        if any(lang not in {'zh', 'en'} for lang in languages):
            raise ValueError('submission_languages 只支持 zh / en')
        for shot in self.manifest['shots']:
            timings = shot['segment_timings']
            for lang in languages:
                parts = timings[lang]
                for index, part in enumerate(parts, 1):
                    result.append(Segment(f"{shot['id']}/{lang}/segment_{index:02d}", shot['id'], lang, index,
                                          len(parts), float(part['start']), float(part['end']), part['lines']))
        return result

    def source_prompt(self, segment: Segment) -> list[str]:
        shot = next(s for s in self.manifest['shots'] if s['id'] == segment.shot)
        name = shot['video_prompt'] if segment.lang == 'zh' else shot['video_prompt_en']
        lines = (ROOT / name).read_text(encoding='utf-8').splitlines()
        if len(lines) < 12 or not lines[2].startswith('设计时长：'):
            raise ValueError(f'镜头Prompt结构不符：{name}')
        return lines[:12]

    def first_frame(self, segment: Segment) -> Path:
        if segment.number > 1:
            previous = self.episode / 'renders/production720p' / segment.shot / segment.lang / f'segment_{segment.number - 1:02d}' / 'last_frame.png'
            return previous
        shot = next(s for s in self.manifest['shots'] if s['id'] == segment.shot)
        if shot['visual_route'] == 'seedance':
            prompt = self.source_prompt(segment)
            value = next((line.removeprefix('首帧：') for line in prompt if line.startswith('首帧：')), '')
            if not value:
                raise ValueError(f'{segment.shot}缺少首帧')
            return self.episode / 'storyboard' / value
        diagram = self.episode / 'storyboard/diagrams' / f'{segment.shot}.png'
        if diagram.is_file():
            return diagram
        preview = self.load(self.episode / 'audio_preview.json')
        image = next((item.get('image') for item in preview['items'] if item['title'].startswith(f'{segment.shot} ·')), None)
        if image and (ROOT / image).is_file():
            return ROOT / image
        raise ValueError(f'{segment.shot}缺少网页配音载体图')

    def references(self, segment: Segment) -> tuple[list[Path], dict[str, Path]]:
        images = [self.first_frame(segment)]
        for speaker, asset in CAST.items():
            if speaker in self.shots[segment.shot].get('cast', []):
                images.append(ROOT / 'ai_videos/edu_videos/tansuo/_shared/cast' / asset / 'turnaround.png')
        shot = next(s for s in self.manifest['shots'] if s['id'] == segment.shot)
        available = shot['voice_references'][segment.lang]
        speakers = list(dict.fromkeys(line['speaker'] for line in segment.lines))
        voices = {speaker: ROOT / available[speaker] for speaker in speakers}
        return images, voices

    def prompt(self, segment: Segment) -> str:
        source = self.source_prompt(segment)
        images, voices = self.references(segment)
        image_tags = {'首帧': '@图片1'} | {
            name: f'@图片{index + 2}'
            for index, name in enumerate(name for name in CAST if name in self.shots[segment.shot].get('cast', []))
        }
        audio_tags = {speaker: f'@音频{index}' for index, speaker in enumerate(voices, 1)}
        head = [source[0],
                f'@图片1是本段首帧，只延续其人物、空间、材质和构图，不生成多视图或分格。',
                '；'.join(f'{image_tags[name]}是{name}的身份与服装参考' for name in CAST if name in self.shots[segment.shot].get('cast', []))]
        if segment.lang == 'zh':
            for speaker, path in voices.items():
                head.append(f'{audio_tags[speaker]}是{speaker}自己建立视频的中文原声，只参考其音色、发音和语气，不复述参考内容，不直接拼接参考录音。')
            head.append('所有指定对白由Seedance随视频原生生成并保留；不得使用外部TTS。未说话的人不动嘴，不加配乐、字幕、额外人物或额外对白。')
        else:
            for speaker, path in voices.items():
                head.append(f'{audio_tags[speaker]} is {speaker}\'s own English establishment-video voice. Copy only the timbre and delivery; never repeat or directly insert the reference recording.')
            head.append('Generate only the assigned English dialogue natively and retain it. No external TTS, background music, subtitles, extra people or additional dialogue. Silent listeners must not move their mouths.')
        shot = next(s for s in self.manifest['shots'] if s['id'] == segment.shot)
        actions = shot.get('segment_actions', {}).get(segment.lang, [])
        if actions and len(actions) != segment.count:
            raise ValueError(f'{segment.shot}/{segment.lang} segment_actions 数量与分段不符')
        action = actions[segment.number - 1] if actions else source[4].removeprefix('画面动作：')
        visual = [f'画面动作：{action}', *source[5:7]] if actions else [*source[4:7]]
        body = [source[1], f'本段生成时长：{segment.duration}秒；对应原镜{segment.start:g}–{segment.end:g}秒，第{segment.number}/{segment.count}段。',
                f'首帧：{self.first_frame(segment).relative_to(self.episode).as_posix()}', *visual,
                f'本段画面：{action}只推进到本段结束，保持下一{("段" if segment.number < segment.count else "镜")}可接续。',
                *source[8:10],
                f'转场：{source[10].removeprefix("转场：") if segment.number == segment.count else "承接同镜下一段，不切换故事镜号。"}', source[11],
                '人物身份参考：' + '、'.join(f'{name}={image_tags[name]}' for name in CAST if name in self.shots[segment.shot].get('cast', []))]
        dialogue = []
        for line in segment.lines:
            start = max(0.0, float(line['start']) - segment.start)
            end = max(0.0, float(line['end']) - segment.start)
            speaker = line['speaker']
            dialogue.append(f'{start:.2f}–{end:.2f}秒，{speaker}（{audio_tags[speaker]}）：{line["text"]}')
        if dialogue:
            body += ['只按以下时间说本段台词；优先完整自然，不重复整镜或上一段台词：', *dialogue]
        else:
            body += ['本段无对白，仅保留自然环境声，不加音乐。']
        dialogue_text = ' '.join(line['text'] for line in segment.lines)
        speakers = list(dict.fromkeys(line['speaker'] for line in segment.lines))
        pronunciation = NativeMediaReview(self.episode).notes(segment.lang, segment.shot, dialogue_text, speakers)
        text = ('\n'.join(line for line in [*head, *body, pronunciation] if line) + '\n').replace('音乐缓收', '无配乐')
        return text

    def pilot_signature(self, lang: str) -> str:
        review = NativeMediaReview(self.episode)
        spec = review.lexicon()
        keys = spec['pilots'].get(lang, {}).get('keys', [])
        segments = {segment.key: segment for segment in self.segments()}
        payload = {'lexicon': review.sha(self.episode / 'pronunciation.json'),
                   'model': MODEL, 'resolution': RESOLUTION, 'ratio': RATIO, 'segments': []}
        for key in keys:
            if key not in segments:
                raise NativeReviewError(f'试片不在当前原生清单：{key}')
            segment = segments[key]
            images, voices = self.references(segment)
            # Continuation first frames are outputs of this pilot, not pre-submission inputs.
            stable_images = images if segment.number == 1 else images[1:]
            payload['segments'].append({'key': key, 'prompt': self.prompt(segment),
                                        'references': {str(path): review.sha(path) for path in [*stable_images, *voices.values()]}})
        return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

    def verified_pilot_signature(self, lang: str) -> str:
        signature = self.pilot_signature(lang)
        keys = NativeMediaReview(self.episode).lexicon()['pilots'][lang]['keys']
        tasks = {task['key']: task for task in self.load(self.run_path)['tasks']}
        if any(tasks.get(key, {}).get('status') != 'completed' or tasks[key].get('pilot_input_signature') != signature for key in keys):
            raise NativeReviewError('试片没有绑定当前提交资料，不能拿历史素材补造本轮试片通过')
        return signature

    def compile(self) -> dict[str, Any]:
        previous = self.load(self.run_path) if self.run_path.is_file() else {}
        old = {task['key']: task for task in previous.get('tasks', []) if 'key' in task}
        tasks = []
        for segment in self.segments():
            folder = self.episode / segment.folder
            folder.mkdir(parents=True, exist_ok=True)
            prompt_file = folder / 'prompt.txt'
            prior = old.get(segment.key, {})
            if not prompt_file.exists() or (prior.get('status', 'pending') == 'pending' and not prior.get('submit_id') and not (folder / 'video.mp4').exists()):
                prompt_file.write_text(self.prompt(segment), encoding='utf-8')
            task = old.get(segment.key, {})
            task.update({'key': segment.key, 'shot': segment.shot, 'lang': segment.lang, 'segment': segment.number,
                         'segments': segment.count, 'duration_s': segment.duration,
                         'target_start': segment.start, 'target_end': segment.end,
                         'prompt': segment.folder.joinpath('prompt.txt').as_posix(),
                         'status': task.get('status', 'pending')})
            submission = folder / 'submission.json'
            if submission.is_file() and not task.get('submit_id'):
                saved = self.load(submission)
                try:
                    receipt = self.parse_receipt(saved['stdout'])
                except (ValueError, KeyError):
                    receipt = {}
                if receipt.get('submit_id'):
                    task.update({'submit_id': receipt['submit_id'], 'credit_count': receipt.get('credit_count'),
                                 'status': task.get('status') if task.get('status') != 'pending' else receipt.get('gen_status', 'querying')})
            if (folder / 'video.mp4').is_file():
                task['status'] = 'completed'
            tasks.append(task)
        state = {'version': self.manifest.get('version', previous.get('version', 'native-production720p')),
                 'followup': self.manifest.get('followup', previous.get('followup')),
                 'authorization': self.manifest.get('generation_authorization', previous.get('authorization', '未记录本轮视频生成授权')),
                 'resolution': RESOLUTION, 'aspect_ratio': RATIO, 'model_version': MODEL, 'tasks': tasks}
        self.write_state(state)
        return state

    def write_state(self, state: dict[str, Any]) -> None:
        tasks = state['tasks']
        state['segments_planned'] = len(tasks)
        state['segments_submitted'] = sum(bool(task.get('submit_id')) for task in tasks)
        state['segments_completed'] = sum(task.get('status') == 'completed' for task in tasks)
        state['segments_failed'] = sum(task.get('status') in {'failed', 'unknown'} for task in tasks)
        state['credit_count_known_total'] = sum(
            (task.get('credit_count') or 0) + sum(attempt.get('credit_count') or 0 for attempt in task.get('previous_attempts', []))
            for task in tasks
        )
        self.save(self.run_path, state)

    def retry(self, attempts: dict[str, str]) -> dict[str, Any]:
        state = self.compile()
        tasks = {task['key']: task for task in state['tasks']}
        for key, submit_id in attempts.items():
            task = tasks.get(key)
            if not task or task.get('status') != 'failed' or task.get('submit_id') != submit_id:
                raise ValueError(f'重试任务与明确失败记录不符：{key}')
            segment = next(segment for segment in self.segments() if segment.key == key)
            if (self.episode / segment.folder / 'video.mp4').exists():
                raise ValueError(f'已有完成视频，禁止重试：{key}')
            archive = self.episode / segment.folder / 'attempts' / submit_id
            previous = task.get('previous_attempts', [])
            cached_replay = (archive.exists() and previous and previous[-1].get('submit_id') == submit_id
                             and previous[-1].get('receipt') == task.get('receipt'))
            if archive.exists() and not cached_replay:
                raise ValueError(f'旧尝试已归档且不是相同回执的缓存重放，禁止重复重试：{key}')
        stamp = datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')
        backup = self.episode / 'production_run.backups' / f'pre_retry_{stamp}.json'
        self.save(backup, state)
        for key, submit_id in attempts.items():
            task = tasks[key]
            segment = next(segment for segment in self.segments() if segment.key == key)
            folder = self.episode / segment.folder
            archive = folder / 'attempts' / submit_id
            previous = task.setdefault('previous_attempts', [])
            cached_replay = (archive.exists() and previous and previous[-1].get('submit_id') == submit_id
                             and previous[-1].get('receipt') == task.get('receipt'))
            if not cached_replay:
                archive.mkdir(parents=True)
                for name in ('submission.json', 'query_latest.json', 'download.json'):
                    source = folder / name
                    if source.is_file():
                        shutil.move(str(source), archive / name)
                previous.append({field: value for field, value in task.items() if field != 'previous_attempts'})
            else:
                for name in ('submission.json', 'query_latest.json', 'download.json'):
                    source = folder / name
                    if source.is_file():
                        shutil.move(str(source), archive / f'{stamp}_replay_{name}')
            for field in ('submit_id', 'credit_count', 'receipt', 'error', 'last_query_error'):
                task.pop(field, None)
            task['status'] = 'pending'
            task['retry_of'] = submit_id
        state.setdefault('retries', []).append({'at': stamp, 'tasks': attempts, 'state_backup': backup.relative_to(self.episode).as_posix()})
        self.write_state(state)
        return state

    @staticmethod
    def parse_receipt(text: str) -> dict[str, Any]:
        decoder = json.JSONDecoder()
        for index, char in enumerate(text):
            if char != '{':
                continue
            try:
                value, _ = decoder.raw_decode(text[index:])
            except ValueError:
                continue
            if isinstance(value, dict) and ('submit_id' in value or 'gen_status' in value):
                return value
        raise ValueError('回执中没有任务JSON')

    def upload_image(self, source: Path) -> Path:
        digest = hashlib.sha256(source.read_bytes()).hexdigest()[:12]
        destination = self.episode / 'renders/production720p/_references' / f'reference_{digest}.jpg'
        if not destination.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(source) as image:
                image = image.convert('RGB')
                image.thumbnail((1536, 1536), Image.Resampling.LANCZOS)
                image.save(destination, quality=95)
        return destination

    def service(self, segment: Segment, operation: str, submit_id: str | None = None, download: bool = False,
                request_attempt: str | None = None) -> dict[str, Any]:
        folder = self.episode / segment.folder
        if operation == 'multimodal2video':
            prompt = (folder / 'prompt.txt').read_text(encoding='utf-8')
            images, voices = self.references(segment)
            for path in [*images, *voices.values()]:
                if not path.is_file():
                    raise RuntimeError(f'提交前参考文件不存在：{path}')
            review = NativeMediaReview(self.episode)
            review.allow_submit(segment.key, self.pilot_signature(segment.lang))
            if prompt != self.prompt(segment):
                raise NativeReviewError('待提交Prompt与当前术语或资料不符；重新编译，不能提交旧包')
            args = ['dreamina', operation, f'--model_version={MODEL}', f'--duration={segment.duration}',
                    f'--ratio={RATIO}', f'--video_resolution={RESOLUTION}', '--poll=0', '--prompt', prompt]
            args += [item for path in images for item in ('--image', str(self.upload_image(path).resolve()))]
            args += [item for path in voices.values() for item in ('--audio', str(path.resolve()))]
        else:
            args = ['dreamina', operation, f'--submit_id={submit_id}']
            if download:
                args.append(f'--download_dir={folder}')
        cmd = [sys.executable, str(ROOT / 'tools/service_call.py'), '--target', self.target, '--', *args]
        try:
            env = dict(os.environ)
            if request_attempt:
                env['MEDIA_GENERATION_ATTEMPT'] = request_attempt
            result = subprocess.run(cmd, cwd=ROOT, env=env, check=False, capture_output=True, text=True, encoding='utf-8',
                                    errors='replace', timeout=660)
            payload = {'command': cmd, 'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}
            name = 'submission.json' if operation == 'multimodal2video' else ('download.json' if download else 'query_latest.json')
            self.save(folder / name, payload)
            if result.returncode:
                raise RuntimeError(f'{operation}退出码{result.returncode}：{result.stderr[-300:]}')
            try:
                return self.parse_receipt(result.stdout)
            except ValueError as exc:
                raise RuntimeError(f'{operation}回执不是JSON，保留原任务，不重提：{result.stdout[-300:]}') from exc
        except subprocess.TimeoutExpired as exc:
            self.save(folder / f'{operation}_timeout.json', {'command': cmd, 'stdout': str(exc.stdout), 'stderr': str(exc.stderr)})
            raise RuntimeError(f'{operation}超时，保留原任务，不重提') from exc

    def submit(self, segment: Segment, task: dict[str, Any]) -> None:
        task['pilot_input_signature'] = self.pilot_signature(segment.lang)
        print(f'提交 {segment.key} {segment.duration}s', flush=True)
        try:
            receipt = self.service(segment, 'multimodal2video', request_attempt=task.get('retry_of'))
        except RuntimeError as exc:
            message = str(exc)
            if 'ChecklistError' in message:
                task.update({'status': 'pending', 'review_blocker': message, 'preflight_error': message})
                task.pop('error', None)
            else:
                task.update({'status': 'unknown', 'error': message})
            print(exc, flush=True)
            return
        task['submit_id'] = receipt.get('submit_id')
        task['credit_count'] = receipt.get('credit_count')
        task['receipt'] = receipt
        if not task['submit_id'] or receipt.get('gen_status') == 'fail':
            task.update({'status': 'failed', 'error': receipt.get('fail_reason') or '缺少submit_id'})
        else:
            task['status'] = receipt.get('gen_status', 'querying')
        print(f"  {task['status']} {task.get('submit_id')} credits={task.get('credit_count')}", flush=True)

    def query(self, segment: Segment, task: dict[str, Any]) -> None:
        try:
            receipt = self.service(segment, 'query_result', task['submit_id'])
        except RuntimeError as exc:
            task['last_query_error'] = str(exc)
            print(exc, flush=True)
            return
        task['receipt'] = receipt
        task['status'] = receipt.get('gen_status', 'querying')
        if task['status'] not in {'success', 'fail', 'failed'}:
            return
        if task['status'] in {'fail', 'failed'}:
            task['status'] = 'failed'
            task['error'] = receipt.get('fail_reason') or receipt.get('error') or '生成失败'
            print(f"失败 {segment.key}: {task['error']}", flush=True)
            return
        try:
            receipt = self.service(segment, 'query_result', task['submit_id'], download=True)
            task['receipt'] = receipt
            self.accept(segment, task)
        except (RuntimeError, ValueError) as exc:
            task['status'] = 'downloaded_pending_check'
            task['error'] = str(exc)
            print(f'{segment.key}下载/验收待恢复：{exc}', flush=True)

    def accept(self, segment: Segment, task: dict[str, Any]) -> None:
        folder = self.episode / segment.folder
        videos = sorted(path for path in folder.rglob('*.mp4') if path.name != 'video.mp4')
        if videos:
            shutil.copy2(videos[0], folder / 'video.mp4')
        if not (folder / 'video.mp4').is_file():
            raise ValueError('成功回执但未下载到mp4')
        video = folder / 'video.mp4'
        decoded = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-f', 'null', '-'],
                                 capture_output=True, text=True, encoding='utf-8', errors='replace')
        if decoded.returncode or decoded.stderr.strip():
            raise ValueError('视频完整解码失败：' + decoded.stderr[:200])
        probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                'format=duration:stream=codec_type,width,height', '-of', 'json', str(video)],
                               capture_output=True, text=True, check=True)
        media = json.loads(probe.stdout)
        streams = media['streams']
        dimensions = [(s.get('width'), s.get('height')) for s in streams if s.get('codec_type') == 'video']
        if (1280, 720) not in dimensions:
            raise ValueError(f'分辨率不符：{dimensions}')
        if not any(s.get('codec_type') == 'audio' for s in streams):
            raise ValueError('缺少原生音轨')
        duration = float(media['format']['duration'])
        if abs(duration - segment.duration) > 0.6:
            raise ValueError(f'生成时长{duration}与请求{segment.duration}秒不符')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-sseof', '-0.10', '-i', str(video), '-frames:v', '1',
                        str(folder / 'last_frame.png')], check=True, capture_output=True)
        task['media'] = media
        task['video'] = segment.folder.joinpath('video.mp4').as_posix()
        task['last_frame'] = segment.folder.joinpath('last_frame.png').as_posix()
        task['video_sha256'] = hashlib.sha256(video.read_bytes()).hexdigest()
        task['status'] = 'completed'
        task.pop('error', None)
        print(f'完成 {segment.key} {duration:.2f}s 1280x720', flush=True)

    def eligible(self, segment: Segment, task: dict[str, Any]) -> bool:
        if task.get('status') not in {'pending', 'downloaded_pending_check'} or task.get('submit_id'):
            return False
        if segment.number == 1:
            return True
        previous = self.episode / 'renders/production720p' / segment.shot / segment.lang / f'segment_{segment.number - 1:02d}'
        return (previous / 'video.mp4').is_file() and (previous / 'last_frame.png').is_file()

    def cycle(self, state: dict[str, Any], max_active: int) -> None:
        segments = {segment.key: segment for segment in self.segments()}
        tasks = {task['key']: task for task in state['tasks']}
        for key, task in tasks.items():
            if task.get('submit_id') and task.get('status') not in TERMINAL:
                self.query(segments[key], task)
        self.write_state(state)
        active = sum(bool(task.get('submit_id')) and task.get('status') not in TERMINAL
                     for task in tasks.values())
        for key, task in tasks.items():
            if active >= max_active:
                break
            segment = segments[key]
            if self.eligible(segment, task):
                try:
                    NativeMediaReview(self.episode).allow_submit(segment.key, self.pilot_signature(segment.lang))
                except (NativeReviewError, OSError) as exc:
                    if task.get('review_blocker') != str(exc):
                        print(f'待审 {key}: {exc}', flush=True)
                    task['review_blocker'] = str(exc)
                    continue
                task.pop('review_blocker', None)
                self.submit(segment, task)
                self.write_state(state)
                if task.get('submit_id') and task.get('status') not in TERMINAL:
                    active += 1
        self.write_state(state)
        counts: dict[str, int] = {}
        for task in tasks.values():
            counts[task['status']] = counts.get(task['status'], 0) + 1
        print(json.dumps({'active': active, 'counts': counts, 'credits_known': state['credit_count_known_total']},
                         ensure_ascii=False), flush=True)

    def run(self, max_active: int, once: bool) -> int:
        state = self.compile()
        while True:
            self.cycle(state, max_active)
            tasks = state['tasks']
            active = any(task.get('submit_id') and task.get('status') not in TERMINAL for task in tasks)
            pending = any(self.eligible(segment, next(task for task in tasks if task['key'] == segment.key))
                          for segment in self.segments())
            blocked = any(task.get('review_blocker') for task in tasks)
            if once or (not active and (not pending or blocked)):
                break
            time.sleep(30)
        self.write_state(state)
        return 1 if state['segments_failed'] or any(task.get('review_blocker') for task in state['tasks']) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['plan', 'retry', 'run', 'status'])
    parser.add_argument('episode', type=Path)
    parser.add_argument('--max-active', type=int, default=4)
    parser.add_argument('--once', action='store_true')
    args = parser.parse_args()
    production = NativeVideoProduction(args.episode)
    if args.action == 'plan':
        state = production.compile()
        print(json.dumps({key: state[key] for key in ('segments_planned', 'segments_submitted', 'segments_completed', 'segments_failed')},
                         ensure_ascii=False))
        return 0
    if args.action == 'retry':
        state = production.retry(FAILED_RETRY_IDS)
        print(json.dumps({'retrying': list(FAILED_RETRY_IDS), 'completed_untouched': state['segments_completed'],
                          'credits_known': state['credit_count_known_total']}, ensure_ascii=False))
        return 0
    if args.action == 'status':
        state = production.compile()
        counts: dict[str, int] = {}
        for task in state['tasks']:
            counts[task['status']] = counts.get(task['status'], 0) + 1
        print(json.dumps({'planned': state['segments_planned'], 'submitted': state['segments_submitted'],
                          'completed': state['segments_completed'], 'failed': state['segments_failed'],
                          'credits_known': state['credit_count_known_total'], 'counts': counts}, ensure_ascii=False))
        return 0
    return production.run(args.max_active, args.once)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
