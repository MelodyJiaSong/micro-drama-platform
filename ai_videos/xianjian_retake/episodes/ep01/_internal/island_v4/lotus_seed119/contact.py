from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
H=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=read(H/'track.json');shots=meta['shots']
s=bpy.context.scene
assert sha(Path(bpy.data.filepath))==meta['layout']
assert s.frame_start==1 and s.frame_end==meta['frames']==4943
assert s.render.fps==24 and len(s.timeline_markers)==len(shots)==95
assert all(x['a']==y['b']+1 for x,y in zip(shots[1:],shots))
objs=bpy.data.objects
def chain(o):
 while o:
  yield o.name
  o=o.parent
def const(o):
 return not any(objs[k].animation_data for k in chain(o))
for root,f,g in meta['duals']:
 assert root in set(chain(objs[f])).intersection(chain(objs[g])),[root,f,g]
 assert '电影预演' in objs[f].users_collection[0].name and '位置参考' in objs[g].users_collection[0].name,(f,g)
def packed():
 return hashlib.sha256(json.dumps([(o.name,tuple(round(x,5)for row in o.matrix_world for x in row))for o in fixed],ensure_ascii=False).encode('utf8')).hexdigest()
s.frame_set(1)
fixed=[o for o in s.objects if o.type=='MESH' and const(o)];fingerprint=packed()
cache={}
def at(o,key,i):
 id=(o.name,key)
 if id not in cache:
  ch=o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
  cache[id]=sorted([f for f in ch if f.data_path==key],key=lambda f:f.array_index)
 return V([f.evaluate(i)for f in cache[id]])
def solid(o):
 q=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=q.data
 return BVHTree.FromPolygons([q.matrix_world @ v.co for v in m.vertices],[p.vertices[:]for p in m.polygons])
def check(m):
 s.frame_set(m)
 head=objs['铁锤']
 parts=[o for o in s.objects if o.type=='MESH' and f'石身{j}.1' in chain(o) and not o.name.startswith('B.')]
 h=solid(head);v=[head.matrix_world@v.co for v in head.data.vertices]
 hits=[];d=999
 for part in parts:
  other=solid(part)
  if h.overlap(other):hits.append(part.name);d=0
  else:d=min(d,*(other.find_nearest(p)[3] for p in v))
 return [m,round(d,6),hits]

out={}
for j,f in enumerate([1294,1938,2050,2740,3062,3569],1):
 v=[check(f+i) for i in (-6,-2,-1,0,1,5,10)]
 out[j]=v
 print(j,v,flush=True)
(H/'contact.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
