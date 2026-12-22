"""用媒体服务已生成的固定角色音轨替换整片声音，从无字幕母版重烧字幕。"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.audio_preview import line_id, spoken, trimmed
from tools.edu_native_assemble import NativeAssembly
from tools.edu_native_video import NativeVideoProduction
from tools.edu_video import SR, SUB_FONT, SUB_FONTS_DIR


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def probe(path: Path) -> dict[str, Any]:
    result = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height',
                             '-of', 'json', str(path)], capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def manifest_path(episode: Path, lang: str) -> Path:
    reference = episode / f'audio/reference_dub/preview_manifest{".en" if lang == "en" else ""}.json'
    if reference.is_file():
        return reference
    return episode / f'audio/preview_manifest{".en" if lang == "en" else ""}.json'


def takes_path(episode: Path, lang: str, spec: dict[str, Any]) -> Path:
    reference = episode / 'audio/reference_dub' / ('en' if lang == 'en' else '') / 'lines/takes.json'
    if reference.is_file():
        return reference
    version = spec.get('audio_version')
    if not version:
        raise ValueError('试听配音清单缺 audio_version，无法定位固定角色音轨')
    return episode / 'audio/preview' / version / ('en' if lang == 'en' else '') / 'lines/takes.json'


def pacing(shot_duration: float, durations: list[float]) -> tuple[float, float, float]:
    count = len(durations)
    speech = sum(durations)
    gap = 0.35 if count > 1 else 0.0
    lead = 0.6
    required = lead + speech + gap * (count - 1) + 0.05
    if required <= shot_duration:
        return lead, gap, 1.0
    lead = max(0.05, lead - (required - shot_duration))
    required = lead + speech + gap * (count - 1) + 0.05
    if required > shot_duration:
        gap = 0.05 if count > 1 else 0.0
    available = shot_duration - lead - gap * (count - 1) - 0.05
    tempo = speech / available
    if tempo > 1.2:
        raise ValueError(f'语速适配超过20%，拒绝损伤听感：{tempo:.3f}')
    return lead, gap, tempo


def tempo_samples(wav: Path, samples: np.ndarray, tempo: float, identifier: str) -> np.ndarray:
    if tempo == 1.0:
        return samples
    folder = wav.parent / 'tempo'
    folder.mkdir(exist_ok=True)
    source = folder / f'{identifier}_source.wav'
    target = folder / f'{identifier}_tempo.wav'
    sf.write(str(source), samples, SR, subtype='PCM_16')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(source), '-af', f'atempo={tempo:.6f}',
                    '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s24le', str(target)], check=True)
    return trimmed(target)


def matches_seed_audio(actual: str | None, expected: str | None) -> bool:
    return actual in {"seed_audio", "seed_audio_1.5"} and (not expected or actual == expected)


def build_audio(episode: Path, lang: str) -> tuple[np.ndarray, list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    episode = episode.resolve()
    timeline_path = episode / f'production_timeline{".en" if lang == "en" else ""}.json'
    timeline = json.loads(timeline_path.read_text(encoding='utf-8'))
    spec_path = manifest_path(episode, lang)
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    takes_file = takes_path(episode, lang, spec)
    takes = json.loads(takes_file.read_text(encoding='utf-8'))
    planned = {shot['id']: shot for scene in spec['scenes'] for shot in scene['shots']}
    total = float(timeline['final_duration'])
    mix = np.zeros(int(np.ceil(total * SR)) + SR // 10, dtype=np.float32)
    subtitles = []
    records = []
    tempo_adjustments = {}
    for shot in timeline['shots']:
        source = planned[shot['id']]
        items = []
        for line in source.get('lines', []):
            text = spoken(spec, line['text'])
            identifier = line_id(line['speaker'], text)
            take = takes.get(identifier)
            if not take:
                raise ValueError(f"{shot['id']} 缺媒体服务声轨：{identifier}")
            expected_voice = spec['voices'][line['speaker']]['voice_id']
            expected_model = spec.get('generation', {}).get('model')
            if take.get('voice_id') != expected_voice or not matches_seed_audio(take.get('model'), expected_model):
                raise ValueError(f'{identifier} 音色或模型不符合当前固定角色配置')
            wav = ROOT / take['wav']
            items.append((line, identifier, take, wav, trimmed(wav)))
        lead, gap, tempo = pacing(float(shot['duration']), [len(item[4]) / SR for item in items])
        if tempo > 1.0:
            tempo_adjustments[shot['id']] = round(tempo, 6)
        cursor = float(shot['offset']) + lead
        for line, identifier, take, wav, original_samples in items:
            samples = tempo_samples(wav, original_samples, tempo, identifier)
            start = cursor
            end = start + len(samples) / SR
            if end > float(shot['offset']) + float(shot['duration']) - 0.05 + 0.002:
                raise ValueError(f"{shot['id']} 的真实镜头时长放不下 {identifier}，禁止截断")
            position = round(start * SR)
            mix[position:position + len(samples)] += samples
            subtitles.append({'shot': shot['id'], 'speaker': line['speaker'], 'text': line['text'],
                              'start': round(start, 3), 'end': round(end, 3),
                              'timing_basis': 'tempo_adjusted_service_audio' if tempo > 1 else 'actual_service_generated_audio_duration'})
            records.append({'shot': shot['id'], 'take_id': identifier, 'speaker': line['speaker'], 'text': line['text'],
                            'voice_id': take['voice_id'], 'model': take['model'], 'request_id': take.get('request_id'),
                            'wav': take['wav'], 'sha256': sha(wav), 'tempo': tempo,
                            'start': round(start, 3), 'end': round(end, 3)})
            cursor = end + gap
    provenance = {'provider': 'media_generation_service', 'mode': 'seed_audio_cloned_reference',
                  'manifest': spec_path.relative_to(ROOT).as_posix(), 'takes': takes_file.relative_to(ROOT).as_posix(),
                  'voice_ids': {name: voice['voice_id'] for name, voice in spec['voices'].items()},
                  'tempo_adjustments': tempo_adjustments,
                  'native_video_regenerated': False, 'remote_asr': 'not_run'}
    return mix, subtitles, records, provenance


def repair(episode: Path, lang: str) -> dict[str, Any]:
    episode = episode.resolve()
    production = NativeVideoProduction(episode)
    assembly = NativeAssembly(production)
    suffix = '.en' if lang == 'en' else ''
    timeline_path = episode / f'production_timeline{suffix}.json'
    timeline = production.load(timeline_path)
    original = episode / timeline['final']
    if original.resolve().is_relative_to((episode / 'final').resolve()):
        raise RuntimeError('final仅保留确认版；请先另存候选视频与时间线，不能覆盖确认版')
    from tools.edu_native_review import NativeMediaReview
    review = NativeMediaReview(episode)
    review.lexicon()
    srt = original.with_suffix('.srt')
    preview_path = episode / 'previews' / f'voicefix_{lang}' / 'preview.json'
    mix, subtitles, records, provenance = build_audio(episode, lang)
    repair_dir = review.path('reviews/voice_consistency')
    repair_dir.mkdir(parents=True, exist_ok=True)
    backup = repair_dir / 'pre_repair'
    backup.mkdir(exist_ok=True)
    for path in (original, srt, timeline_path, preview_path):
        if not path.exists():
            continue
        destination = backup / path.name
        if not destination.exists():
            shutil.copy2(path, destination)
    timeline.update({'subtitles': subtitles,
                     'timing_basis': 'actual_decoded_segment_durations; subtitle_timing=actual_service_generated_audio_duration'})
    assembly.write_srt(timeline, srt)
    source = episode / 'renders/assembled720p' / lang / 'joined.mp4'
    if not source.is_file():
        raise FileNotFoundError(f'缺少无字幕母版：{source}')
    source_sha = sha(source)
    wav = repair_dir / f'voice_consistency{suffix}.wav'
    sf.write(str(wav), mix, SR, subtype='PCM_16')
    temporary = original.with_name(f'.{original.stem}.voicefix.tmp.mp4')
    subtitle_path = srt.as_posix().replace(':', r'\:')
    fonts = SUB_FONTS_DIR.as_posix().replace(':', r'\:')
    style = (f'FontName={SUB_FONT},FontSize=20,Bold=0,PrimaryColour=&H00FFFFFF,OutlineColour=&H001F1D1D,'
             'BorderStyle=1,Outline=1.2,Shadow=0,MarginV=22')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(source), '-i', str(wav),
                    '-map', '0:v:0', '-map', '1:a:0', '-vf',
                    f"subtitles='{subtitle_path}':fontsdir='{fonts}':force_style='{style}'",
                    '-af', f'loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR}',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(temporary)], check=True)
    temporary.replace(original)
    decoded = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(original), '-f', 'null', '-'],
                             capture_output=True, text=True, encoding='utf-8', errors='replace', check=False)
    if decoded.returncode or decoded.stderr.strip():
        raise RuntimeError(f'{lang} 修复后完整解码失败：{decoded.stderr[:300]}')
    if sha(source) != source_sha:
        raise RuntimeError('无字幕母版发生变化')
    media = probe(original)
    if (1280, 720) not in [(stream.get('width'), stream.get('height')) for stream in media['streams']
                           if stream.get('codec_type') == 'video']:
        raise RuntimeError('修复后分辨率不是1280x720')
    if not any(stream.get('codec_type') == 'audio' for stream in media['streams']):
        raise RuntimeError('修复后缺少音轨')
    timeline.update({'subtitles': subtitles, 'final_sha256': sha(original), 'media': media,
                     'timing_basis': 'actual_decoded_segment_durations; subtitle_timing=actual_service_generated_audio_duration',
                     'final_duration': float(media['format']['duration']), 'audio_repair': provenance | {
                         'line_count': len(records), 'lines': records, 'audio': wav.relative_to(episode).as_posix(),
                         'audio_sha256': sha(wav), 'visual_source': source.relative_to(episode).as_posix(),
                         'visual_source_sha256': source_sha, 'visual_source_unchanged': True,
                         'video_reencoded_only_for_new_subtitles': True, 'video_generation_calls': 0,
                         'subtitle_timing': 'actual_service_generated_audio_duration',
                         'previous_audio': 'Seedance native track replaced for voice consistency',
                     }})
    production.save(timeline_path, timeline)
    assembly.preview(lang, timeline, timeline_path, srt, preview_path)
    preview = production.load(preview_path)
    preview['tagline'] = '即梦克隆音色 · 统一参考声样 · 720p'
    preview['timing_note'] = '镜头按真实视频时长拼接；字幕按媒体服务实际配音时长重排；未提供远程ASR。'
    preview['notes'] = [{'title': '音轨修复说明', 'items': [
        '未调用视频生成；使用原无字幕母版本地重烧字幕，整片统一为即梦SeedAudio克隆参考音轨。',
        '林、阿凯分别使用同一组主角参考声样生成的长期音色ID；字幕按实际配音时长重排，不截断台词，个别超长句做轻度语速适配。',
        '远程ASR与修复后音轨独立听审未完成，请实际播放检查。',
    ]}]
    production.save(preview_path, preview)
    package = f'reviews/native_media/voicefix-{lang}-{sha(original)[:12]}'
    if not (review.path(package) / 'package.json').exists():
        review.prepare(timeline['final'], timeline_path.relative_to(episode).as_posix(), lang, package, [])
    report = {'lang': lang, 'status': 'technical_pass', 'video': timeline['final'], 'video_sha256': timeline['final_sha256'],
              'duration': timeline['final_duration'], 'resolution': '1280x720', 'full_decode': 'pass',
              'visual_source_unchanged': True, 'video_generation_calls': 0, 'line_count': len(records),
              'voice_ids': provenance['voice_ids'], 'remote_asr': 'not_run',
              'independent_audio_review': 'not_run_capability_unavailable', 'audio_repair': timeline['audio_repair']}
    report_path = repair_dir / f'report{suffix}.json'
    production.save(report_path, report)
    print(json.dumps({'lang': lang, 'video': timeline['final'], 'duration': timeline['final_duration'],
                      'lines': len(records), 'visual_source_unchanged': True, 'video_generation_calls': 0,
                      'report': report_path.relative_to(episode).as_posix()}, ensure_ascii=False), flush=True)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episode', type=Path)
    parser.add_argument('languages', nargs='*', choices=['zh', 'en'], default=['zh', 'en'])
    args = parser.parse_args()
    for lang in dict.fromkeys(args.languages):
        repair(args.episode, lang)
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
