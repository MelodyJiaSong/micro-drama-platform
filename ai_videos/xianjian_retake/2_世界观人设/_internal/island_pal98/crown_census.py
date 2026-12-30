"""水月宫的林冠以原24株的树根与各级枝梢为约束。保留石道与屋顶净空，补新梢、枝领和叶柄。"""
import os,sys,random,json,hashlib,math
from math import sin,cos,pi,sqrt
from pathlib import Path
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D
import bpy
from mathutils import Vector as V,Matrix
from collections import Counter
Z=V((0,0,1));X=V((1,0,0))
def suffix(o):
    return int(o.name.partition('.')[2] or '0')
def pt(p):
    return [round(t,6) for t in p]
def groups(s):
    trunks=sorted([o for o in s.objects if o.type=='MESH' and o.get('part')=='stonegate.tree' and o.name.startswith('枝干')],key=suffix)
    blades=sorted([o for o in s.objects if o.type=='MESH' and o.get('part')=='stonegate.tree' and o.name.startswith('林叶')],key=suffix)
    assert (len(trunks),len(blades))==(240,1008),(len(trunks),len(blades))
    for i in range(24):yield i,trunks[i*10:i*10+10],blades[i*42:i*42+42]
def branch(o):
    mesh=o.data
    ends=[face for face in mesh.polygons if len(face.vertices)>=6]
    if len(ends)!=2:raise ValueError((o.name,Counter(len(p.vertices)for p in mesh.polygons)))
    values=[]
    for p in ends:
        coords=[o.matrix_world@mesh.vertices[i].co for i in p.vertices]
        center=sum(coords,V())/len(coords)
        rad=sum((q-center).length for q in coords)/len(coords)
        values.append((center,rad))
    values.sort(key=lambda r:r[0].z)
    (a,r0),(b,r1)=values
    return a,b,r0,r1
def census(s,k):
    scenes=[]
    links=[]; sizes=[]; pos=[]
    for i,T,F in groups(s):
        nodes=[];leaf=[]
        for o in T:
            a,b,r0,r1=branch(o)
            nodes.append((a,b,r0,r1))
        for a,b,r0,r1 in nodes[1:]:
            d,p=min(((a-v[1]).length,j)for j,v in enumerate(nodes))
            links.append((d,p,i))
        for o in F:
            A=sum((o.matrix_world@V(p)for p in o.bound_box),V())/8
            d,p=min(((A-v[1]).length,j)for j,v in enumerate(nodes))
            leaf.append((p,round(d,3)))
            sizes.append(d)
        scenes.append([i,[[pt(a),pt(b),round(r,4),round(t,4)]for a,b,r,t in nodes],leaf])
        pos.append(tuple(round(a,2)for a in nodes[0][0]))
    print(k,'节端',Counter(t[1]for t in links),max(links),'冠幅',min(sizes),max(sizes),'根位',pos[:2],flush=True)
    print('结构',scenes[0],flush=True)
    return scenes

def southern(s):
    entries=[]
    for o in s.objects:
        if o.type!='MESH' or o.hide_render or o.get('part','').startswith('blocking.'):continue
        box=list(zip(*(o.matrix_world@V(v)for v in o.bound_box)))
        if max(box[2])<1.53 or max(box[1])< -75.3 or min(box[1])>-43.95 or min(box[0])>29 or max(box[0])<-22:continue
        entries.append([o.name,o.get('part'),len(o.data.vertices),[pt((min(ar),max(ar)))for ar in box],len(o.data.polygons),[m.name if m else '-'for m in o.data.materials][:9]])
    print('南林',Counter(row[1]for row in entries).most_common(12),flush=True)
    return entries
if __name__=='__main__':
    for v,k in (t.split('@')for t in sys.argv[sys.argv.index('--')+1:]):
        _,m,s=load(v,k)
        out=D/'reconciliation'/(v+'_'+k+'_crown.json')
        assert not out.exists()
        record=dict(engine=m['project'],south=southern(s),north=census(s,k))
        out.write_text(json.dumps(record,ensure_ascii=False,indent=1),'utf8')
