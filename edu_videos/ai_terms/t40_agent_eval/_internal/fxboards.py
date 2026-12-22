"""Validate proposed VFX inserts against both language tracks. Writes no video."""
import json
from pathlib import Path

topic = Path(__file__).resolve().parents[1]
for lang in ('zh','en'):
    meta = json.loads((topic / ('audio_preview.json' if lang=='zh' else 'audio_preview.en.json')).read_text('utf8'))
    seen = []
    for item in meta['items']:
        if 'Seedance' not in item.get('note',''):
            continue
        lid = item['title'].split()[0]
        seen.append(lid)
        assert 'Seedance' in item['note'] and Path(item['image']).is_file()
        cue = next(c for c in meta['cues'] if c['t']>=item['t']-.01 and c['t']<item['end'])
        stop = max(c['end'] for c in meta['cues'] if c['t']>=cue['t'] and c['t']<item['end']-.01)
        print(lang, lid, cue['t'], stop, round(stop-cue['t'],2))
        assert stop - cue['t'] >= 5.0
    assert seen==['l07','l10','l17']
