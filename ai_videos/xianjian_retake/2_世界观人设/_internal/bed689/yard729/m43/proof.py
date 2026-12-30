from pathlib import Path
import sys,math,collections,json,hashlib
e=Path(__file__).resolve().parent; d=e.parents[1]; b=d/'m43'
sys.path.insert(0,str(e.parent))
from replay import run,walk,save,sha
walk.w=e
before=sha(save)
for k,q in [('axis',['0'*12,'0'*8,'0','333','0','0000','0000','0']),('south',['0'*11,'0'*5,'3333','0000','0','0','0','00','00','00'])]:
    if not (e/'game'/k/'walk.json').exists():run(k,q)
assert before==sha(save)
def rd(p):return json.loads(p.read_text('utf-8-sig'))
v=rd(e.parent/'verification.json')
provenance=[e.parent/'report.md',e.parent/'game/walkable_yard729.json',e.parent/'events.json',e.parent/'sprite_check.json',d/'photos/inn9/wide.png',*(d/'photos/inn8'/(n+'.png')for n in ['plan','front','side','reverse'])]
for root in [e.parent/'game',e/'game']:
    for p in root.glob('*/walk.json'):
        provenance.append(p)
        z=rd(p)
        assert all(sha(p.parent/t['frame'])==t['sha256']for t in z)
        if root==e.parent/'game':assert sha(p)==v['sources'][str(p)]
print('paths checked')
reports=[]
for tag in ['yuhang','yuhang_after']:
    s=rd(e/(tag+'.json')); o=s['objects'];det=s['detail']
    snap={}
    files=[b/(tag+p+'.json')for p in ['_actor_inn','_actor_branch','_court729','_sweep729','_layout']]
    provenance.extend(files)
    actor,branch,crt,sw,layout=[rd(f)for f in files]
    assert all(r['project']==s['sha256'] for r in [actor,branch,crt,sw])
    assert all(not j['intersections']and not j['ground']and j['layout']==sha(files[-1])for j in [actor,branch])
    for group in [86,87]:
        parts=[k for k,m in det.items() if any(c.startswith('事件'+str(group)) for c in m['collections'])]
        assert len(parts)==28 and all(len(det[k]['collections'])==1 for k in parts)
        snap[str(group)]=parts
    names=['门石','井石苔痕','水面','提梁','提梁手握','汲水桶','洗衣桶','洗衣盆','洗衣盆.001','洗衣盆.002','院东木桶','井绳','洗衣布','洗衣布.001','西舍 · 南扇','西舍 · 北扇','对门深影','小屋篱笆','编篱竹','门前青石']
    snap['objects']={k:o[k]for k in names}
    snap['sweep']={k:v for k,v in sw['components'].items()if '西舍' in k}
    snap['routePoses']=[actor['poses'],branch['poses']]
    route=collections.defaultdict(list)
    for i in actor['trace']+branch['trace']:route[i[0]].append(i[2:4])
    snap['routes']={k:[v[0],v[-1]]for k,v in route.items()}
    print(tag,'actor routes',[(k,[x for x in ls if x[1]<=-26.6 and x[1]>=-26.75][:3])for k,ls in route.items() if any(x[1]<=-26.6 and x[1]>=-26.75 for x in ls)])
    reports.append(dict(sha256=s['sha256'],snap=snap))
assert reports[0]['snap']==reports[1]['snap']
(e/'proof.json').write_text(json.dumps(dict(inputs={str(p):sha(p)for p in provenance},states=reports),ensure_ascii=False,indent=1),'utf8')
print('verified')
