"""Static blocking: use the same explicit geometry for set contact checks and the inspection photographs.
Temporary mannequins only. Does not edit a saved project, perform dynamics or queue a video.
"""
from pathlib import Path
import math,sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from through import *
from setup_room import render
import roomlib, bpy
def mannequin(x,y,z,yaw,lean=0,swing=0,load=None,footfalls=None):
 # Neutral fitted cloth. Shoulder and elbow clearance includes sleeves. No actor likeness.
 loc=V((x,y,z));rot=Matrix.Rotation(yaw,3,'Z')
 verts=[];faces=[];parts=[];material=[]
 def fac(row,name,m):
  faces.append(row);parts.append(name);material.append(m)
 def mesh(name,m,sections,transform=lambda q:q,r=12):
  base=len(verts)
  for k,((a,b,c),rx,ry)in enumerate(sections):
   for i in range(r):
    angle=2*pi*i/r
    verts.append(loc+rot@transform(V((a+rx*cos(angle),b+ry*sin(angle),c))))
    if k:
     j=base+k*r+i;h=base+k*r+(i+1)%r;fac((j-r,h-r,h,j),name,m)
  fac(tuple(base+i for i in reversed(range(r))),name,m)
  fac(tuple(len(verts)-r+i for i in range(r)),name,m)
 def limb(name,m,a,b,r0,r1):
  axis=V(b)-V(a);spin=axis.to_track_quat('Z','Y')
  length=axis.length
  mesh(name,m,[((0,0,0),r0*.81,r0*.81),((0,0,.022),r0,r0),((0,0,length-.017),r1,r1),((0,0,length),r1*.79,r1*.79)],lambda q:V(a)+spin@q,10)
 def joint(name,m,c,a,b,h):
  mesh(name,m,[((c[0],c[1],c[2]+h*math.sin(t)),a*cos(t),b*cos(t))for t in (-1.5,-.93,-.42,.0,.42,.93,1.5)],r=10)
 # very slight weight shift in the turn
 v=lean*.592
 hip=V((-.052*lean,0,.914-.073*lean-.012*abs(swing)))
 trunk=Matrix.Rotation(v,3,'Y')
 def upper(q):return hip+trunk@V(q)
 mesh('上身',0,[((0,0,t),r,s)for t,r,s in [(-.055,.126,.174),(.071,.118,.155),(.132,.112,.149),(.296,.136,.178),(.439,.127,.189),(.519,.092,.201),(.564,.086,.101)]],upper,r=16)
 mesh('衣摆',0,[((0,0,t),r,s)for t,r,s in [(.652,.186,.219),(.851,.142,.191),(.986,.113,.171),(1.019,.116,.168)]],lambda q:q+V((-.037*lean,0,-.063*lean)),r=16)
 mesh('腰封',2,[((0,0,t),r,s)for t,r,s in [(.028,.127,.182),(.093,.124,.176)]],upper,r=16)
 limb('颈',1,upper((0,0,.51)),upper((.016,0,.653)),.061,.063)
 h=upper((.014,0,.720))
 joint('头部',1,h,.102,.086,.136)
 joint('鼻尖',1,h+trunk@V((.101,0,-.016)),.018,.023,.033)
 for side in (-1,1):
  k='右'if side==-1 else '左'
  toe=side*swing*.117
  base=V((toe,.127*side,0))
  knee=V((toe*.43+.038+.128*lean,.121*side,.495-.024*lean))
  if footfalls is not None:
   # The soles are rigid and planted at different heights. Keep both limb lengths fixed.
   step,lift=footfalls[side]
   base=V((step,.127*side,lift))
   thigh,shin=.448,.418
   ball=hip+V((0,.094*side,0));ankle=base+V((0,0,.075))
   axis=ankle-ball;dist=axis.length
   assert abs(thigh-shin)<dist<thigh+shin,dist
   mid=(thigh**2-shin**2+dist**2)/(2*dist)
   normal=V((-axis.z,0,axis.x)).normalized()
   knee=ball+axis.normalized()*mid+normal*math.sqrt(max(0,thigh**2-mid**2))
   assert abs((knee-ankle).length-shin)<.0001 and abs((ball-knee).length-thigh)<.0001
  limb(k+'大腿',0,hip+V((0,.094*side,0)),knee,.107,.075)
  limb(k+'小腿',2,base+V((0,0,.075)),knee,.058,.079)
  joint(k+'膝',0,knee,.076,.073,.081)
  mesh(k+'靴',2,[((.049,0,.0),.134,.061),((.058,0,.033),.14,.063),((.059,0,.066),.123,.058),((.018,0,.118),.069,.054)],lambda v:base+v)
  shoulder=upper((.004,side*.191,.468));joint(k+'肩',0,shoulder,.084,.084,.09)
  a=lean if side==-1 else 0
  elbow=shoulder+V((-.026+.184*a-toe*.463,.046*side,-.295+.051*a))
  wrist=elbow+V((.069+.134*a-toe*.55,-.018*side,-.247+.134*a))
  tip=wrist+V((.019+.082*a,-.034*side,-.158+.123*a))
  if load=='carry':
   elbow=shoulder+V((-.008,.051*side,-.285))
   wrist=elbow+V((.273,-.017*side,.027))
   tip=wrist+V((.115,-.058*side,.019))
  elif load=='book' and side==-1:
   elbow=shoulder+V((.254,-.126,-.118))
   wrist=elbow+V((.241,.126,-.012))
   tip=wrist+V((.136,0,-.033))
  elif load=='reach' and side==-1:
   elbow=shoulder+V((.197,-.012,-.245))
   wrist=elbow+V((.241,.012,-.043))
   tip=wrist+V((.129,0,-.051))
  joint(k+'肘',0,elbow,.072,.071,.078)
  limb(k+'上臂',0,shoulder,elbow,.084,.073)
  limb(k+'袍袖',0,elbow,wrist,.074,.091)
  limb(k+'手',1,wrist,tip,.043,.027)
 if load=='carry':
  level=hip.z+.468-.285+.027+.019+.034
  mesh('圆木盘',3,[((.393,0,level+h),r,r)for h,r in [(0,.199),(.038,.224),(.045,.221),(.046,.209),(.019,.194)]],r=36)
  mesh('白瓷小碗',4,[((.393,0,level+h),r,r)for h,r in [(.02,.048),(.035,.056),(.097,.104),(.106,.103),(.108,.096),(.038,.049)]],r=26)
 return verts,faces,parts,material
