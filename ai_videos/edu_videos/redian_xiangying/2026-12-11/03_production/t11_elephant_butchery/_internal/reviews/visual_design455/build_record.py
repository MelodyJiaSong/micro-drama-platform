from pathlib import Path
import json, hashlib
from datetime import datetime, timezone

root = Path(__file__).resolve().parents[8]
film = Path('edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery')
folder = film / '_internal/reviews/visual_design455'
base = root / '.audit/adhoc_agents/2026-12-12/elephant-eval-correction'
def load(p):
    return json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def binding(p):
    return {'path': p.as_posix(), 'sha256': sha(root / p)}

assert (root / 'tools/hotspot_review_gate.py').is_file(), root
audience = load(root / film / 'production/audience_reviews.json')
state = load(root / film / 'production/state.json')
storyboard = load(root / film / 'storyboard.json')
manifest_path = Path(audience['inputs']['phone_frames'])
manifest = load(root / manifest_path)
first = load(base / 'review_r1/observations/first_observation.json')
assert storyboard['revision'] == 4
assert state['phone_review_languages'] == ['zh']
assert sha(base / 'review_r1/observations/first_observation.json') == 'a3ec04d9e945cca93e48919357395a99439e6d4a0b7a5e85599725d3c117cb6e'
assert sha(base / 'review_r1/observations/ab_comparison.json') == 'a0901a14e096256f25a5df2496c926991f35eb3a2b9c5044f1a0066bbb229c85'
old = {s['shot']: s for s in first['shots']}
shots = {s['key']: s for s in storyboard['shots']}
coverage, checks = [], []
for row in manifest['files']:
    item = old[row['shot']]
    previous = base / 'review_r1' / item['phone_viewed']
    current = root / row['path']
    assert row['language'] == 'zh'
    assert row['path'] == shots[row['shot']]['phone_image']
    assert sha(current) == row['sha256'] == sha(previous)
    coverage.append({'language': 'zh', 'shot': row['shot'], 'path': row['path'], 'observed': item['observed'] + '；沿用同SHA本人完整phone观察，未声称再次看图。'})
    checks.append({'shot': row['shot'], 'current_path': row['path'], 'sha256': row['sha256'], 'previous_viewed_path': str(previous), 'matched': True})
assert len(coverage) == 13 and {r['shot'] for r in coverage} == set(shots)
record = {
    'mechanism_version': 2, 'item': 'visual.design',
    'reviewer': '/root/visual_grader_455_r1', 'attested_by': '/root/visual_grader_455_r1',
    'runtime': 'codex', 'status': 'passed', 'frozen_at': datetime.now(timezone.utc).isoformat(),
    'blockers': [], 'scores': {'information': 3, 'appeal': 2, 'continuity': 2, 'effects_rhythm': 2, 'readability': 2},
    'inputs': {k: binding(Path(audience['inputs'][k])) for k in ['storyboard', 'references', 'event_map', 'creative_plan', 'phone_frames']},
    'report': binding(folder / 'report.md'),
    'scope': 'Chinese static design and proposed motion only; no actual video or audience effect claim',
    'phone_review': {
        'size': [360, 640],
        'method': '本人在本链隔离评测以view_image逐张查看13张完整360×640手机图，冻结首次观察后核native V04/V09/V10/V11；随后亲看13对26张完整A/B手机图并冻结比较。本次计算当前manifest、storyboard映射及此前实际所看副本SHA，13镜相同，沿用上述真实观察，不声称重新看图。',
        'manifest': binding(manifest_path), 'coverage': coverage
    },
    'limitations': ['本次只登记visual.design，不登记实际成片visual.final。', 'V10原图内部条纹无法逐条确认；V11不支持逐件复核全部连线。', '未审音频、真实动态、完整字幕时序或真人观看效果。']
}
(root / folder / 'mapping_verification.json').write_text(json.dumps({'files': checks}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(root / folder / 'record.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'root': str(root), 'coverage': len(coverage), 'report_sha256': record['report']['sha256'], 'record_sha256': sha(root / folder / 'record.json')}, ensure_ascii=False))
