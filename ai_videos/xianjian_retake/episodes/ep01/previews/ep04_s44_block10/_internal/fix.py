import sys,json,requests
from pathlib import Path
p=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/scene_reviews/s44/0001.json')
d=json.loads(p.read_bytes())
assert d['title'].startswith('EP04 · 走位预演 10')
for i in d['issues']:
 for m in i['materials']:m['role']=m['model']+' · '+m['spec']
p.write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
r=requests.get('http://127.0.0.1:8766/video-review/scenes/xianjian_retake/ep01/s44')
print(r.status_code,r.text.count('下载原件'),r.text.count('完整 Prompt'))
