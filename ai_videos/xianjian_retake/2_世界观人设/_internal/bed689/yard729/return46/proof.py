from basis import *
from PIL import Image
import numpy as np
v=rd(e.parent/'verification.json');g=e/'game'
inputs=[e.parent/'report.md',e.parent/'game/walkable_yard729.json',e.parent/'events.json',e.parent/'sprite_check.json',b/'selection.json',*(d/f for f in rd(b/'selection.json')['inn'])]
for p in [e.parent/'m43/proof.json',e.parent/'m43/inspect.log',e.parent/'m43/comparison.json',e.parent/'m43/game/axis/walk.json',e.parent/'m43/game/south/walk.json']:inputs.append(p)
count=0
for f in sorted(g.glob('*/walk.json')):
    inputs.append(f);z=rd(f);count+=len(z)
    assert all(sha(f.parent/t['frame'])==t['sha256']for t in z)
print('walk',count,len(list(g.glob('*/walk.json'))))
reports=[]
for tag in ['yuhang','yuhang_after']:
    s=rd(e/(tag+'.json')); o=s['objects'];dt=s['detail']
    snap={}
    files=[b/(tag+p+'.json')for p in ['_actor_inn','_actor_branch','_court729','_sweep729','_layout']]
    inputs.extend(files)
    actor,branch,crt,sw,layout=[rd(f)for f in files]
    assert all(r['project']==s['sha256'] for r in [actor,branch,crt,sw])
    assert all(not j['intersections']and not j['ground']and j['layout']==sha(files[-1])for j in [actor,branch])
    for group in [86,87]:
        parts=[k for k,m in dt.items() if any(c.startswith('事件'+str(group)) for c in m['collections'])]
        assert len(parts)==28 and all(len(dt[k]['collections'])==1 for k in parts)
        snap[str(group)]=parts
    names=['门石','井石苔痕','水面','提梁','提梁手握','汲水桶','洗衣桶','洗衣盆','洗衣盆.001','洗衣盆.002','院东木桶','井绳','洗衣布','洗衣布.001','西舍 · 南扇','西舍 · 北扇','对门深影','小屋篱笆','口沿横竹甲','口沿横竹乙','门前青石','东街压口条石']
    snap['objects']={k:o[k]for k in names}
    snap['sweep']={k:v for k,v in sw['components'].items()if '西舍' in k}
    snap['routePoses']=[actor['poses'],branch['poses']]
    route=collections.defaultdict(list)
    for i in actor['trace']+branch['trace']:route[i[0]].append(i[2:4])
    snap['routes']={k:[v[0],v[-1]]for k,v in route.items()}
    snap['cross']={k:[xy for xy in v if -26.7<xy[1]<-26.55 or 14.98<xy[0]<15.10] for k,v in route.items() if k in ['院中穿过巷口','门石向东南穿篱到横街','门石向东穿街口']}
    print(tag,snap['cross'])
    reports.append(dict(sha256=s['sha256'],snap=snap))
assert reports[0]['snap']==reports[1]['snap']
metrics={}
for sub in ['house_yuhang','plans_yuhang','streets_yuhang','court_yuhang']:
    for f in sorted((b/'inspection'/sub).glob('*.jpg')):
        if not (f.name.startswith('inn_')or sub.startswith(('streets','court'))):continue
        inputs.append(f); r=f.with_suffix('.receipt.json') if sub in ['house_yuhang','plans_yuhang'] else f.with_suffix('.json')
        if r.exists():
            inputs.append(r);rec=rd(r);print(f.name,rec.get('project')==reports[0]['sha256'],rec.get('image')==sha(f))
        if f.name=='south.jpg':
            dat=np.array(Image.open(f).convert('L'));h,w=dat.shape
            for label,box in [('通道暗部',(.49,.36,.63,.73)),('入口地面',(.41,.81,.61,.95))]:
                x0,y0,x1,y1=box;v0=dat[int(h*y0):int(h*y1),int(w*x0):int(w*x1)]
                metrics[label]=dict(box=box,p10_median_p90=np.percentile(v0,[10,50,90]).tolist(),below16=round(float((v0<16).mean()),3))
print(metrics)
(e/'proof.json').write_text(json.dumps(dict(inputs={str(p):sha(p)for p in inputs},states=reports,gameFrames=count,south=metrics),ensure_ascii=False,indent=1),'utf8')
