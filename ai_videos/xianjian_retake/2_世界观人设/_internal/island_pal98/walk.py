"""重开当前工程。逐点从实体表面求落脚及肩、头、手提物净空，不代替剧情审查。"""
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from probe import *
from peach import visible_cells
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
def read(p):return json.loads(p.read_bytes())
class Traces:
 def __init__(self):
  self.v=[];self.f=[];self.names=[];self.blocks=[];self.nv=self.tris=self.points=self.faces=0
 def append(self,m,o):
  # Exclude high canopies and underground faces, retain every intersecting triangle.
  coord=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',coord.ravel())
  t=np.array(o.matrix_world,dtype=np.float32)
  xyz=coord@t[:3,:3].T+t[:3,3]
  indices=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',indices.ravel())
  z=xyz[:,2][indices]
  indices=indices[(z.min(1)<4)&(z.max(1)>-.55)]
  if not indices.size:return
  keep,idx=np.unique(indices,return_inverse=True)
  # Bound temporary Python list allocation without dropping or approximating triangles.
  if self.tris+len(indices)>530000:self.flush()
  self.f.append(idx.reshape((-1,3)).astype('int32')+self.nv)
  self.v.append(xyz[keep]);self.nv+=len(keep)
  self.names.extend([o.name]*len(indices));self.tris+=len(indices)
 def flush(self):
  if not self.f:return
  coords=np.concatenate(self.v);faces=np.concatenate(self.f)
  low=coords.min(axis=0).tolist();high=coords.max(axis=0).tolist()
  bvh=BVHTree.FromPolygons(coords.tolist(),faces.tolist(),all_triangles=True)
  self.blocks.append((low,high,bvh,self.names))
  self.faces+=self.tris;self.points+=self.nv
  self.tris=self.nv=0;self.names=[];self.v=[];self.f=[]
 def finish(self):
  self.flush();print('碰撞面',self.points,self.faces,'分块',len(self.blocks),flush=True)
 def cast(self,p,q,n):
  best=(None,None,None);v=Vec(p);u=Vec(q)
  for low,high,bvh,names in self.blocks:
   r,_,i,d=bvh.ray_cast(v,u,n)
   if i is not None and (best[2]is None or d<best[2]):best=(r,names[i],d)
  return best
 def near(self,p,r):
  v=Vec(p);x,y,z=v;best=(None,None,None)
  for low,high,bvh,names in self.blocks:
   if x+r<low[0]-.00001 or x-r>high[0]+.00001 or y+r<low[1]-.00001 or y-r>high[1]+.00001 or z+r<low[2]-.00001 or z-r>high[2]+.00001:continue
   pt,_,i,d=bvh.find_nearest(v,r)
   if i is not None and (best[2]is None or d<best[2]):best=(pt,names[i],d)
  return best
