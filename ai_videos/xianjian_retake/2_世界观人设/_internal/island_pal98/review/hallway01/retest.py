import bpy,sys,os,math,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
d=Path(sys.argv[-1]);s=bpy.context.scene
r={'hash':hashlib.file_digest(Path(bpy.data.filepath).open('rb'),'sha256').hexdigest()}
r['tree']=[]
def scan(c,depth=0,exclude=False):
 excluded=exclude or c.exclude or c.hide_viewport or c.collection.hide_viewport or c.collection.hide_render
 if '廊' in c.name or '演员' in c.name or '排' in c.name or '练' in c.name or excluded:
  r['tree'].append([depth,c.name,c.exclude,c.hide_viewport,c.collection.hide_viewport,c.collection.hide_render,excluded])
 for sub in c.children:scan(sub,depth+1,excluded)
scan(bpy.context.view_layer.layer_collection)
g=bpy.context.evaluated_depsgraph_get()
r['examples']=[]
for n in ('手持小匣','杖断段.001','胯部.002','金边长毯'):
 o=s.objects.get(n)
 if o:r['examples'].append([n,o.visible_get(),[c.name for c in o.users_collection],list(o.location),list(o.matrix_world.translation)])
r['base']=len(g.objects)
vs=[];fs=[];names=[]
for o in g.objects:
 if o.type!='MESH' or not o.original.visible_get() or o.hide_render or '替身' in str([m.name for m in o.material_slots]):continue
 q=o.matrix_world
 b=[q@Vector(v) for v in o.bound_box]
 if min(v.x for v in b)>2.9 or max(v.x for v in b)<-2.9 or min(v.y for v in b)>12 or max(v.y for v in b)<-.5 or min(v.z for v in b)>5.1 or max(v.z for v in b)<-.12:continue
 if o.name.startswith(('叶片 · 竹影','草叶','草穗')):continue
 t=o.data
 off=len(vs);vs.extend(q@v.co for v in t.vertices);fs.extend(tuple(off+j for j in f.vertices) for f in t.polygons);names.extend([o.name]*len(t.polygons))
r['n']=[len(vs),len(fs)]
bvh=BVHTree.FromPolygons(vs,fs)
def ray(p,v,maxlen=8):
 a,b,f,l=bvh.ray_cast(Vector(p),Vector(v),maxlen)
 return (round(l,5),names[f],list(a)) if f is not None else (maxlen,'',None)
r['motion']={}
for x in [-.415,0,.415]:
 floor=[];clearance=[];issues=[];seq=[]
 for j in range(599):
  y=round(-.5+j*.02,4)
  foot=ray((x,y,.35),(0,0,-1),1)
  if not foot[2]:issues.append([x,y,'无地']);continue
  h=round(foot[2][2],5)
  if not seq or seq[-1][1]!=foot[1]:seq.append([y,foot[1],h])
  floor.append(h)
  for off in [-.29,0,.29]:
   u=ray((x+off,y,h+.08),(0,0,1),6)
   clearance.append((round(u[0]+.08,5),u[1],y,off))
   if u[0]+.08<1.85:issues.append([y,x+off,u])
 r['motion'][str(x)]={'count':len(floor),'levels':[min(floor),max(floor)],'maxstep':round(max(abs(a-b) for a,b in zip(floor,floor[1:])),5),'minClearance':min(clearance),'conflicts':issues[:10],'surface':seq}
r['window']=[[y,side,ray((0,y,3.028),(side,0,0),4)[:2]] for y in [5.33,5.5,6.8,6.94,8.24,8.33] for side in [-1,1]]
r['rig']={}
for x in [-.10,0,.10]:
 a=[]
 for j in range(250):
  y=-.25+j*.046
  for f in range(0,360,15):a.append(ray((x,y,1.51),(math.cos(math.radians(f)),math.sin(math.radians(f)),0),2)[:2])
 r['rig'][str(x)]=[len(a),min(a)]
def on(c):
 c.exclude=False;c.hide_viewport=False;c.collection.hide_viewport=False
 for sub in c.children:on(sub)
on(bpy.context.view_layer.layer_collection)
bpy.context.view_layer.update()
r['actors']={}
for ob in s.objects:
 if ob.type!='MESH' or not any(c.name.startswith('hallway') for c in ob.users_collection):continue
 co=[ob.matrix_world@v.co for v in ob.data.vertices]
 if not co:continue
 key=ob.material_slots[0].name if ob.material_slots else 'unknown'
 r['actors'].setdefault(key,{})[ob.name]=[[round(f(x),5) for x in zip(*co)] for f in (min,max)]
r['locations']={}
for n in ('手持小匣','杖断段.001','胯部.002','金边长毯'):
 o=s.objects.get(n)
 if o:r['locations'][n]=list(o.matrix_world.translation)
(d/'retest.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf-8')
print('MEASURED',r['hash'],r['n'],r['locations'],list(r['actors']),flush=True)
