"""Bind this revision to actual assets and register existing independent evidence."""
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from tools.production_checklist import ProductionChecklist, ChecklistError

P=ROOT/'edu_videos/data_history/t01_scd_quant'
rel=lambda p:p.relative_to(ROOT).as_posix()
check=ProductionChecklist()
report=json.loads((P/'reviews/landing182/preview_verification.json').read_text(encoding='utf-8'))
assert report['human_listening']=='pending' and report['video']=='not_rendered'
assert all(report['languages'][lang]['sentences']==48 for lang in ['zh','en'])

names=['README.md','beats.md','script.md','script.en.md','claims.json','learning.json',
       'case_model.py','build_storyboard.py','package.json','scenes/data.json',
       'audio_manifest.json','audio_manifest.en.json','audio_preview.json','audio_preview.en.json',
       'timeline.json','timeline.en.json','storyboard/storyboard.json','storyboard/storyboard.en.json',
       'storyboard/contact_sheet.jpg','storyboard/contact_sheet.en.jpg']
files=[P/name for name in names]
files+=sorted((P/'scenes/web').glob('s*.html'))
files+=sorted((P/'storyboard/current_frames').glob('*/*.png'))
for lang in ['zh','en']:
    r=report['languages'][lang]
    directory=P/'audio/preview/landing182'/('en' if lang=='en' else '')
    files += [directory/name for name in ['timeline.json','preview.m4a','sentence_captions.srt','lines/takes.json']]
    for line in r['active_lines']:
        audio=ROOT/line['wav']
        files += [audio,audio.with_suffix('.json')]
check.bind(P,[rel(p) for p in files])

frozen=P/'reviews/landing182'
round3=P/'reviews/landing182_r3'
mapping={
    'vision':([frozen/'facts_final.md',frozen/'audience_storyboard.md'],
        'Independent expert and cold viewer verified the event-first five-column teaching scope.'),
    'story':([frozen/'audience_storyboard.md'],
        'Independent cold viewer read both complete scripts and all storyboard thumbnails; no understanding blocker.'),
    'dialogue':([round3/'结果.md',round3/'checklist.json'],
        'Four sole reviewers personally signed current narration and screen text in both languages; required issues cleared.'),
    'audience':([frozen/'audience_storyboard.md'],
        'Fresh independent graphic/story review only; not a claim of final audio/video viewing or human learning measurement.'),
    'truth':([frozen/'facts_final.md'],
        'Independent expert checked current inputs, fact visibility, half-open intervals and 48 independent SQL cases.'),
    'filming':([frozen/'facts_final.md',frozen/'audience_storyboard.md',frozen/'preview_verification.json',
                P/'renders/web_check.log',P/'renders/en/web_check.log'],
        '24 visual shots map to 48 separate sentence clips; source and static layout checked; dynamic video remains pending.'),
    'assets':([frozen/'preview_verification.json',frozen/'preview_surfaces.json'],
        'Synthetic data and programmed graphics; all current speech clips hash-bound to seed_audio and the configured channel voice; decode and Range checked, hearing pending.'),
}
for key,(evidence,note) in mapping.items():
    check.complete(P,key,[rel(p) for p in evidence],'Codex root (evidence registrar; independent authors named in reports)',note)
data=check.load(P)
assert [k for k,v in data['items'].items() if v['status']=='pending']==['audio','release']
check.current(P,data)
try:
    check.gate(P)
except ChecklistError as exc:
    (frozen/'production_gate.txt').write_text(str(exc)+'\n',encoding='utf-8')
    print(str(exc))
else:
    raise AssertionError('Pending actual listening must prevent video generation')
print('Bound current inputs; seven supported items complete; actual audio listening and release remain pending.')