surface=('墓园草地','东回转草径','西回转草径','墓道碎石','殿周散水','桥面整石','岸边土层','桥身续石','洞天岸基','石埠面','池岸地面','引桥','登陆草岸','登岛原木','坳底','八角台身','台心','八边包石','阵台步梁','步梁踏面','踏砖','来路石堤','离阵石堤','显形柱','渡叶','八棱水桩','石岸','登岸','泊位','接埠','阶石','水道','池路','孤台','浅滩','木桥','小砾延接','清沟','台阶')
soft=('叶丛','山花','林叶','浮叶','莲瓣','青芒','荷叶','落叶','落英','林底草甸','稀疏树冠','庭草','冢草','芦苇','厚叶纹','贴水','花径与落英','山脚竹叶','野草','岸花','苔面','水光','萍','竹叶','湿苔','花草','树梢','草丛','棱草','春梢','野菊','绿叶','林花','叶片','蕨叶','嫩叶','山桃叶','草絮','灌木叶','桃花','浅草','溪流','碎花','折枝叶','石缝草')
class Survey:
 def __init__(self,s):
  deps=bpy.context.evaluated_depsgraph_get();self.floor=Traces();self.wall=Traces();self.frame=Traces();self.exempt=Counter()
  invisible={o for c in bpy.data.collections if c.hide_render for o in c.all_objects}
  for o in s.objects:
   if o.type not in ['MESH','CURVE','FONT','SURFACE']or o.hide_render or o in invisible:continue
   tag=o.get('part','');part=tag.split('.')[-1];name=o.name
   # 仅体积散射的边界没有实体表面。明确检查材质输出，保留物体与排除计数。
   if o.get('介质') and o.type=='MESH'and len(o.material_slots)==1:
    mat=o.material_slots[0].material
    ports=[q for q in mat.node_tree.nodes if q.type=='OUTPUT_MATERIAL'] if mat and mat.use_nodes else []
    if len(ports)==1 and ports[0].inputs['Volume'].is_linked and not any(ports[0].inputs[k].is_linked for k in ('Surface','Displacement')):
     self.exempt['纯体积散射 · '+name]+=1;continue
   if tag.startswith('blocking.') or name.startswith(soft)or tag in ['outside.ocean','outside.mount','lotus.nymphaea','clearwell.water','maze.leaves','island.boat']:
    self.exempt[tag]+=1;continue
   a,b=zip(*[(p.z,p.z)for p in (o.matrix_world@Vec(z) for z in o.bound_box)])
   if min(a)>3.9 or max(b)<-.52:continue
   ground=o.get('support') or part in ('ground','floor','carpet','rug','steps') or name.startswith(surface)
   obs=o.evaluated_get(deps);m=obs.to_mesh();m.calc_loop_triangles()
   (self.floor if ground else self.wall).append(m,obs)
   if part in ('doors','walls'):self.frame.append(m,obs)
   obs.to_mesh_clear()
  for t in (self.frame,self.floor,self.wall):t.finish()
 def sole(self,x,y):
  p,label,_=self.floor.cast((x,y,.37),(0,0,-1),.765)
  return (p.z,label)if label else(-1,'')
 def port(self,p):
  x,y,h=p;z,_=self.sole(x,y)
  hits=[self.frame.cast((x,y,1.29),q,5)for q in ((-1,0,0),(1,0,0),(0,0,1))]
  if not all(r[1]for r in hits):return dict(at=p,problem='未检测到完整洞口')
  return dict(at=p,width=round(sum(r[-1]for r in hits[:2]),4),height=round(1.29+hits[2][-1]-z,4),edges=[r[1]for r in hits])
 def route(self,segments,step=.064,r=.224,full=False):
  count=0;rise=0;close=.46;issues=Counter();examples={};height=[];near=None
  footprints=[]
  def fail(key,w):
   issues[key]+=1;examples.setdefault(key,w)
  for a,b in segments:
   a,b=Vec(a[:2]),Vec(b[:2]);L=(a-b).length;n=max(1,math.ceil(L/step));prev=None
   for j in range(n+1):
    x,y=a.lerp(b,j/n);count+=1;z,tile=self.sole(x,y)
    if not tile:
     fail('脚下无支承',[x,y]);continue
    height.append(z)
    if full:footprints.append((x,y,z,tile))
    if prev is not None:
     rise=max(rise,abs(prev-z))
     if abs(prev-z)>.16:fail('单步高差',[x,y,prev,z,tile])
    prev=z
    for h,rr in [(.14,.14),(.32,.167),(.48,.164),(.64,.174),(.803,.201),(.953,.205),(1.103,.181),(1.26,.19),(1.407,r),(1.523,r),(1.63,.144),(1.745,.118)]:
     pt,name,dist=self.wall.near((x,y,z+h),max(rr+.02,min(.46,close+.01)))
     if not name:continue
     if dist<close:close=dist;near=[x,y,z,h,name]
     if dist<rr:fail(name.split('.')[0],[x,y,z,h,name,round(dist,4),list(pt)])
  return dict(samples=count,step=step,elevation=[min(height),max(height)]if height else [],maxStep=round(rise,5),nearest=near,distance=round(close,4),events=issues,examples=examples,path=footprints)
