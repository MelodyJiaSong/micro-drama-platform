from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[8]
E = ROOT / 'edu_videos/redian_xiangying/2026-11-28/03_production/t04_car_ai_boundaries'
D = E / 'reviews/subtitle205/design_r2'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


registry = json.loads((E / 'production/audience_reviews.json').read_text(encoding='utf-8-sig'))
inputs = {}
for key in ('storyboard', 'references', 'event_map', 'creative_plan'):
    p = ROOT / registry['inputs'][key]
    inputs[key] = {'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)}
    q = D / 'frozen_inputs' / key / p.name
    q.parent.mkdir(parents=True, exist_ok=True)
    q.write_bytes(p.read_bytes())

proofs = json.loads((E / 'reviews/subtitle205/proofs.json').read_text(encoding='utf-8'))
evidence = []
for p in (E / 'reviews/subtitle205/proofs.json', E / 'renders/exports/subtitle205/caption_layout.json', E / 'renders/exports/subtitle205/captions.zh.ass'):
    q = D / 'frozen_inputs' / p.name
    q.write_bytes(p.read_bytes())
    evidence.append({'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p), 'frozen_copy': q.relative_to(ROOT).as_posix()})
for frame in proofs['frames']:
    for entry in (frame, frame['phone']):
        p = ROOT / entry['path']
        assert sha(p) == entry['sha256'], str(p)
        q = D / 'frozen_inputs/proofs' / p.name
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_bytes(p.read_bytes())
        evidence.append({'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p), 'frozen_copy': q.relative_to(ROOT).as_posix()})
(D / 'evidence.json').write_text(json.dumps({'files': evidence}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
report = D / 'visual.design.report.md'
assert '\u5b57\u5e55' in report.read_text(encoding='utf-8')
record = {
    'mechanism_version': 2,
    'reviewer': '/root/subtitle205_visual',
    'attested_by': '/root/subtitle205_visual',
    'runtime': 'codex',
    'status': 'passed',
    'frozen_at': datetime.now(timezone.utc).isoformat(),
    'blockers': [],
    'scores': {'information': 2, 'appeal': 2, 'continuity': 2, 'effects_rhythm': 2, 'readability': 3},
    'inputs': inputs,
    'report': {'path': report.relative_to(ROOT).as_posix(), 'sha256': sha(report)},
    'coverage': {
        'scope': 'subtitle205_static_design_only',
        'method': 'view_image: all 14 phone proofs and native 004.50,108.00,128.80,198.00; complete candidate ASS caption inspection',
        'unverified': ['encoded video frames', 'full motion', 'audio and synchronization', 'unchanged English and original material design']
    },
    'motion_reviewed': False
}
(D / 'record.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'frozen_inputs': inputs, 'report': record['report']}, ensure_ascii=False))
