from __future__ import annotations

import copy
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.edu_native_assemble import NativeAssembly
from tools.edu_native_video import NativeVideoProduction

TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK = TOPIC / '_internal/revision259'


def sha(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def assemble() -> None:
    production = NativeVideoProduction(TOPIC)
    assembly = NativeAssembly(production)
    timeline = production.load(WORK / 'before/production_timeline.json')
    previous = copy.deepcopy(timeline)
    replacements = {shot: production.load(WORK / f'{shot}_task.json') for shot in ('V01', 'V04')}
    if any(row['status'] != 'completed' for row in replacements.values()):
        raise ValueError('两个修复任务尚未完成')
    folder = TOPIC / 'renders/revision259/assembled/zh'
    folder.mkdir(parents=True, exist_ok=True)
    normalized = []
    ledger = []
    cursor = 0.0
    for shot in timeline['shots']:
        old_offset = float(shot['offset'])
        old_duration = float(shot['duration'])
        assert len(shot['segments']) == 1
        segment = shot['segments'][0]
        task = replacements.get(shot['id'])
        if task:
            source = TOPIC / task['video']
            duration = float(task['media']['format']['duration'])
            segment.update({'video': task['video'], 'sha256': sha(source), 'requested_duration': task['duration_s']})
        else:
            source = TOPIC / segment['video']
            assert sha(source) == segment['sha256'], f'原片源已变化：{source}'
            duration = old_duration
        shot['offset'] = round(cursor, 3)
        shot['duration'] = duration
        segment.update({'offset': round(cursor, 3), 'duration': duration})
        for line in timeline['subtitles']:
            if line['shot'] != shot['id']:
                continue
            line['start'] = round(cursor + (float(line['start']) - old_offset) * duration / old_duration, 3)
            line['end'] = round(cursor + (float(line['end']) - old_offset) * duration / old_duration, 3)
        fake_task = {'video': str(source.relative_to(TOPIC)), 'video_sha256': sha(source),
                     'media': {'format': {'duration': str(duration)}}, 'shot': shot['id'], 'segment': 1}
        destination = folder / 'segments' / f"{shot['id']}.mp4"
        assembly.normalized(fake_task, shot['visual_route'], destination)
        normalized.append(destination)
        ledger.append({'shot': shot['id'], 'path': str(source.relative_to(TOPIC)), 'sha256': sha(source),
                       'in': 0, 'out': duration, 'note': '259原生重出' if task else '保留442实际剪辑片源（含已完成的局部修补）'})
        cursor += duration
    for scene in timeline['scenes']:
        scene['t'] = next(s['offset'] for s in timeline['shots'] if s['scene'] == scene['id'])
    timeline.update({'duration': round(cursor, 3), 'version': 'revision259',
                     'notice_start': next(s['offset'] for s in timeline['shots'] if s['id'] == 'V27'),
                     'changes': ['V01中文原生读音重出', 'V04中文原生音色重出', '移除上方标题与提示', '字幕20改60'],
                     'previous_video_sha256': previous['final_sha256'],
                     'remote_asr': 'pending_final_revision259', 'locked': False})
    for key in ['final', 'final_duration', 'final_sha256', 'media', 'native_media_review', 'finish_source', 'finish_source_sha256']:
        timeline.pop(key, None)
    listing = folder / 'concat.txt'
    listing.write_text(''.join(f"file '{p.as_posix()}'\n" for p in normalized), encoding='utf-8')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing),
                    '-c', 'copy', str(folder / 'joined.mp4')], check=True)
    production.save(WORK / 'production_timeline.json', timeline)
    production.save(WORK / 'ledger_zh.json', ledger)
    print(json.dumps({'duration': timeline['duration'], 'replacement_shots': list(replacements),
                      'preserved_shots': len(ledger) - len(replacements)}, ensure_ascii=False))


if __name__ == '__main__':
    assemble()
