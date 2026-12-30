"""精调接触。只修改第一集预演副本；保存前后模型指纹，原始可编辑版本另存。"""
import os,sys,math,json,hashlib
import bpy
from pathlib import Path
from math import sin,cos,pi,radians,atan2
from mathutils import Vector as V, Euler,Quaternion
base=Path(__file__).resolve().parent
def js(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=1),'utf8')
def mix(a,b,t):return V(a)*(1-t)+V(b)*t
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def child(o,n):return next(x for x in o.children if x.name.startswith(n))
def local(o,x=(0,0,0)):return o.matrix_world@V(x)
def actor(o):
 while o.parent:o=o.parent
 return int(o.name[2:4])if o.name.startswith('演员')else 0
def limb(b,j):
 a=sorted([item for item in b.children if item.name.startswith('肩')and item.type=='EMPTY'],key=lambda x:-x.location.x)[j]
 v=child(a,'肘');w=child(v,'掌根')
 return a,v,w
def find(name,k=None,kind='EMPTY'):
 return [o for o in objmap[name] if (kind is None or o.type==kind) and (k==None or actor(o)==k)and o.scale.x>.1]
def rot(o,q):
 if o in angles:ang=q.to_euler('XYZ',angles[o])
 else:ang=q.to_euler('XYZ',o.rotation_euler)
 angles[o]=ang.copy();o.rotation_euler=ang
 o.keyframe_insert('rotation_euler',frame=f)
def pos(o,q):o.location=V(q);o.keyframe_insert('location',frame=f)
def scl(o,q):o.scale=(q,q,q);o.keyframe_insert('scale',frame=f)
def detached(o):
 o.parent=None;o.matrix_parent_inverse.identity()
def reach(k,j,g,d=None,clock=0,openhand=None,roll=0):
 b=fig[k];u,v,w=rig[k,j];a=u.location;bm=b.matrix_world
 start=local(u)
 scale=bm.to_scale().x
 glove=child(w,'握持位');palm=child(w,'指掌')
 if openhand is not None:
  palm.scale=(.83,.84,.81) if openhand else (.00001,)*3;palm.keyframe_insert('scale',frame=f);scl(glove,.00001 if openhand else 1)
 grip=glove.scale.x>.1
 goal=V(g)
 if d is None:d=(goal-start).normalized()+V((0,0,-.32))
 axis=V(d).normalized()
 wristQ=V((0,0,-1)).rotation_difference(axis)@Quaternion((0,0,1),radians(clock))
 end=goal-wristQ@V((0,0,-.065)if grip else (0,-.009,-.109))*scale
 p=bm.inverted()@end
 vec=p-a;dist=min(.6035,max(.063,vec.length));co=vec.normalized()
 hint=V(((1-2*j)*(.69+roll),.24,-1.08));out=(hint-co*hint.dot(co)).normalized()
 projection=(dist**2+.305**2-.30**2)/(2*dist)
 mid=a+co*projection+out*math.sqrt(max(.0001,.305**2-projection**2));point=a+co*dist
 nz=V((0,0,-1));up=nz.rotation_difference(mid-a);fore=nz.rotation_difference(point-mid)
 rot(u,up);rot(v,up.inverted()@fore);rot(w,fore.inverted()@bm.to_quaternion().inverted()@wristQ)
 gap=(vec.length-dist)*scale
 return goal-co*0 if gap<=.0001 else goal-bm.to_quaternion()@co*gap
def equip(o,g,d,off=.231):
 axis=V(d).normalized();pos(o,V(g)-off*axis);rot(o,V((0,0,1)).rotation_difference(axis))
def handctl(k,j):
 return rig[k,j][2]
def prep_interior(id):
 if id in ('c24','c26'):
  keys=(2,3)if id=='c24'else (2,5)
  for k in keys:
   a=find('绿鞘短剑',k)[0];stuff[k]=a;detached(a)
 if id=='c19':
  obj=find('匕首',7)[0];stuff['tip']=obj;detached(obj)
 if id=='f20':
  # Track the rim of the actual rotating bowl rather than its predicted arc.
  stuff['bowl']=next(o for o in s.objects if not o.parent and o.scale.x>.1 and (o.location-V((-.1,.043,.729))).length<.002 and o.animation_data)
