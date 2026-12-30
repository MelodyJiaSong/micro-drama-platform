from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from tools.production_checklist import ProductionChecklist, ChecklistError

P=ROOT/'edu_videos/data_history/t01_scd_quant'
rel=lambda p:p.relative_to(ROOT).as_posix()
check=ProductionChecklist()
report=json.loads((P/'reviews/append_case_v2/preview_verification.json').read_text(encoding='utf-8'))
assert report['human_listening']=='pending' and report['video']=='not_rendered'
assert all(report['languages'][lang]['sentences']==48 for lang in ['zh'])

names=['README.md','beats.md','script.md','claims.json','learning.json',
       'case_model.py','build_storyboard.py','package.json','scenes/data.json',
       'audio_manifest.json','audio_preview.json','timeline.json','storyboard/storyboard.json',
       'storyboard/contact_sheet.jpg']
files=[P/name for name in names]
files+=sorted((P/'scenes/web').glob('s*.html'))
files+=sorted((P/'storyboard/current_frames/zh').glob('*.png'))
for lang in ['zh']:
    r=report['languages'][lang]
    directory=P/'audio/preview/append_case_v2'/('en' if lang=='en' else '')
    files += [directory/name for name in ['timeline.json','preview.m4a','sentence_captions.srt','lines/takes.json']]
    for line in r['active_lines']:
        audio=ROOT/line['wav']
        files += [audio,audio.with_suffix('.json')]
check.bind(P,[rel(p) for p in files])

frozen=P/'reviews/append_case_v2'
round3=P/'reviews/append_case_v2_r3'
mapping={
    'vision':([frozen/'facts_time_columns.md',frozen/'audience_time_columns.md'],
        'Independent expert and cold viewer verified progressive concepts and the five-row, two-time-column single case.'),
    'story':([frozen/'audience_time_columns.md'],
        'Independent cold viewer verified the current Chinese story and its five-row source table introduced in the first shot.'),
    'dialogue':([round3/'结果.md',round3/'checklist.json',frozen/'voice_zh_time_columns.md'],
        'Final Chinese narration and screen reviews passed; focused addendum covers the dual time columns and Chinese spoken terms. English is deferred.'),
    'audience':([frozen/'audience_time_columns.md'],
        'Fresh independent storyboard review only; blocker zero, not a claim of audio listening or human learning measurement.'),
    'truth':([frozen/'facts_time_columns.md',frozen/'facts_citations_final_v2.md'],
        'Independent expert and independent SQL checked all rows, versions, timestamps and report attributions; blocker zero.'),
    'filming':([frozen/'facts_time_columns.md',frozen/'screen_zh_time_columns.md',frozen/'preview_verification.json',
                P/'renders/web_check.log',P/'renders/en/web_check.log'],
        '24 visual shots map to 48 separate sentence clips; static layouts and actual audio timing checked; dynamic video pending.'),
    'assets':([frozen/'preview_verification.json',frozen/'browser/browser_verification.json'],
        'Synthetic data and programmed graphics; current speech clips hash-bound to the configured voice; decode and Range checked, hearing pending.'),
}
for key,(evidence,note) in mapping.items():
    check.complete(P,key,[rel(p) for p in evidence],'Kimi root (evidence registrar; independent authors named in reports)',note)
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
