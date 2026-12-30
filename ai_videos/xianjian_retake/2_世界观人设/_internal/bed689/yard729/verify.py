from pathlib import Path
import json,hashlib,collections,math
d=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
parts=['门石','水面','洗衣盆','洗衣盆.001','洗衣桶','洗衣盆.002','院东木桶','汲水桶','井绳','洗衣布','洗衣布.001','西门厚板','对门深影','小屋踏石','檐下门楣','井石苔痕']
states=[]
for code in ['yuhang','yuhang_after']:
    obj=read(d/(code+'.json')); o=obj['objects']
    layout=read(d.parent/'m38'/(code+'_layout.json'))
    actor=read(d.parent/'m38'/(code+'_actor_inn.json'))
    assert actor['project']==obj['sha256'] and sha(d.parent/'m38'/(code+'_layout.json'))==actor['layout']
    p={k:o[k]for k in parts}
    print(code,obj['sha256'][:9],actor['poses'],len(actor['intersections']),len(actor['ground']),list(set(z[0]for z in actor['trace']))[:6])
    spots=[('well',7.52,-20.731,.98),('left',6.12,-21.63,.45),('right',8.92,-19.83,.45),('rear',5.87,-20.06,.27),('left-person',5.41,-21.42,.32),('right-person',9.65,-19.63,.32)]
    overlap={}
    for name,x,y,r in spots:
        obs=[]
        for key,(a,b,turn,hidden,typ,parent)in o.items():
            if hidden or typ not in ['MESH','CURVE'] or b[2]<.1 or a[2]>1.75 or a[0]>x+r or a[1]>y+r or b[0]<x-r or b[1]<y-r:continue
            obs.append(key)
        overlap[name]=obs
    print('AABB',{k:q[:6]for k,q in overlap.items()})
    states.append(dict(file=obj['path'],sha=obj['sha256'],parts=p,layout=actor['layout'],poses=actor['poses'],tentative=spots,overlap=overlap))
assert states[0]['parts']==states[1]['parts']
fpaths=list((d/'game').glob('*/walk.json'));n=0
for f in fpaths:
    for row in read(f):
        assert sha(f.parent/row['frame'])==row['sha256']
        n+=1
print('verified',n,'frames',len(fpaths),'routes')
refs=[d.parent/'photos/inn6/plan.png',d.parent/'photos/inn6/reverse.png',d.parent/'m38/inspection/house_yuhang_after/inn_front.jpg',d.parent/'innfinal03/independent.md',d/'independent.md',d/'game/walkable_yard729.json',d/'events.json',d/'sprite_check.json',d.parents[1]/'hd114/yuhang/inn_gate/plan.png',d.parents[1]/'hd114/yuhang/inn_gate/reverse.png']
marks=read(d/'source.json')
assert all(sha(Path(k))==v for k,v in marks.items())
c=dict(states=states,frame_count=n,route_count=len(fpaths),sources={str(f):sha(f)for f in [*refs,*fpaths]})
(d/'verification.json').write_text(json.dumps(c,ensure_ascii=False,indent=1),'utf8')