def put(scene,key,v,f,colors,materials):
 me=bpy.data.meshes.new(key);me.from_pydata(v,[],f);me.update()
 for m in materials:me.materials.append(m)
 for p,c in zip(me.polygons,colors):p.material_index=c;p.use_smooth=True
 ob=bpy.data.objects.new(key,me);scene.collection.objects.link(ob)
 return ob
def route():
 out=[]
 def add(stage,x,y,theta,lean=0,stride=0):out.append([stage,x,y,theta,lean,stride])
 way=[(1.52,-1.944),(1.52,-.024),(1.52,1.379),(2.741,1.993),(2.769,2.669),(3.439,3.119),(4.191,3.153),(4.514,3.421),(4.774,4.367),(4.909,4.429)]
 yaw=pi/2
 for i,(p,q) in enumerate(zip(way,way[1:])):
  d=math.dist(p,q)
  t=math.atan2(q[1]-p[1],q[0]-p[0]);n=math.ceil(d/.071)
  if abs(yaw-t)>.03:
   for j in range(9):add('转身',*p,yaw+(t-yaw)*j/8)
  for j in range(n):
   a=j/n;add('过门' if i==0 else '绕椅' if i<=5 else '走近床沿',p[0]+(q[0]-p[0])*a,p[1]+(q[1]-p[1])*a,t,0,.78*sin(j*.653))
  yaw=t
 for j in range(12):add('床边转身',*way[-1],yaw*(1-j/11))
 for j in range(13):add('弯身探手',*way[-1],0,j/12)
 for name,p in [('门内回身',(1.52,-.024)),('椅后回身',(2.872,2.224)),('床边回身',(4.781,4.381))]:
  for j in range(24):add(name,*p,j*pi/12)
 return out


