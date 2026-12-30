"""用导出世界坐标查支撑、膝踝与两腿间距，供复核时定位，自检不授独立通过。"""
from pathlib import Path
import csv,json,sys,math,itertools,hashlib
import numpy as np
M=Path(__file__).resolve().parent
def run(d):
    def table(k):
        with (d/(k+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
    p=table('pose')
    c=table('contact')
    q=table('screen')
    assert len(p)==len(c)==len(q)>0
    m={k:np.array([float(r[k]) for r in p]) for k in p[0]}
    joints={k:np.stack([m[k+v] for v in 'XYZ'],axis=1) for k in ('hip','rFoot','lFoot','rHip','lHip','rKnee','lKnee','rPalm','lPalm','head')}
    def spans(nums):return [[int(g[0]),int(g[-1])] for _,chunk in itertools.groupby(enumerate(nums),key=lambda v:v[1]-v[0])if (g:=[x[1]for x in chunk])]
    def dot(x,y):return np.sum(x*y,axis=1)
    def clip(j):return np.clip(j,0,1)
    def gap(a,b,c,d):
        u=b-a;v=d-c;w=a-c
        aa=dot(u,u);bb=dot(u,v);cc=dot(v,v);dd=dot(u,w);ee=dot(v,w)
        s=clip((bb*ee-cc*dd)/np.maximum(aa*cc-bb**2,1e-10))
        t=clip((bb*s+ee)/np.maximum(cc,1e-10))
        s=clip((bb*t-dd)/np.maximum(aa,1e-10))
        return np.linalg.norm(w+s[:,None]*u-t[:,None]*v,axis=1)
    valid=m['visible']>0
    def record(distance,bound):
        a=np.where(valid,distance,np.inf)
        return [round(float(np.min(a)),5),int(np.argmin(a)),spans(np.where(a<bound)[0])]
    xx={}
    for k in ('Knee','Foot'):
        xx[k]=record(np.linalg.norm(joints['l'+k]-joints['r'+k],axis=1),.132)
    for k,j in [('Hip','Knee'),('Knee','Foot')]:
        xx[k+'_'+j]=record(gap(*(joints[a+b] for a in 'rl' for b in (k,j))),.128)
    rel=np.minimum(m['rFootY'],m['lFootY'])-.079
    xx['air']=spans(np.where(valid&(rel>.0001))[0])
    for a in 'rl':
        xyz=joints[a+'Foot'];y=xyz[:,1]-.079
        frozen=(abs(y)<1e-5)&valid
        bad=np.where((np.linalg.norm(np.diff(xyz,axis=0),axis=1)>.001)&frozen[:-1]&frozen[1:])[0]
        xx[a+'plantMove']=spans(bad)
    for rows in (c,q):
        for k in rows[0]:
            if k in ['frame','visible','volumes']:continue
            val=[(float(r[k]),i) for i,r in enumerate(rows) if r[k]!='']
            if not val:continue
            if min(val)[0]<-.001 or rows is q and max(val)[0]>1:
                xx[k]=[min(val),max(val),spans([n for v,n in val if v<-.001 or rows is q and v>1])]
    target=M/'checks'/d.parent.name/d.name/'support.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    summary=dict(revision=d.parent.name,cue=d.name,frames=len(p),measurements=xx,
                 hash={k:hashlib.sha256((d/(k+'.csv')).read_bytes()).hexdigest()for k in ['pose','contact','screen']},
                 criteria='膝踝中心 132 mm、骨段 128 mm、足底 0.1 mm，低于阈值逐项查图。空中、浮水或坐骑另读接触面。')
    target.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    print(d.parent.name,d.name,[(k,v) for k,v in xx.items() if v and (k not in ['Knee','Foot','Hip_Knee','Knee_Foot'] or v[2])],flush=True)
if __name__=='__main__':
    for ver in sys.argv[1:]:
        for f in sorted((M/'takes'/ver).glob('*/pose.csv')):
            if not any(f.with_name(x+'.ok').exists() for x in ('verify','export','trace','preview')):continue
            run(f.parent)
