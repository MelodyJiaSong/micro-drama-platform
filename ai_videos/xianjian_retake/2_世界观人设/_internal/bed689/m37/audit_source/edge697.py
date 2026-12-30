"""中客房。原447姿势逐件查距，另走桌子另一侧，经两把靠背椅和床柱。"""
from pathlib import Path
import sys,math,json,bpy
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from through import *
import body691 as man
from setup_room import render
from bpy_extras.object_utils import world_to_camera_view
def run(v,k,mode,*flags):
 d=work/v;src=d/(k+'_689.blend');h=d/'inspection'/('house_'+k)
 f=d/(k+'_middlepass.json')
 orig=json.loads(f.read_bytes())
 assert digest(src)==orig['project'] and not orig["contacts"]
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 bpy.context.view_layer.update()
 # Keep actual door, chair, bed and room triangles, including the stair-side window support.
 deps=bpy.context.evaluated_depsgraph_get()
 class Form:
  def __init__(self):self.pts=[];self.faces=[];self.names=[]
  def add(self,p,q,n):
   off=len(self.pts);self.pts.extend(p);self.faces.extend([(i+off,j+off,k+off)for i,j,k in q]);self.names.extend([n]*len(q))
  def commit(self):
   assert self.faces
   self.tree=BVHTree.FromPolygons(self.pts,self.faces,all_triangles=True)
   self.extent=[(min(pt[i]for pt in self.pts),max(pt[i]for pt in self.pts))for i in range(3)]
   self.pts=[];self.faces=[]
 env=Form()
 forms={name:Form()for name in ['south','east','post','table','door','plant','sill']}
 for o in s.objects:
  if o.type not in ('MESH','SURFACE','CURVE') or o.hide_render or o.hide_viewport:continue
  ob=o.evaluated_get(deps);mt=ob.matrix_world
  box=[mt@V(b)for b in ob.bound_box]
  if any(max(v[i]for v in box)<a or min(v[i]for v in box)>b for i,(a,b)in enumerate([(-2.016,4.44),(-2.40,5.45),(3.507,5.66)])):continue
  x,y,z=sum(box,V())/8;n=o.name.split('.')[0]
  tag=None
  if n in ['座面','座脚','凳枨','椅侧','椅棂','椅背']:tag='south'if x<2.32 else 'east'
  elif n in ['床柱','床屉包脚','帐榻','床屉']:tag='post'
  elif n in ['桌面','桌脚','横枨','耳枋','桌腿','枨木'] and .91<x<2.55 and 1.5<y<3.07:tag='table'
  elif n in ['扇挺','折门下板','折门纸','门边横梃','折门花棂','叶铰','门铜包角','门枋']and -1<x<1.55 and -.79<y<.28:tag='door'
  elif n in ['花架托板','斜托']and -.25<x<.91:tag='plant'
  elif n=='木门槛' and -1<x<1.3:tag='sill'
  mesh=ob.to_mesh()
  try:
   mesh.calc_loop_triangles()
   pts=[mt@u.co for u in mesh.vertices];triangles=[tuple(t.vertices)for t in mesh.loop_triangles]
   env.add(pts,triangles,o.name)
   if tag:forms[tag].add(pts,triangles,o.name)
  finally:ob.to_mesh_clear()
 env.commit()
 for tag,form in forms.items():form.commit();print(tag,len(form.names),form.extent,flush=True)
 best={};figures=[];tests=[];contacts=[];feet=[];region=[]
 def pose(stage,i,x,y,yaw,step):
  side=V((-sin(yaw),cos(yaw),0));forward=V((cos(yaw),sin(yaw),0));heights={};support=[]
  for sign in (-1,1):
   toe=sign*step*.117
   foot=V((x,y,3.881))+forward*toe+side*(.127*sign)
   samples=[]
   for j in range(25):
    angle=math.tau*(j%12)/12
    pt=foot+forward*((.049+.134*cos(angle))if j<12 else (.058+.144*cos(angle)) if j<24 else .049)+side*(.061*sin(angle) if j<12 else .065*sin(angle)if j<24 else 0)
    at,_,n,_=env.tree.ray_cast(pt,V((0,0,-1)),.48)
    assert n is not None,(stage,i,pt)
    samples.append(at.z)
   level=max(samples)+.0025;heights[sign]=(toe,level)
   support.append([round(min(samples),5),round(level,5),sum(level-a<.004 for a in samples),len(samples)])
  z=min(h[1]for h in heights.values())-.018
  pv,pf,parts,c=man.mannequin(x,y,z,yaw,0,step,footfalls={si:(t,lv-z)for si,(t,lv)in heights.items()})
  cross=BVHTree.FromPolygons(pv,pf).overlap(env.tree);idx=len(tests)
  if cross:contacts.append([stage,i,x,y,yaw,sorted({parts[t]+' × '+env.names[j]for t,j in cross})])
  tests.append([stage,i,len(pv),len(cross),x,y,z,yaw,step]);figures.append((pv,pf,c));feet.append(support)
  area={}
  for label,form in forms.items():
   limit=best[label]['distance']+.000002 if label in best else 5.
   dx=max(0,form.extent[0][0]-x,x-form.extent[0][1]);dy=max(0,form.extent[1][0]-y,y-form.extent[1][1])
   if math.hypot(dx,dy)>limit+.785:continue
   result=None
   for j,pt in enumerate(pv):
    hit,_,u,gap=form.tree.find_nearest(pt,limit)
    if hit is not None and gap<limit:
     result=(j,list(pt),list(hit),form.names[u]);limit=gap
   if result and (label not in best or limit<best[label]['distance']):
    j,pt,hit,scene=result;part=next(n for n,f0 in zip(parts,pf)if j in f0)
    best[label]=dict(row=idx,vertex=j,part=part,body=pt,actual=hit,object=scene,distance=limit)
  return idx
 for row in orig['measurements']:
  stage,i,l,hits,x,y,z,yaw,st=row
  idx=pose(stage,i,x,y,yaw,st)
  assert row[:6]==tests[idx][:6] and abs(tests[idx][6]-z)<.00001 and orig['feet'][idx]==feet[-1],(row,tests[idx],feet[-1])
 print('SAME ROUTE',len(tests),best,flush=True)
 # A second entrance route from an actual point after the sill, clockwise past the chairs.
 points=[(.355,.626),(.355,.563),(3.475,.563),(3.475,3.643),(2.458,3.689)]
 def arc(pt,a,b):
  N=math.ceil(abs(b-a)/.132)
  for i in range(1,N+1):pose('内侧转身',count(),*pt,a+(b-a)*i/N,0)
 def count():return len(tests)-len(orig['measurements'])
 yaw=pi/2
 for a,b in zip(points,points[1:]):
  t=math.atan2(b[1]-a[1],b[0]-a[0])
  if t-yaw>pi:t-=math.tau
  if yaw-t>pi:t+=math.tau
  arc(a,yaw,t)
  N=math.ceil(math.dist(a,b)/.054)
  for j in range(1,N+1):
   x,y=[m+(n-m)*j/N for m,n in zip(a,b)]
   pose('经双椅',count(),x,y,t,.70*math.sin(j*.379)if j<N else 0)
  yaw=t
 arc(b,yaw,yaw+math.tau)
 print('boundary',len(tests),len(contacts),contacts[:3],flush=True)
 # Each plate is a new camera on the same geometry. No room furniture is hidden.
 materials=[mat('试姿青衣','2F787A',.808),mat('试姿木胎','C69C72',.818),mat('试姿靴','191C1F',.674)]
 specs={'south':(3.51,0,0),'east':(3.485,.011,.035),'post':(3.084,.124,.009),'table':(4.751,.001,-.13),'door':(2.80,.0,-.12),'plant':(3.447,.0,.051),'sill':(1.638,.0,.0)}
 lights=[]
 for x,y in [(.355,-1.15),(2.16,2.19),(2.86,4.30)]:
  lamp=bpy.data.lights.new('测位漫反射','AREA');lamp.shape='DISK';lamp.size=2.1;lamp.energy=103;lamp.color=(1,.863,.705)
  ob=bpy.data.objects.new(lamp.name,lamp);ob.location=(x,y,5.99);s.collection.objects.link(ob);lights.append(ob)
 s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
 cams={};actors={};views={}
 def take(label,obj,eye,aim,lens,span,clip):
  datum=best[obj];idx=datum["row"];pv,pf,c=figures[idx]
  name='middle_edge'+label
  o=man.put(s,'二次踏勘 · '+label,pv,pf,c,materials);o.hide_render=True;actors[name]=o
  cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));s.collection.objects.link(cam)
  if span:cam.data.type='ORTHO';cam.data.ortho_scale=span
  cam.data.lens=lens;cam.location=eye;cam.data.clip_start=clip
  if span:cam.rotation_euler=(0,0,0)
  else:cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
  bpy.context.view_layer.update()
  pairs=[]
  for pt in [V(datum[n])for n in ['body','actual']]:pairs.append(list(world_to_camera_view(s,cam,pt)))
  cams[name]=dict(camera=cam.name)
  views[name]=dict(object=obj,row=idx,eye=list(eye),aim=list(aim),lens=lens,span=span,clip=clip,pairs=pairs)
 for label,(span,dx,dy) in specs.items():
  d0=best[label];mi=(V(d0['body'])+V(d0['actual']))/2
  nx=mi.x+dx;ny=mi.y+dy;cl=5.655 if label!='sill' else 3.991
  print(label,'MIN',d0['row'],d0['part'],d0['object'],round(d0['distance'],6),list(mi),flush=True)
  take(label,label,(nx,ny,9.34),(nx,ny,mi.z),33,span,9.34-cl)
 for label,at,lens in [('post',(.063,3.44,5.066),28),('south',(.42,1.11,4.741),24),('plant',(-1.827,-1.321,4.957),26),('door',(1.012,-1.703,4.86),21)]:
  d0=best[label];mi=(V(d0['body'])+V(d0['actual']))/2
  take(label+'side',label,at,mi,lens,0,.023)
 out=d/(k+'_middleedge.json')
 doc=dict(site=k,project=orig['project'],layout=orig['layout'],program=digest(Path(__file__)),source=digest(f),tests=tests,feet=feet,contacts=contacts,nearest=best,
  extents={k:f.extent for k,f in forms.items()},views=views,limits='测量替身顶点至家具三角面的间隙。俯视横切移除近端屋顶和靴底以上遮挡，斜视保留全部家具。近距照供复核关键点，无真实受力或连续演员证明。')
 if mode=='test':
  save(out,doc)
  if contacts:raise ValueError(contacts[:3])
  return
 prev=json.loads(out.read_bytes())
 assert prev['program']==doc['program'] and prev['source']==doc['source'] and prev['nearest']==doc['nearest'] and not contacts
 for key,o in actors.items():
  if (h/(key+'.jpg')).is_file():continue
  o.hide_render=False;render(s,cams,h,[key],1184,12);o.hide_render=True
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])

