"""Read-only API and source checks; does not claim browser playback or hearing."""
from pathlib import Path
import hashlib
import json
import re
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[5]
P = ROOT / 'edu_videos/data_history/t01_scd_quant'
OUT = P / 'reviews/landing182'
rel = lambda p: p.relative_to(ROOT).as_posix()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def api(endpoint, **query):
    with urllib.request.urlopen('http://127.0.0.1:8766/api/' + endpoint + '?' + urllib.parse.urlencode(query)) as response:
        return json.load(response)

report = {'browser_ui': 'not_checked_browser_host_unavailable',
          'browser_observation': 'CUA inventory returned no browsers and browser access host unavailable; no user Chrome tab controlled.',
          'human_listening': 'pending', 'dynamic_video': 'not_rendered'}
tree = api('tree', lazy=1)
matches = []
def walk(value):
    if isinstance(value, dict):
        if value.get('path') == rel(P):
            matches.append({k: v for k, v in value.items() if k not in ['children', 'content']})
        for child in value.values():
            walk(child)
    elif isinstance(value, list):
        for child in value:
            walk(child)
walk(tree)
assert matches, 'Current topic is absent from navigation API'
report['navigation_api'] = matches

demo_path = P / 'previews/sentence_demo/audio_preview.json'
demo = json.loads(api('file', path=rel(demo_path))['content'])
assert demo['version'] == 'landing182_sentence_demo'
assert len(demo['cues']) == 6 and len(demo['items']) == 3 and demo['duration'] == 41
for index, cue in enumerate(demo['cues']):
    assert cue['t'] < cue['end']
    if index:
        assert demo['cues'][index-1]['end'] <= cue['t']
    assert len(re.findall(r'[\u3002\uff1f\uff01]', cue['text'])) == 1
audio = ROOT / demo['audio']
request = urllib.request.Request('http://127.0.0.1:8766/api/media?' + urllib.parse.urlencode({'path':rel(audio)}),
                                 headers={'Range':'bytes=0-1023'})
with urllib.request.urlopen(request) as response:
    assert response.status == 206 and len(response.read()) == 1024
report['supplementary_demo'] = {'duration':41,'sentences':6,'shots':3,
                              'scope':'First scene only; not whole episode or dynamic movie',
                              'audio_sha256':sha(audio),'media_range_status':206}

frozen = []
for name in ['audience_storyboard.md','facts_final.md']:
    text = (OUT/name).read_text(encoding='utf-8')
    matched = []
    for line in text.splitlines():
        # Only frozen-input rows, not arbitrary historical SHA citations.
        if not line.startswith('|'):
            continue
        values = [cell.strip().strip('`') for cell in line.strip('|').split('|')]
        if len(values) < 2 or not re.fullmatch(r'[a-fA-F0-9]{64}', values[-1]):
            continue
        path = P / values[0]
        if path.is_file():
            assert sha(path).lower() == values[-1].lower(), (name, values[0])
            matched.append(values[0])
    assert len(matched) >= 4, (name, matched)
    frozen.append({'report':name,'sha256':sha(OUT/name),'verified_input_rows':matched})
report['independent_reports'] = frozen
component = ROOT/'projects/ai_video_management/apps/ui/src/components/EpisodeFilmPreview.tsx'
source = component.read_text(encoding='utf-8')
assert '.find(c => now >= c.t && now < c.end)' in source
assert '{cue.text}</p>' in source
report['caption_component_source'] = {'path':rel(component),'sha256':sha(component),
    'verified':'find selects one current cue and renders its text; source inspection only'}
(OUT/'preview_surfaces.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'nav_matches':len(matches),'demo_seconds':41,'reports_checked':len(frozen),'browser':report['browser_ui']}))
