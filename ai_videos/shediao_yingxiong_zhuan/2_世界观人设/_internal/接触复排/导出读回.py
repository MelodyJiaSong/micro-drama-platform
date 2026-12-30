import bpy,sys,json,hashlib,base64
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np
base=Path(__file__).resolve().parent
dest=base/'读回';dest.mkdir(exist_ok=True)
def tree(ob):
 return BVHTree.FromPolygons([v.co for v in ob.data.vertices],[p.vertices[:]for p in ob.data.polygons])
def gap(x,T):
 v,n,_,d=T.find_nearest(x)
 return d if (x-v).dot(n)>0 else -d
def run(k):
 p=base/(k+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
 s=bpy.context.scene;obs=bpy.data.objects
 active=sorted([o for o in s.objects if o.type=='MESH'and o.parent and not o.hide_viewport and not o.hide_render],key=lambda o:o.name)
 assert active
 parts=[];bank={};col={}
 for o in active:
  m=o.data
  if m.name not in bank:
   m.calc_loop_triangles()
   bank[m.name]=[[[round(c,6)for c in v.co]for v in m.vertices],[t.vertices[:]for t in m.loop_triangles]]
  color=[round(c,4)for c in o.active_material.diffuse_color[:3]]if o.active_material else [.55]*3
  parts.append([o.name,m.name,color])
 fingers={};full=[];stats={};data=[]
 if k!='k123':
  r=json.loads((base/(k+'.json')).read_text('utf8'))
  assert [o.name for o in active]==r['visible']
  grips=r['grip']
  if grips or k=='k095':
   if k=='k095':grips=['.R']
   w=obs['折扇' if k=='k095' else next(i for i in active if i.name in ('枪','刀','剑','左剑','旗','棒','左绳','鞭','桨','杖','弓','担')).name];wt=tree(w)
  if k=='k001':
   target=obs['道人·避让胸位'];tt=tree(target)
  if k=='k076':
   sur=[(o,tree(o))for o in (obs['受术者·背部'],obs['肩位'])]
  if k=='k077':blade=obs['铁剑·平托'];bt=tree(blade)
 for f in range(1,s.frame_end+1):
  s.frame_set(f)
  data.append([o.matrix_world.copy()for o in active])
  if k=='k123':continue
  for suf in grips:
   for n in ['thumb','index','middle','ring','little']:
    vals=[]
    for j in range(3):
     o=obs[n+str(j)+suf]
     A=w.matrix_world.inverted()@o.matrix_world
     vals.extend(gap(A@v.co,wt) for v in o.data.vertices)
    fingers.setdefault(n+suf,[]).append(round(min(vals)*1000,3))
  if k=='k001':
   A=target.matrix_world.inverted()@w.matrix_world
   full.append(round(min(gap(A@v.co,tt)for v in w.data.vertices)*1000,3))
  if k=='k076':
   o=obs['index2.R']
   vals=[]
   for mesh,T in sur:
    A=mesh.matrix_world.inverted()@o.matrix_world
    vals.extend(gap(A@v.co,T)for v in o.data.vertices)
   full.append(round(min(vals)*1000,3))
  if k=='k077':
   A=blade.matrix_world.inverted()
   full.append(round(min(gap((A@ob.matrix_world)@v.co,bt)for ob in active if ob.name.endswith('.L')and ob.name.startswith(('掌面','thumb','index','middle','ring','little'))for v in ob.data.vertices)*1000,3))
 arr=np.array(data,dtype='<f4')[:,:,:3,:]
 assert arr.shape==(s.frame_end,len(active),3,4)
 sha=hashlib.sha256(p.read_bytes()).hexdigest()
 result=dict(hash=sha,parts=parts,bank=bank,frames=s.frame_end,poses=base64.b64encode(arr.tobytes()).decode(),id=k)
 (dest/(k+'.js')).write_text('loadPose('+json.dumps(result,ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
 (dest/(k+'.json')).write_text(json.dumps(dict(hash=sha,mm=fingers,surface=full,meshes=len(active)),ensure_ascii=False),encoding='utf8')
 print(k,len(parts),len(bank),min(full or [0]),flush=True)
keys=sys.argv[sys.argv.index('--')+1:]
for k in keys or ['k%03d'%i for i in range(1,152)]:run(k)