def interior(id):
 if id=='c24':
  # Exchange the two distinct scabbards on opposite sides of the table. Each pair of wrists meets before it separates.
  send=ease((t-.24)/.324);take=ease((t-.647)/.299)
  for k,j,other,start,goal,end,d in [
   (2,1,3,(-2.318,.794,.994),(-2.017,.786,1.091),(-1.756,.805,.922),(.093,.036,.991)),
   (3,1,2,(-1.626,.951,.981),(-2.023,.968,1.054),(-2.379,.982,.967),(-.164,.062,.979))]:
   sign=1 if k==2 else -1
   g=mix(start,goal,send)+take*(V(end)-V(goal));g.z+=.036*sin(pi*send)+.027*sin(pi*take)
   axis=mix((sign*.64,-.04,.77),d,ease((t-.13)/.37))
   axis=(axis+take*V((-.58*sign,.041,-.108))).normalized()
   primary=V(g)-V((.02*sign,.004,-.014));secondary=g+V((.02*sign,.004,-.097))
   drop=ease((t-.62)/.228);accept=ease((t-.317)/.284)
   first=reach(k,j,mix(primary,(-2.28 if k==2 else -1.63,.778,.866),drop),(sign*.46,.27,-.64),31*sign,drop>.4)
   second=reach(other,0,mix((-1.671 if k==2 else -2.33,.922,.857),secondary,accept),(-sign*.54,.32,-.57),-44*sign,accept<.65)
   equip(stuff[k],g,axis)
 if id=='c26':
  scl(stuff[5],.00001)
  g=V((-.213-.024*sin(pi*t),.065,.957+.081*ease(t*2.14)))
  a=reach(2,0,g,(-.61,.23,-.21),23,False)
  equip(stuff[2],a,(.92,-.11,.39))
  reach(5,1,a+V((-.189,.036,-.071+.045*ease((t-.55)*3.51))),(.71,-.33,-.24),21,True)
 if id=='c13':
  q=ease((t-.148)*3.38)
  a=reach(6,1,(-2.037,1.817,.976+.01*sin(t*5)),(-.56,-.79,.04),-73,True)
  point=a+V((.065,.058,.042+.144*(1-q)+.004*sin(20*t)))
  reach(7,0,point,(.115,-.749,-.386),45,True)
 if id=='c19':
  touch=ease(t*6)*(1-ease((t-.735)*5))
  scraping=sin(t*36.7)*.019*touch
  g=V((-2.135+.093*t+scraping,1.748+.006*sin(4*t),.877+.081*(1-touch)))
  axis=V((.176,-.111,-.978)).normalized()
  center=g-axis*.228
  grip=reach(7,1,center,(.035,-.75,-.27),26,False)
  equip(stuff['tip'],grip,axis,off=0.)
  reach(7,0,(-1.919-.021*ease((t-.602)*3.1),1.767-.091*ease((t-.61)*3.),.909),(.061,-.97,-.225),-24,False)
 if id=='f20':
  bowl=stuff['bowl']
  spin=ease((t-.269)*2.34);release=ease((t-.748)*4.51)
  side=local(bowl,(0,.022,.057))+V((-.094-.048*sin(pi*spin),0,.016))
  # open the fingers away from the outer wall at the cut, then let the two bowls tell the rest
  reach(6,0,mix(side,(-.476,.135,1.061),release),(.79,-.38,-.17),35+95*spin,True)
change='c13 c19 c24 c26 f20'.split()
def prep_extra(id,fr,to):pass
def more(id,fr,to):pass
def run(pl):
 global objmap,fig,s,rig,f,t,stuff,angles
 root=base/'sets'/pl;src=root/'beforeH' if (root/'beforeH/scene.json').exists() else root
 model=src/(pl+'.blend');meta=js(src/'scene.json');assert meta['model']==sha(model)
 dest=root/'takeH';dest.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene
 fig={int(o.name[2:4]):child(o,'躯干')for o in s.objects if o.name.startswith('演员')and o.type=='EMPTY'and not o.parent}
 rig={(k,j):limb(b,j)for k,b in fig.items()for j in (0,1)}
 objmap={}
 for ob in s.objects:objmap.setdefault(ob.name.split('.')[0],[]).append(ob)
 done=[]
 for q in meta['cuts']:
  id=q['sid']
  if id not in change:continue
  fr=q['start'];to=q['end'];stuff={};angles={}
  s.frame_set(fr)
  prep_interior(id)
  prep_extra(id,fr,to)
  for f in range(fr,to+1):
   t=(f-fr)/(to-fr)
   s.frame_set(f);interior(id);more(id,fr,to)
  done.append(id)
  print(pl,id,'contact',flush=True)
 if not done:raise ValueError(pl)
 for tr in bpy.data.actions:
  for lay in tr.layers:
   for st in lay.strips:
    if not hasattr(st,'channelbags'):continue
    for cb in st.channelbags:
     for fc in cb.fcurves:
      for p in fc.keyframe_points:p.interpolation='LINEAR'
 s.frame_set(1);s['take_H']=' '.join(done);s['cut_revision']='EP01.3c.6'
 fp=dest/(pl+'.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(fp),compress=True)
 meta['contactPass']={'from':meta['model'],'patch':sha(Path(__file__)),'shots':done}
 meta['model']=sha(fp)
 write(dest/'scene.json',meta)
 print('NEW',pl,meta['model'],flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]:run(pl)
