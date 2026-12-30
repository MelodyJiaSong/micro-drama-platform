import bpy,sys,json,math,collections
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np
s=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
d=Path(__file__).resolve().parent
objs=json.loads((d/'bounds.json').read_text('utf8'))['objects']
class Group:
 def __init__(self):self.verts=[];self.faces=[];self.names=[]
 def add(self,o):
  a=o.evaluated_get(deps)
  m=a.to_mesh();m.calc_loop_triangles()
  v=np.empty((len(m.vertices),3),np.float32)
  m.vertices.foreach_get('co',v.ravel())
  mat=np.array(a.matrix_world)
  v=v@mat[:3,:3].T+mat[:3,3]
  faces=np.empty((len(m.loop_triangles),3),np.int32)
  m.loop_triangles.foreach_get('vertices',faces.ravel())
  tris=v[faces]
  use=faces[np.all(tris.min(1)<[6.2,9.75,4.1],1)&np.all(tris.max(1)>[-6.2,-13,-.25],1)]
  a.to_mesh_clear()
  if not use.size:return
  q,idx=np.unique(use,return_inverse=True)
  self.faces.extend((idx.reshape((-1,3))+len(self.verts)).tolist())
  self.verts.extend(v[q].tolist())
  self.names.extend([o.name]*len(use))
 def done(self):
  self.tree=BVHTree.FromPolygons(self.verts,self.faces,all_triangles=True)
  self.verts=[];self.faces=[]
 def ray(self,p,v):
  h,_,i,t=self.tree.ray_cast(V(p),V(v),6)
  return [self.names[i],round(t,5),[round(x,5)for x in h]] if i is not None else None
 def near(self,p,dist=1.45):
  h,_,i,t=self.tree.find_nearest(V(p),dist)
  if i is not None:return [round(t,5),self.names[i],[round(x,5)for x in p],[round(x,5)for x in h]]
  return [10,'n/a',p,None]
floor,solid,foliage=Group(),Group(),Group()
for name,o in objs.items():
 if 'bounds' not in o or o['hidden']:continue
 lo,hi=o['bounds']
 if lo[2]>4.1 or hi[2]<-.25 or lo[0]>6.2 or hi[0]<-6.2:continue
 group=floor if hi[2]<.065 else foliage if name.startswith(('叶丛','山花','叶片','林叶')) else solid
 group.add(s.objects[name])
for g in [floor,solid,foliage]:g.done()
def span(y,z):
 left=solid.ray((0,y,z),(-1,0,0))
 right=solid.ray((0,y,z),(1,0,0))
 up=solid.ray((0,y,.4),(0,0,1))
 return {'at':[y,z],'left':left,'right':right,'width':round(left[1]+right[1],4) if left and right else None,'ceiling':up}
def sweep(nodes,step=.025):
 points=[]
 for p,q in zip(nodes,nodes[1:]):
  length=math.dist(p,q)
  n=math.ceil(length/step)
  for i in range(n):
   points.append(tuple(a+(b-a)*i/n for a,b in zip(p,q)))
 points.append(nodes[-1])
 z=[];contacts=[];soft=[];all_hits=[];elev=[];miss=[]
 for x,y in points:
  hit=floor.ray((x,y,.32),(0,0,-1))
  if not hit:
   miss.append((x,y));continue
  z0=hit[2][2]
  z.append(z0)
  samples=[(x,y,z0+h)for h in [.14,.25,.36,.47,.58,.69,.8,.91,1.02,1.13,1.24,1.35,1.46,1.57,1.68,1.76]]
  h=min(solid.near(q) for q in samples)
  leaf=min(foliage.near(q,.3)for q in samples)
  all_hits.append(h)
  if h[0]<.214:contacts.append(h)
  if leaf[0]<.214:soft.append(leaf)
  top=solid.ray((x,y,z0+.35),(0,0,1))
  if top:elev.append((round(top[1]+.35,5),top[0],x,y))
 return dict(nodes=nodes,count=len(points),step=step,miss=miss,span=[min(z),max(z)],maxStep=max(abs(x-y)for x,y in zip(z,z[1:])),lowest=min(elev)if elev else None,solid_min=min(all_hits),r214=len(contacts),r180=sum(h[0]<.18 for h in contacts),types=dict(collections.Counter(h[1]for h in contacts)),soft214=len(soft),firstSoft=soft[:1],samples=contacts)
paths={'central':[(0,-4),(0,9.36)],'71':[(-.30553,-.38129),(0,.28001)],'72':[(.30555,-.38131),(0,.28001)],'transverse':[(-2.14,-.3813),(2.14,-.3813)],'leftwall':[(-2.14,-.64),(-4.91,-.49)],'rightwall':[(2.14,-.64),(4.91,-.49)],'bank_contact':[(-4.90908,-.4878),(-4.8,-.4878)],'bridge_foot':[(2.86,-11.9),(2.86,-10.37),(2.42,-7.8),(.41,-5.15),(0,-4),(0,.72)],'probe_diag':[(-3.66,-5.03),(.11,-3.4)]}
out={'project':bpy.data.filepath,'counts':[len(g.names) for g in [floor,solid,foliage]],'openings':[span(y,z)for y in [-.12,0,.12,.65,4.48,8.96]for z in [.1,1.35,2.2]],'camera':{name:solid.near(o['eye']) for name,o in objs.items()if 'eye' in o and name.startswith('stonegate')},'paths':{name:sweep(nodes)for name,nodes in paths.items()}}
(d/'cross_sections.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
for name,v in out['paths'].items(): print(name,v['count'],v['solid_min'],v['r214'],v['r180'],v['soft214'],len(v['miss']),v['lowest'])
print('done')
