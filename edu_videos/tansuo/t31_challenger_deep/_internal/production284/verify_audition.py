"""Deterministic coverage, decode, timing and loudness checks; never a listening/ASR pass."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[5]
TOPIC = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
results = []
for lang in ['zh', 'en']:
    suffix = '.en' if lang == 'en' else ''
    spec = json.loads((TOPIC/f'audio/preview_manifest{suffix}.json').read_text(encoding='utf-8'))
    preview = json.loads((TOPIC/f'audio_preview{suffix}.json').read_text(encoding='utf-8'))
    base = TOPIC/'audio/preview/visual-v2'/('en' if lang=='en' else '')
    timeline = json.loads((base/'timeline.json').read_text(encoding='utf-8'))
    desired = [(ln['speaker'], ln['text']) for sc in spec['scenes'] for sh in sc['shots'] for ln in sh['lines']]
    actual = [(ln['speaker'], ln['text']) for sh in timeline['shots'] for ln in sh['lines']]
    assert desired == actual and len(actual) == 36
    assert len(timeline['shots']) == len(preview['items']) == 26
    assert len(preview['chapters']) == 6
    assert len(preview['cues']) == 36
    over = [s['id'] for s in timeline['shots'] if s['over_max']]
    for before, after in zip(timeline['shots'], timeline['shots'][1:]):
        assert abs(before['start']+before['duration']-after['start']) < .01
    media = ROOT/preview['audio']
    probe = json.loads(subprocess.run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(media)], check=True, capture_output=True, text=True).stdout)
    duration = float(probe['format']['duration'])
    assert abs(duration-timeline['total']) < .15
    log = WORK/f'audio_metrics_{lang}.log'
    with log.open('w',encoding='utf-8') as out:
        subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(media),'-af','ebur128=peak=true','-f','null','-'], check=True, stdout=out, stderr=out)
    metrics = log.read_text(encoding='utf-8')
    integrated = re.findall(r'I:\s*(-?[\d.]+) LUFS',metrics)
    peak = re.findall(r'Peak:\s*(-?[\d.]+) dBFS',metrics)
    result = {'lang':lang, 'audio':preview['audio'], 'sha256':hashlib.sha256(media.read_bytes()).hexdigest(),
              'duration':duration, 'measured_timeline_total':timeline['total'], 'scenes':6,'shots':26,'lines':36,
              'text_and_speaker_order':'exact match to current manifest', 'all_shots_within_30s':not over,
              'over_preview_planning_limit':over,
              'limit_scope':'30s is the audition planning limit, not verification of a selected Seedance model; confirm provider limits before submission',
              'full_decode':'pass', 'integrated_lufs':float(integrated[-1]) if integrated else None,
              'true_peak_dbfs':float(peak[-1]) if peak else None,
              'remote_asr':'not_run_no_remote_asr','actual_listening':'not_done','user_listened':False}
    results.append(result)
(WORK/'audio_verification.json').write_text(json.dumps({'results':results,'scope':'machine checks only; not pronunciation, emotion or semantic listening acceptance'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(results,ensure_ascii=False,indent=1))
