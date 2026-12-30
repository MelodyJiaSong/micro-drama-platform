"""从已保存的场景重新提取实物表面，每条边逐点验证落脚、阶差、肩和头部净空。"""
import bpy,math,sys,json,hashlib,collections
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
w=Path(__file__).parent;sys.path.insert(0,str(w))
from moonlib696 import digest,save
def rd(f):return json.loads(f.read_bytes())
def verify(v,k):
 p=w/v;cfg=p/(k+'.blend');layout=p/(k+'_map.json');sfile=p/(k+'_site.json');study=p/'study';chart=study/(k+'_chart.json')
 chartdata=rd(chart);site=rd(sfile);spec=rd(layout)
 assert site['project']==digest(cfg) and site['layout']==digest(layout)
 bpy.ops.wm.open_mainfile(filepath=str(cfg))
 s=bpy.context.scene;assert s.name==k
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 bodies=[[],[],[]];floors=[[],[],[]];frames=[[],[],[]]
 for o in s.objects:
  if o.type not in ('MESH','CURVE') or o.hide_render:continue
  tag=o.get('part','').split('.')[-1]
  if o.name.startswith(('叶丛','山花','林叶','浮叶','莲瓣','青芒','荷叶','落叶')):continue
  base=o.get('support')or tag in ('ground','floor','carpet','rug','steps')
  if not (o.get('circulation') or tag in ['tree','bridge','bush'] or base):continue
  pts=[o.matrix_world@V(a)for a in o.bound_box]
  if min(x.z for x in pts)>4.25 or max(x.z for x in pts)<-.166:continue
  obs=o.evaluated_get(deps);m=obs.to_mesh();m.calc_loop_triangles()
  d=floors if base else bodies
  def add(z):
   verts,faces,names=z;b=len(verts);verts.extend(tuple(obs.matrix_world@q.co)for q in m.vertices)
   faces.extend(tuple(j+b for j in t.vertices)for t in m.loop_triangles)
   names.extend([o.name]*len(m.loop_triangles))
  add(d)
  if tag in ('doors','walls'):add(frames)
  obs.to_mesh_clear()
 def tree(row):
  verts,faces,names=row;print('BUILD',len(verts),len(faces),flush=True)
  bvh=BVHTree.FromPolygons(verts,faces,all_triangles=True)
  row[0:2]=[[],[]]
  return bvh,names
 stage,labels=tree(bodies);ground,tiles=tree(floors);trim,rails=tree(frames)
 def support(x,y):
  a,_,u,_=ground.ray_cast(V((x,y,.361)),V((0,0,-1)),.571)
  return (-1,None) if a is None else (a.z,tiles[u])
 door={}
 for label,link in site['links'].items():
  x,y,z=link['origin'];origin=V((x,y,1.323))
  hits=[trim.ray_cast(origin,V(q),6)for q in [(1,0,0),(-1,0,0),(0,0,1)]]
  gap=[round(hit[-1],5) if hit[-1]is not None else None for hit in hits]
  width=sum(gap[:2]);height=gap[2]+1.323-support(x,y)[0]
  door[label]=dict(centre=link['origin'],width=round(width,5),height=round(height,5),frames=[rails[q[2]]for q in hits])
  print(label,door[label],flush=True)
 results={};issues=[]
 def fail(label,position,why):
  if len(issues)<1046:issues.append([label,position,why])
 for key,chart0 in chartdata.items():
  g=w/'game'/('walkable_'+key+('_single'if key=='shuiyue'else'')+'.json');assert digest(g)==chart0['source'] and chart0['project']==site['project']
  grid=rd(g);d={tuple(pt):V(xy[:2])for pt,xy in chart0['positions']};pos=set(map(tuple,grid['seen']))
  if key=='stonegate':pos={a for a in pos if 6<=a[1]<=25 and 63<=a[0]<=83}
  assert pos==set(d)
  close=9.99;near=None;step=0;walks=[];count=0;maxz=-1;minz=1;steps=0
  zmap={}
  for a in sorted(d):
   x,y=d[a];z,tile=support(x,y)
   zmap[a]=z;maxz=max(maxz,z);minz=min(minz,z);steps+=int((tile or '').startswith('水阶'))
   if not tile or not -.061<z<.242:fail(a,[x,y,z],'没有可靠站面')
  for a in sorted(d):
   for q in [(1,0),(0,1)]:
    b=a[0]+q[0],a[1]+q[1]
    if b not in d:continue
    length=(d[b]-d[a]).length;N=max(2,math.ceil(length/.041))
    start=zmap[a];low=2.0;rise=0
    for j in range(N+1):
     x,y=d[a].lerp(d[b],j/N);height,tile=support(x,y)
     if not tile or not -.061<height<.244:fail([a,b],[x,y,height],'中途未落地')
     riser=abs(height-start);step=max(step,riser);rise=max(rise,riser)
     if riser>.126:fail([a,b],[x,y,height],['阶差',start,tile,round(riser,4)])
     start=height;count+=1
     # A chain of 15 overlapping vertical collision spheres. At its narrowest
     # plane the profile still encloses a 0.205m radius over the standing body.
     for index in range(15):
      hz=height+.112+index*.1185
      hit,_,idx,dist=stage.find_nearest(V((x,y,hz)),.495)
      if hit is None:continue
      req=.214 if index>0 else .191
      if dist<req:
       fail([a,b],[x,y,height],[labels[idx],list(hit),round(dist,4),hz])
      low=min(low,dist)
      if dist<close:close=dist;near=[a,b,j,labels[idx],list(hit)]
    walks.append([list(a),list(b),N+1,round(length,6),round(low,5),round(rise,5)])
  assert len(walks)==chart0['segments']
  results[key]=dict(map=grid['map'],source=digest(g),stations=len(d),steps=steps,height=[minz,maxz],blocked=len(grid['blocked']),edges=len(walks),samples=count,nearest=near,clearance=round(close,5),rise=round(step,5),walks=walks)
  print('WALK',key,len(d),len(walks),count,steps,round(close,4),round(step,5),len(issues),issues[:2],flush=True)
 # Full entrance transition: three source cells load two exterior entrance cells.
 starts=dict((tuple(pos),V(at[:2]))for pos,at in chartdata['shuiyue']['positions'])
 outs=dict((tuple(pos),V(at[:2]))for pos,at in chartdata['stonegate']['positions'])
 bridges=[]
 for first in [(110,79),(111,79),(112,79)]:
  for last in [(71,6),(72,6)]:
   gap=.81;stations=0
   for i in range(47):
    x,y=starts[first].lerp(outs[last],i/46);z,t=support(x,y)
    if not t:fail('入口',[x,y],'未落地')
    for step in range(15):
     pt,_,idx,dist=stage.find_nearest(V((x,y,z+.112+.1185*step)),.81)
     if pt is not None:gap=min(gap,dist)
    stations+=1
   if gap<.214:fail('入口',[first,last],gap)
   bridges.append([first,last,stations,round(gap,6)])
 cameras={}
 for card,setting in spec.items():
  for n,t in setting['views'].items():
   o=s.objects[t['camera']];v=V(t['target'])-V(t['eye'])
   assert (V(t['eye'])-o.location).length<1.e-5 and abs(o.data.lens-t['lens'])<.0001
   assert (o.matrix_world.to_3x3()@V((0,0,-1))).dot(v.normalized())>.99999
   cameras[t['camera']]=[list(o.location),round(o.data.lens,3),round(o.data.clip_start,6)]
 for room,items in site['anchors'].items():
  for key,value in items.items():
   o=s.objects[value[0]]
   assert (o.location-V(value[1:])).length<.00002 and o['anchor']==key
 print('END',k,'issues',len(issues),issues[:4],flush=True)
 save(study/(k+'_proof.json'),dict(instance=k,project=digest(cfg),layout=digest(layout),site=digest(sfile),chart=digest(chart),portals=door,cameras=cameras,anchors=site['anchors'],bridges=bridges,game=results,failures=issues))
if __name__=='__main__':
 v,*items=sys.argv[sys.argv.index('--')+1:]
 for i in items:verify(v,i)