def grid(pos):
 return [(p,pos[u+i,v+j])for (u,v),p in pos.items()for i,j in [(1,0),(0,1)]if(u+i,v+j)in pos]
def follow(lst):return list(zip(lst,lst[1:]))
def journeys(k):
 src='shuiyue_after'if k.endswith('after')else'shuiyue'
 chart=read(base/'study'/(src+'_chart.json'))
 charts={n:{tuple(q):pt for q,pt in t['positions']}for n,t in chart.items()}
 yield '主殿与两翼',grid(charts['shuiyue']),.063,.214
 yield '殿前',grid(charts['stonegate']),.058,.214
 yield '内外门槛',[(charts['shuiyue'][a,79],charts['stonegate'][z,6])for a in [110,111,112]for z in [71,72]],.034,.269
 yield '长桥至殿',follow([(3.54,-47),(3.54,-41),(3.54,-11),(3.28,-7.8),(.405,-5.15),(0,-4.01),(0,.72),(0,9.65)]),.031,.323
 yield '东墓道',follow([(0,-3.83),(1,-5.97),(4.47,-6.55),(6.74,-6.06),(9.4,-5.63),(12.6,-4.17),(14,-1.26),(14.1,6.07),(14.28,10),(14.14,17),(13.8,25),(13.4,32.8),(9.68,34.2),(6.41,34.7),(3.2,35.9),(.4,36.25)]),.036,.274
 yield '西墓道',follow([(0,-3.2),(-.51,-6.536),(-4.81,-6.13),(-8.4,-6.28),(-9.5,-5.692),(-11.7,-3.635),(-14.1,-3.41),(-14.1,1),(-14.1,33.6),(-11.11,34.35),(-2.8,34.81),(.4,36.25)]),.036,.274
 yield '登埠穿林',follow([place(15,74,v)for v in (33,28,20,0,-17)]+[place(16,u,v) for u,v in [(117,94),(117,72),(116,58),(116,18),(116,2)]]+[place(18,90,46)]),.034,.268
 yield '洞天引桥',follow([place(19,89,-23),place(19,89,-28),place(17,61,46),place(17,61,32)]),.036,.28
 if k.endswith('after'):
  yield '破阵后中路',follow([place(19,u,v)for u,v in [(90,51),(90,42),(90,39),(89,39),(89,35),(90,35),(90,26),(89,25),(89,-24)]]),.051,.216
 for q,scene in [('grove17',17),('cliff',16),('coast',15),('canal',19)]:
  f=D/'game'/q/'grid.json'
  if not f.exists() or q=='canal' and not k.endswith('after'):continue
  a=read(f);points=visible_cells()if scene==17 else a['reachable'];yield '地图'+str(scene),grid({(u,v):place(scene,u,v)for u,v in points}),.143,.214
def inspect(ver,k):
 dst,meta,s=load(ver,k)
 Q=Survey(s)
 site=read(base/('shuiyue_after_site.json'if k.endswith('after')else'shuiyue_site.json'))
 report=dict(project=meta['project'],doors={t:Q.port(p['origin'])for t,p in site['links'].items()},routes={},excluded=Q.exempt)
 print(report['doors'],flush=True)
 for label,pairs,pitch,width in journeys(k):
  rec=Q.route(pairs,pitch,width,not label.startswith('地图')and len(pairs)<80)
  rec.update(segments=len(pairs),shoulderRadius=width)
  report['routes'][label]=rec
  print(label,rec['samples'],rec['maxStep'],rec['events'].most_common(8),flush=True)
  save(dst/(k+'_walk.json'),report)
 if meta.get('rehearsal'):
  from rehearsal import evaluate
  people=meta['rehearsal'];issues,checks=evaluate(None,people,Q,s)
  save(dst/(k+'_actors.json'),dict(project=meta['project'],actors=people,issues=issues,framing=checks))
  print('排演',k,len(people),'异常',len(issues),list(issues)[:23],flush=True)
if __name__=='__main__':
 ver,*kinds=sys.argv[sys.argv.index('--')+1:]
 for k in kinds:inspect(ver,k)
