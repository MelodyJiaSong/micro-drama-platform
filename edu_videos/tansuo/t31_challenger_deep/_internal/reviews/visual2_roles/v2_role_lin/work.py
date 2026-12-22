import sys,json,re,hashlib
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).resolve().parents[4]
here=Path(__file__).parent
sources={n:root/n for n in ['script.md','script.en.md']}
sha={n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in sources.items()}
def parse(p):
    scene=''; rows=[]
    for line in p.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('#'): scene=line
        m=re.match(r'^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$',line)
        if m: rows.append(dict(id=m[1],speaker=m[2],text=m[3],scene=scene))
    return rows
zh=parse(sources['script.md']); en=parse(sources['script.en.md'])
ids=[i for i,x in enumerate(zh) if x['speaker']=='林']
path=here/'blind.json'
data=json.loads(path.read_text(encoding='utf-8')) if path.exists() else dict(worker_id='/root/v2_role_lin',input_sha256=sha,method='Sequential masked Lin lines; only scene and previous Kai line shown. No future dialogue read before blind writing.',rows=[])
if data['input_sha256']!=sha: raise SystemExit('SOURCE CHANGED')
if len(sys.argv)>1:
    new=json.loads(sys.stdin.read() if sys.argv[1]=='--blind' else sys.argv[1]); new['id']=zh[ids[len(data['rows'])]]['id']; data['rows'].append(new)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('FROZEN',new['id'])
if len(data['rows'])<len(ids):
    i=ids[len(data['rows'])]; j=next((j for j in range(i-1,-1,-1) if zh[j]['speaker']=='凯'),None); prev=zh[j] if j is not None else None; preve=en[j] if j is not None else None
    print(json.dumps(dict(id=zh[i]['id'],scene_zh=zh[i]['scene'],scene_en=en[i]['scene'],previous_zh=prev,previous_en=preve),ensure_ascii=False))
else:
    raw=path.read_bytes(); (here/'blind.sha256').write_text(hashlib.sha256(raw).hexdigest(),encoding='utf-8'); print('ALL BLIND FROZEN',len(ids),hashlib.sha256(raw).hexdigest())
