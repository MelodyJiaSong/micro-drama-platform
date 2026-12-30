"""以工程实际足底网格向下测量，列出承托面、间隙与表层细物。只输出检测，不修改片场。"""
import os,sys,json,math
sys.path.insert(0,os.path.dirname(__file__))
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from supports import cast_visible
from levels import D,load
import numpy as np
from pathlib import Path
def box(o):
    a=np.asarray(o.matrix_world)
    p=np.asarray(o.bound_box)@a[:3,:3].T+a[:3,-1]
    return p.min(axis=0),p.max(axis=0)
def mesh(o,dg):
    a=o.evaluated_get(dg);m=a.to_mesh()
    try:
        pts=[a.matrix_world@p.co for p in m.vertices]
        m.calc_loop_triangles()
        return pts,[tuple(p.vertices) for p in m.loop_triangles]
    finally:a.to_mesh_clear()

def measure(s,persons):
    results=[]
    with cast_visible(s):
        dg=bpy.context.evaluated_depsgraph_get()
        models={};obs=[];bounds=[]
        for o in s.objects:
            if o.type!='MESH':continue
            part=o.get('part','');n=o.name.split('.')[0]
            if part.startswith('blocking.'):
                if n not in ('左足','右足'):continue
                pts,_=mesh(o,dg)
                models[o]=(n,np.array(pts).mean(axis=0),pts)
            elif not o.hide_render and not part.startswith(('blocking','actors','cast')):
                lo,hi=box(o);obs.append(o);bounds.append((*lo,*hi))
        q=np.asarray(bounds)
        cache={}
        for j,a in enumerate(persons):
            for side in ('左足','右足'):
                if side not in a.get('joints',{}):continue
                mark=a['joints'][side];dist,o=min(((float(np.linalg.norm(mid-mark)),o) for o,(k,mid,pts)in models.items() if k==side),default=(99,None),key=lambda x:x[0])
                if dist>.225:continue
                k,mid,pts=models.pop(o)
                pp=np.array(pts);low=pp.min(axis=0);high=pp.max(axis=0)
                low[2]-=.167;high[2]+=.119
                hits=np.flatnonzero(np.all((low<q[:,3:])&(high>q[:,:3]),axis=1));candidates=[]
                for z in hits:
                    v=obs[z];nm=v.name
                    if z not in cache:
                        v1,f1=mesh(v,dg)
                        if not f1:continue
                        cache[z]=BVHTree.FromPolygons(v1,f1,all_triangles=True)
                    errors=[]
                    for p in pts:
                        if p.z>mid[2]:continue
                        cp,norm,_,_=cache[z].ray_cast((p.x,p.y,float(mid[2]+.104)),(0,0,-1),.334)
                        if cp is not None:errors.append(float(p.z-cp.z))
                    if errors:
                        candidates.append(dict(name=nm,tag=v.get('part',''),load=bool(v.get('support')),gap=round(min(errors),7),n=len(errors)))
                candidates.sort(key=lambda c:c['gap'])
                r=dict(person=j,area=a['area'],action=a['action'],foot=o.name,point=mid.tolist(),below=candidates)
                print(r['area'],r['action'],o.name,[(t['name'],t['gap'],t['n'])for t in candidates[:4]],flush=True)
                results.append(r)
    return results
if __name__=='__main__':
    batch=sys.argv[sys.argv.index('--')+1:]
    for tag in batch:
        ver,k=tag.split('/')
        _,m,s=load(ver,k)
        t=json.loads((D/ver/(k+'_technical.json')).read_bytes())
        assert t['project']==m['project']
        data=measure(s,t['cast']['people'])
        path=D/'reconciliation'/(ver+'_'+k+'_soles.json')
        obj=dict(instance=k,project=m['project'],items=data)
        if path.exists():assert json.loads(path.read_bytes())==obj
        else:path.write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
