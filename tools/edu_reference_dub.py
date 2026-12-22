"""汇总即梦克隆参考配音并在全部句子验收后回贴原画面。"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.audio_preview import trimmed
from tools.edu_audio_repair import matches_seed_audio, repair
from tools.edu_video import SR

SPEAKERS = ('林', '阿凯')


def collect(episode: Path, lang: str) -> dict[str, Any]:
    episode = episode.resolve()
    root = episode / 'audio/reference_dub'
    result = {}
    for speaker in SPEAKERS:
        manifest_path = root / f'{speaker}_{lang}.json'
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        for item in manifest['items']:
            identifier = item['id']
            wav = root / f'{identifier}_s1.wav'
            record_path = root / f'{identifier}_s1.json'
            if not wav.is_file() or not record_path.is_file():
                raise FileNotFoundError(f'{speaker}/{lang} 缺生成句：{identifier}')
            record = json.loads(record_path.read_text(encoding='utf-8'))
            expected_model = manifest.get('generation', {}).get('model')
            if record.get('text') != item['text'] or not matches_seed_audio(record.get('model'), expected_model):
                raise ValueError(f'{identifier} 文本或模型不符')
            if record.get('voice_id') != manifest['voice']['voice_id']:
                raise ValueError(f'{identifier} 音色与指定克隆参考不符')
            digest = hashlib.sha256(wav.read_bytes()).hexdigest()
            if record.get('sha256') != digest:
                raise ValueError(f'{identifier} 音频哈希与任务回执不符')
            result[identifier] = {'wav': wav.relative_to(ROOT).as_posix(), 'model': record['model'],
                                  'voice_id': record['voice_id'], 'speaker': speaker, 'text': item['text'],
                                  'seconds': round(len(trimmed(wav)) / SR, 3),
                                  'request_id': record.get('request_id'), 'job_id': record.get('job_id'),
                                  'sha256': digest}
    return result


def finalize(episode: Path, lang: str) -> dict[str, Any]:
    takes = collect(episode, lang)
    if len(takes) != 40:
        raise ValueError(f'{lang} 应有40句，实际{len(takes)}')
    root = episode / 'audio/reference_dub'
    destination = root / ('en' if lang == 'en' else '') / 'lines/takes.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(takes, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    report = repair(episode, lang)
    report['combined_takes'] = destination.relative_to(episode).as_posix()
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['collect', 'finalize'])
    parser.add_argument('episode', type=Path)
    parser.add_argument('languages', nargs='*', choices=['zh', 'en'], default=['zh', 'en'])
    args = parser.parse_args()
    for lang in dict.fromkeys(args.languages):
        if args.action == 'collect':
            takes = collect(args.episode, lang)
            print(json.dumps({'lang': lang, 'lines': len(takes)}, ensure_ascii=False))
        else:
            report = finalize(args.episode, lang)
            print(json.dumps({'lang': lang, 'status': report['status'], 'video': report['video']}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
