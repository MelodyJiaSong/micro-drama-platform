from pathlib import Path
import hashlib,json,os,datetime,sys
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

here=Path(__file__).resolve().parent
src=here.parent.parent/'m07'/'hill.blend'
dest=here/'plant_spans.json'
assert not dest.exists()
def sha(f):
    with f.open('rb') as h:
        return hashlib.file_digest(h,'sha256').hexdigest()
def stamp():return datetime.datetime.now().astimezone().isoformat()
reg=json.loads((here/'registry.json').read_text(encoding='utf-8-sig'))
digest=sha(src)
assert digest==reg['project']['sha256']
out=dict(source=digest,script=sha(Path(__file__)),started=stamp(),pid=os.getpid(),version=bpy.app.version_string,plants={})
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
scene=bpy.context.scene
scene.frame_set(1)
deps=bpy.context.evaluated_depsgraph_get()
metric=scene.unit_settings.scale_length
assert scene.unit_settings.system=='METRIC' and metric==1
print('read only',src,digest,flush=True)
def divided(ob):
    mesh=ob.data
    v=np.array([tuple(ob.matrix_world@p.co) for p in mesh.vertices],dtype='float64')
    mesh.calc_loop_triangles()
    t=np.array([tuple(tri.vertices) for tri in mesh.loop_triangles],dtype=int)
    parent=list(range(len(v)))
    def root(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    for i,j,k in t:
        i=root(i);parent[root(j)]=i;parent[root(k)]=i
    groups={}
    for q,(i,j,k) in enumerate(t):groups.setdefault(root(i),[]).append(q)
    return [(ob.name,inds,v[t[inds]]) for inds in groups.values()]
def bbox(tri):
    return np.stack((tri.min(axis=1),tri.max(axis=1)),axis=1)
def lower(a,b):
    delta=np.maximum(a[:,None,0]-b[None,:,1],b[None,:,0]-a[:,None,1])
    d=np.maximum(0,delta)
    return float(np.sqrt(np.min(np.einsum('ijk,ijk->ij',d,d))))
def projectpoint(point,camera):
    normalized=world_to_camera_view(scene,scene.objects[camera],Vector(point))
    return [round(normalized.x*1440,1),round((1.0-normalized.y)*810,1)]
for name,camera in [('止血草','herb_vermilion'),('龙涎草','herb_violet')]:
    obs=[o.evaluated_get(deps) for o in scene.objects if o.type=='MESH' and name in o.name and not o.hide_render]
    print(name,[(o.name,len(o.data.vertices)) for o in obs],flush=True)
    assert obs
    islands=[p for o in obs for p in divided(o)]
    assert len(islands)<2000
    boxes=[bbox(i[2]) for i in islands]
    condensed=np.array([[b[:,0].min(axis=0),b[:,1].max(axis=0)] for b in boxes])
    mat=np.full((len(boxes),len(boxes)),1e6)
    for i,a in enumerate(boxes):
        coarse=np.maximum(condensed[i,0]-condensed[:,1],condensed[:,0]-condensed[i,1])
        approx=np.linalg.norm(np.maximum(0,coarse),axis=1)
        for j in range(i+1,len(boxes)):
            mat[i,j]=mat[j,i]=approx[j] if approx[j]>.025 else lower(a,boxes[j])
    sets=[];pending=set(range(len(boxes)))
    while pending:
        g={min(pending)};stack=list(g);pending.difference_update(g)
        while stack:
            near=set(np.flatnonzero(mat[stack.pop()]<.00005).tolist())&pending
            stack.extend(near);pending.difference_update(near);g.update(near)
        sets.append(sorted(g))
    result=[]
    for g in sets:
        outside=[v for v in range(len(boxes)) if v not in g]
        all_tri=np.concatenate([islands[i][2] for i in g],axis=0)
        lo,hi=all_tri.min(axis=(0,1)),all_tri.max(axis=(0,1))
        ranks=mat[np.ix_(g,outside)]
        closest=np.unravel_index(np.argmin(ranks),ranks.shape) if outside else None
        nearest=outside[closest[1]] if closest else None
        sample=all_tri[0].mean(axis=0)
        result.append(dict(objects=sorted(set(islands[i][0] for i in g)),islands=g,triangles=len(all_tri),min=lo.tolist(),max=hi.tolist(),
            lowerGapMM=round(1000*float(ranks.min()),5) if outside else None,nearest=islands[nearest][0] if outside else None,
            first=[islands[g[0]][0],islands[g[0]][1][0]],surfacePoint=sample.tolist(),sourcePixel=projectpoint(sample,camera)))
    out['plants'][name]=dict(camera=camera,objects={o.name:dict(verts=len(o.data.vertices),faces=len(o.data.polygons),material=[m.name for m in o.data.materials if m],modifiers=[m.type for m in o.modifiers]) for o in obs},
        parts=len(islands),surfaceGroups=len(sets),groups=result)
    print(name,len(islands),len(sets),flush=True)
out['method']='All render-enabled meshes whose names contain the herb name, evaluated at frame 1. Group triangles by shared vertex. Merge island pairs within 0.05 mm by lower bound of per-triangle world AABBs. For islands whose bounding boxes are over 25 mm apart, use that simpler conservative lower bound. Positive lowerGapMM proves separation from other same-name mesh groups only. SourcePixel is projection on supplied 1440x810 detail, top-left origin.'
out['unchanged']=sha(src)==digest
out['closed']=stamp()
with dest.open('x',encoding='utf-8') as f:json.dump(out,f,ensure_ascii=False,indent=1)
print('verified',out['unchanged'],dest,flush=True)
