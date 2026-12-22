from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from array import array
from pathlib import Path

import numpy as np

TOPIC = Path(__file__).resolve().parents[2]
ROOT = TOPIC.parents[2]
WORK = TOPIC / '_internal/finish267'
timeline = json.loads((TOPIC / (sys.argv[1] if len(sys.argv) > 1 else 'production_timeline.json')).read_text(encoding='utf-8'))
movie = TOPIC / timeline['final']
digest = hashlib.file_digest(movie.open('rb'), 'sha256').hexdigest()
assert digest == timeline['final_sha256']
analysis = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(movie), '-vn', '-af',
    'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
    capture_output=True, text=True, check=True)
match = re.findall(r'\{\s*"input_i".*?\}', analysis.stderr, re.S)
if not match:
    raise RuntimeError('未得到最终编码的响度测量')
loudness = json.loads(match[-1])
total, notice = float(timeline['duration']), float(timeline['notice_start'])
voice_source = TOPIC / timeline['finish_source']
music_source = ROOT / timeline['music']
filters = (f'[0:a]aresample=48000,asetpts=N/SR/TB,asplit=2[voice][key];'
    f'[1:a]aresample=48000,atrim=0:{total},volume=-26dB,afade=t=in:d=2,'
    f'afade=t=out:st={notice-1}:d=1,volume=0:enable=\'gte(t,{notice})\'[music];'
    '[music][key]sidechaincompress=threshold=0.03:ratio=8:attack=30:release=500[ducked];'
    '[voice][ducked]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR[stems]')
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(voice_source), '-stream_loop', '-1', '-i', str(music_source),
    '-filter_complex', filters, '-map', '[stems]', '-t', str(total), '-ar', '16000', '-f', 'f32le', '-'],
    capture_output=True, check=True).stdout
stems = np.frombuffer(raw, dtype='<f4').reshape(-1, 2)
rows = []
for cue in timeline['subtitles']:
    a, b = round(float(cue['start']) * 16000), round(float(cue['end']) * 16000)
    segment = stems[a:b].astype(np.float64)
    rms = np.sqrt(np.mean(segment ** 2, axis=0))
    levels = 20 * np.log10(np.maximum(rms, 1e-10))
    rows.append({'shot': cue['shot'], 'start': cue['start'], 'end': cue['end'],
        'voice_rms_dbfs': round(float(levels[0]), 2), 'ducked_music_rms_dbfs': round(float(levels[1]), 2),
        'voice_above_music_db': round(float(levels[0] - levels[1]), 2)})
tail = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(notice), '-i', str(movie),
    '-vn', '-ac', '1', '-ar', '48000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
tail_silent = bool(tail) and not any(array('h', tail))
integrated, peak = float(loudness['input_i']), float(loudness['input_tp'])
result = {'video': timeline['final'], 'video_sha256': digest, 'method': 'FFmpeg测量及确定性混音分轨复算；无本地模型或GPU。',
    'loudness': loudness, 'technical_checks': {'integrated_lufs_minus18_to_minus14': -18 <= integrated <= -14,
        'true_peak_below_minus1_dbtp': peak <= -1, 'notice_8_seconds_pcm_zero': tail_silent},
    'music': timeline['music'], 'music_sha256': hashlib.file_digest(music_source.open('rb'), 'sha256').hexdigest(),
    'music_mix': '底轨-26dB，2秒淡入，片尾前1秒淡出，对白侧链压低。',
    'speech_music_by_cue': rows, 'minimum_voice_above_music_db': min(r['voice_above_music_db'] for r in rows),
    'actual_listening': 'not_reviewed', 'limits': '响度、声轨相对电平及静音不证明声调、音色、音乐情绪或口型正确。'}
(WORK / 'audio_machine_check.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k: result[k] for k in ['loudness', 'technical_checks', 'minimum_voice_above_music_db']}, ensure_ascii=False))
