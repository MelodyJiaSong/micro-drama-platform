from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
ROOT = TOPIC.parents[2]
WORK = TOPIC / '_internal/finish267'
timeline = json.loads((TOPIC / '_internal/revision259/production_timeline.json').read_text(encoding='utf-8'))
source = TOPIC / timeline['final']
shot = next(s for s in timeline['shots'] if s['id'] == 'V26')
start, end = float(shot['offset']) + 1.8, float(shot['offset']) + 13


def ass_time(value: float) -> str:
    ticks = round(value * 100)
    return f'{ticks // 360000}:{ticks // 6000 % 60:02d}:{ticks // 100 % 60:02d}.{ticks % 100:02d}'


header = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Note,MiSans,28,&H00FFFFFF,&H00FFFFFF,&H0015212A,&H00000000,0,0,0,0,100,100,0,0,1,0.6,0,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
events = [
    f'Dialogue: 0,{ass_time(start)},{ass_time(end)},Note,,0,0,0,,{{\\an7\\pos(438,355)\\p1\\bord0\\shad0\\1c&H232B32&}}m 0 0 l 372 0 372 50 0 50',
    f'Dialogue: 1,{ass_time(start)},{ass_time(end)},Note,,0,0,0,,{{\\pos(624,380)}}按医嘱复查确认根除',
]
(WORK / 'v26_fix.ass').write_text(header + '\n'.join(events) + '\n', encoding='utf-8-sig')
output = TOPIC / 'renders/exports/finish267/t21_h_pylori.zh.finish267.mp4'
output.parent.mkdir(parents=True, exist_ok=True)
fonts = Path(os.path.relpath(ROOT / '.cache/fonts/misans', WORK)).as_posix()
subprocess.run(['ffmpeg', '-y', '-v', 'warning', '-i', str(source), '-map', '0:v:0', '-map', '0:a:0',
    '-vf', f'ass=v26_fix.ass:fontsdir={fonts}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
    '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', str(output)], cwd=WORK, check=True)
def audio_hash(path: Path) -> str:
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vn', '-f', 'hash', '-hash', 'sha256', '-'],
                          capture_output=True, text=True, check=True).stdout.strip()
old_audio, new_audio = audio_hash(source), audio_hash(output)
if old_audio != new_audio:
    raise RuntimeError('画面修正改变了实际解码音频，停止交付')
decoded = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(output), '-f', 'null', '-'], capture_output=True, text=True)
if decoded.returncode or decoded.stderr.strip():
    raise RuntimeError(decoded.stderr[:300])
result = {'version': 'finish267', 'source': timeline['final'], 'source_sha256': timeline['final_sha256'],
    'video': output.relative_to(TOPIC).as_posix(), 'sha256': hashlib.file_digest(output.open('rb'), 'sha256').hexdigest(),
    'change': '仅修正V26复查画面内第三行原生错字为“按医嘱复查确认根除”；标题和大字幕不变。',
    'audio_packet_policy': 'AAC原码流复制，不重配音、不重新混音。',
    'decoded_audio_sha256': new_audio, 'decoded_audio_identical_to_revision259': True,
    'full_decode': 'pass', 'visual_review': 'pending', 'listening_review': 'pending_user_actual_feedback'}
(WORK / 'final_candidate.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
