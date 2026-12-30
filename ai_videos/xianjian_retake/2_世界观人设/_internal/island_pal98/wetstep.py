"""水道与墓园的导出前检验。以表面三角网落脚，不用不可见代理地坪填缝。"""
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from coasttest import *
from array18 import anchor
from sitepack import Set,suffix,select_cam,persist,teach,strip
from mathutils import Matrix
def alignplants(s):
 # Rigid moves for each trunk and its individual branches and crowns.
 old=[(-12.7,37.16),(-9.3,36.2),(-6.5,36.23),(-3.75,37.6),(-1.72,38.92),(3.09,36.7),(5.54,38.7),(8,36.5),(-6.1,42.02),(4.27,41.1),(-12.8,40.93),(10.9,40.5)]
 new=[(-15.7,36.446),(-15.316,40.612),(-10.477,42.83),(-6.448,43.77),(-1.681,43.398),(3.46,40.34),(5.978,39.176),(8.56,38.6),(-4.276,44.053),(4.161,42.056),(-12.8,41.31),(10.9,40.5)]
 groups=Counter()
 for o in s.objects:
  tag=o.get('part','');name=o.name.partition('.')[0]
  if tag=='tomb.edge' and name in ('树干','枝桠','稀疏树冠'):
   i=suffix(o)//(6 if name=='树干'else 12)
   nx,ny=new[i];x,y=old[i];groups[i]+=1
   o.location+=Vec((nx-x,ny-y,0))
  elif tag=='tomb.edge' and name=='林后缓坡':
   o.location.y+=3.18
  elif tag=='outside.foreshore'and name=='随岸湿坡':
   if min((o.matrix_world@Vec(v)).y for v in o.bound_box)>41:o.location.y+=1.174
  elif name in ('林岸远景','岸林','草甸') and tag in ('outside.bank','tomb.memorial'):
   # Shift whole clumps including underground roots. Parts south of the rear garden stay unchanged.
   if o.data.users>1:o.data=o.data.copy()
   a=o.matrix_world;inv=a.inverted();mesh=o.data;count=len(mesh.vertices)
   vertices=np.empty((count,3),np.float32);mesh.vertices.foreach_get('co',vertices.ravel())
   t=np.array(a);v=vertices@t[:3,:3].T+t[:3,3]
   edges=np.empty((len(mesh.edges),2),np.int32);mesh.edges.foreach_get('vertices',edges.ravel())
   roots=np.arange(count,dtype=np.int32)
   for it in range(64):
    l,r=roots[edges.T];lo=np.minimum(l,r)
    if (l==r).all():break
    np.minimum.at(roots,np.maximum(l,r),lo);roots=roots[roots]
   assert (roots[edges[:,0]]==roots[edges[:,1]]).all()
   floor=v[:,1].copy();mx=v[:,0].copy();over=v[:,1].copy()
   np.minimum.at(floor,roots,v[:,1]);np.maximum.at(mx,roots,v[:,0]);np.maximum.at(over,roots,v[:,1])
   use=(over[roots]>33.35)&(floor[roots]<43.502)
   west=use&(mx[roots]<-12.52)
   v[west,0]-=np.maximum(mx[roots[west]]+15.797,0)
   north=use&(~west)&(floor[roots]>37.7)&(mx[roots]<12.7)
   v[north,1]+=np.maximum(43.55-floor[roots[north]],0)*.77+.947
   t=np.array(inv)
   mesh.vertices.foreach_set('co',np.array(v@t[:3,:3].T+t[:3,3],np.float32).ravel());mesh.update()
  if name=='苔岸石'and tag=='outside.ferns' and o.type=='MESH':
   xp=list(zip(*(o.matrix_world@Vec(z)for z in o.bound_box)))
   if max(xp[0])<-12 and max(xp[1])>32.5:o.location.x-=max(0,max(xp[0])+15.92)
 assert len(groups)==12 and all(a==30 for a in groups.values()),groups
 source=s.objects['墓园草地']
 earth=source.copy();earth.name='墓园草地北缘'
 earth.data=source.data.copy()
 for c in source.users_collection:c.objects.link(earth)
 earth.location.y=44.625;earth.dimensions.y=2.262;earth['support']=True
 bpy.context.view_layer.update()
def dressing(s):
 for o in s.objects:
  if o.get('part','').startswith('maze.') and o.name.startswith(('点缀 · 台上碎砾','根茎及纹脉 · 褐色接驳叶','根茎及纹脉 · 承重绿叶','背水暗线','细凿棱')):
   # Relief is tested as part of the physical walking surface, including the foot height.
   o['support']=True
def treasure(s,m):
 # Original before238 has the chest at event coordinate 1408,432 over pillar
 # 71,-17. The playable edge is 77,-13 and must remain free.
 a=Vec((*metric.marker(77,-13),.238));b=Vec((*metric.marker(71,-17),.044))
 delta=b-a;shaft=[];items=0
 for o in s.objects:
  if o.get('part')!='maze.cache':continue
  if o.name.startswith('孤柱'):shaft.append(o)
  if o.name.startswith(('木匣','匣盖','箍带')):
   o.location+=delta;items+=1
   if o.name.startswith('木匣'):o['layout_ref']='水上木匣'
 assert len(shaft)==1 and items>=3,(items,len(shaft))
 bpy.data.batch_remove(ids=shaft)
 c=s.objects['arrays_cache'];c.location+=delta
 rec=m['cameras']['arrays_cache'];rec['eye']=list(c.location)
 if 'target'in rec:rec['target']=list(Vec(rec['target'])+delta)
 m['cache']={'cell':[71,-17],'origin':list(b),'evidence':'实机 before238 存档 22482 字节起 x=1408 y=432，图块 6，上层 6；lotus238/00095 和 00142 反算复核'}
 bpy.context.view_layer.update()
def test(s,k,folder):
 # Only for design diagnostics. Final checks always run against the whole reopened model.
 from types import SimpleNamespace
 zone=[]
 for o in s.objects:
  if o.type not in ('MESH','CURVE','SURFACE','FONT'):continue
  group=o.get('part','')
  if group.startswith('maze.'):zone.append(o);continue
  if group.startswith('blocking.'):continue
  bounds=tuple(zip(*(o.matrix_world@Vec(b)for b in o.bound_box)))
  if max(bounds[1])>32.57 and min(bounds[1])<44:zone.append(o)
 q=Survey(SimpleNamespace(objects=zone))
 result={}
 for n,pairs,h,r in examine(k):
  if n not in ('步梁与浮叶','上下渡叶','墓地后园'):continue
  a=q.route(pairs,h,r,False);result[n]=a;print(n,a['events'],flush=True)
 b=[]
 for n,pairs,h,r in examine('island'):
  if n!='步梁与浮叶':continue
  for p1,p2 in pairs:
   p1,p2=Vec(p1),Vec(p2)
   failed=[]
   for i in range(61):
    x,y=p1.lerp(p2,i/60)
    if not q.sole(x,y)[1]:failed.append([x,y])
   if failed:b.append([[round((u-3.54)/.61+151),round((-43.184-v)/.65-58.5)]for u,v in (p1,p2)]+[failed])
 result['uncovered']=b
 print('漏脚',len(b),[t[:2]for t in b[:12]],flush=True)
 save(folder/'bank.json',result)
if __name__=='__main__':
 dst=D/sys.argv[-1];dst.mkdir(exist_ok=True)
 _,m,s=load('array02','island')
 alignplants(s);dressing(s);treasure(s,m);test(s,'island',dst)