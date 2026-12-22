import hashlib
import json
from pathlib import Path

topic=Path(__file__).resolve().parents[2]
inputs={n:hashlib.sha256((topic/n).read_bytes()).hexdigest() for n in ['script.md','script.en.md']}
roles=[]
for character,file in [('林','_internal/reviews/visual2_roles/lin_resumed_recheck.json'),('凯','_internal/reviews/visual2_roles/kai_resumed_recheck.json')]:
 path=topic/file
 data=json.loads(path.read_text(encoding='utf-8'))
 if data['input_sha256']!=inputs:raise SystemExit(f'{character}: stale report')
 roles.append({'character':character,'report':file,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(topic/'dialogue_review.json').write_text(json.dumps({'review_version':2,'main_runtime':'codex','input_sha256':inputs,'roles':roles,'note':'Independent role reviews and local rechecks; original blind-evidence limits retained; not actual audio listening.'},ensure_ascii=False,indent=2),encoding='utf-8')
print('Bound both actual current role reports.')