def assess(ver,k,mode):
 out=work/ver; file=out/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene
 workfile=out/(k+'_blocking_sickbed.json')
 steps=route()
 if mode=='measure':
  tree,names=world(s)
  bad=[];counter={};summary=[];support=[];near={};total=0
  for i,(label,x,y,theta,lean,stride) in enumerate(steps):
   verts,faces,parts,colors=mannequin(x,y,0,theta,lean,stride)
   feet=[v for v in verts if v.z<.0001]
   floor=[]
   for v in feet:
    loc,n,idx,d=tree.ray_cast(v+V((0,0,.161)),V((0,0,-1)),.246)
    if idx is None:support.append([i,list(v),'无支撑'])
    else:floor.append(loc.z)
   h=max(floor)+.002 if floor else .0
   if floor and max(floor)-min(floor)>.078:support.append([i,'脚底落差',max(floor)-min(floor)])
   for v in verts:v.z+=h
   actor=BVHTree.FromPolygons(verts,faces)
   contacts=actor.overlap(tree)
   if contacts:bad.append([i,label,sorted(set(parts[a]+' × '+names[b] for a,b in contacts))])
   total+=len(verts);counter[label]=1+counter.get(label,0)
   # Track nearest actual non-ground surfaces, independent of intersection checks.
   for j,v in enumerate(verts[::13]):
    if v.z<.108:continue
    q,n,idx,d=tree.find_nearest(v,.192)
    if idx is not None and (label not in near or d<near[label][0]):near[label]=[round(d,5),i,names[idx],list(v)]
   summary.append([label,*[round(t,5)for t in (x,y,h,theta,lean,stride)]])
  print(k,'poses',len(steps),'vertex checks',total,'ground',len(support),support[:4],'contacts',len(bad),bad[:3],flush=True)
  print('near',[(a,x[:3])for a,x in near.items()],flush=True)
  values=dict(site=k,space='yuhang.sickbed',project=digest(file),layout=digest(out/(k+'_layout.json')),program=digest(Path(__file__)),poses=len(steps),standing=1.77,shoulder=.55,samples=total,intersections=bad,ground=support,by=counter,distances=near,trace=summary,limits='穿衣等身静态几何，多方向转身、伸手及不同走位的离散姿态。仅检查与布景相交和脚底落差，不证明动态步态、载重、精确抓握或表演效果。')
  save(workfile,values)
  if bad or support:raise ValueError('有阻挡或支撑异常')
 else:
  source=json.loads(workfile.read_bytes())
  assert source['project']==digest(file) and source['program']==digest(Path(__file__))
  assert not source['intersections'] and not source['ground']
  c=out/'inspection'/('house_'+k);c.mkdir(parents=True,exist_ok=True)
  poses=source['trace']
  def find(t,f):
   subset=[i for i,q in enumerate(poses)if q[0]==t];return subset[round((len(subset)-1)*f)]
  preview=dict(door=(find('过门',.52),(3.828,2.815,1.451),(1.52,-.951,1.014),33.8),
   turn=(find('椅后回身',.125),(.351,.337,1.799),(3.415,2.371,.924),29),
   reach=(find('弯身探手',1),(3.025,2.916,1.332),(5.377,4.554,.911),24.84))
  m=[mat('临时调度 · 青','2F6D71',.685),mat('临时调度 · 木','CCAF84',.68),mat('临时调度 · 墨','1E3038',.71)]
  cameras={};actors=[]
  for name,(index,eye,aim,lens) in preview.items():
   v,f,parts,colors=mannequin(*poses[index][1:])
   marker='sickbed_block'+name
   ob=put(s,marker,v,f,colors,m);actors.append(ob)
   camera=bpy.data.objects.new('阻挡检查_'+name,bpy.data.cameras.new('阻挡检查_'+name));s.collection.objects.link(camera)
   camera.data.lens=lens;camera.location=eye;camera.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
   cameras[marker]=dict(camera=camera.name)
  # Only one mannequin visible in each isolated view. Views are never used as image or video references.
  for marker in cameras:
   for ob in actors:ob.hide_render=ob.name!=marker
   render(s,cameras,c,[marker],1184,14)
if __name__=='__main__':assess(*sys.argv[sys.argv.index('--')+1:])

