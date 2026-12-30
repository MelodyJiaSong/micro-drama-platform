from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from pathlib import Path

WORK = Path(__file__).resolve().parent
timeline_path = WORK / 'production_timeline.json'
timeline = json.loads(timeline_path.read_text(encoding='utf-8'))
normalize = lambda text: re.sub(r'[^\w]', '', text)
report = {}
for shot_id in ('V01', 'V04'):
    transcript = json.loads((WORK / f'retake_asr/{shot_id}/transcript.json').read_text(encoding='utf-8'))
    actual = transcript['actual_transcription']
    shot = next(s for s in timeline['shots'] if s['id'] == shot_id)
    cues = [c for c in timeline['subtitles'] if c['shot'] == shot_id]
    expected = ''.join(normalize(c['text']) for c in cues)
    characters = []
    for word in actual['words']:
        text = normalize(word['text'])
        for index, character in enumerate(text):
            duration = (float(word['end']) - float(word['start'])) / len(text)
            characters.append({'actual': character,
                'start': round(shot['offset'] + float(word['start']) + index * duration, 3),
                'end': round(shot['offset'] + float(word['start']) + (index + 1) * duration, 3)})
    decoded = ''.join(c['actual'] for c in characters)
    matcher = SequenceMatcher(None, expected, decoded)
    similarity = matcher.ratio()
    substitutions_only = all(tag in {'equal', 'replace'} and i2 - i1 == j2 - j1
                             for tag, i1, i2, j1, j2 in matcher.get_opcodes())
    if len(characters) != len(expected) or similarity < .9 or not substitutions_only:
        raise ValueError(f'{shot_id}文字无法安全逐字对齐：{similarity}')
    position = 0
    for cue in cues:
        count = len(normalize(cue['text']))
        selected = characters[position:position + count]
        cue.update({'start': selected[0]['start'], 'end': selected[-1]['end'],
                    'character_timings': selected, 'timing_basis': 'remote_asr_from_actual_retake_audio'})
        position += count
    report[shot_id] = {'expected': expected, 'actual_asr': actual['text'], 'similarity': similarity,
                       'status': 'matched_text_only' if expected == decoded else 'term_flag_requires_listening',
                       'limits': 'ASR仅用于时间对齐和文字疑点；不证明声调、音色或口型通过。'}
timeline_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(WORK / 'retake_asr/summary.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
