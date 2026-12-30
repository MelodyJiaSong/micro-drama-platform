import bpy,json,sys,math,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).parent
stage=root/'新稿';actual='actual' in sys.argv
path=root.parents[2]/'bg89.blend' if actual else stage/'bg89.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
cams={o.name[0]:o for o in s.objects if o.type=='CAMERA'}
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
sv=(sun.matrix_world.to_quaternion()@Vector((0,0,1))).normalized()
def coords(p):return [round(x,4)for x in p]
def ray(a,d,l=1600):
 hit,p,n,idx,o,m=s.ray_cast(dg,Vector(a),Vector(d),distance=l)
 return (o.name,coords(p))if hit else ('',None)
def aim(p,t):
 d=Vector(t)-Vector(p)
 return ray(p,d.normalized(),d.length-.04)
def screen(k,t):return coords(world_to_camera_view(s,cams[k],Vector(t)))
def cast(k,t):
 c=cams[k];v=screen(k,t);return [v,aim(c.location,t)[0]]
probe={'sun':coords(sv),'framing':{},'sight':{},'shadow':[],'routes':{},'space':{},'camera':{k:[c.name,coords(c.location),coords(c.rotation_euler),c.data.lens]for k,c in cams.items()}}
for k,pts in [('A',[(-1.58,.43),(1.58,.43),(-3.6,2.94),(-2.3,4),(4.23,2.55)]),('B',[(-1.58,.43),(1.58,.43)]),('C',[(-1.58,.43),(1.58,.43)]),('D',[(-5.95,1.54)]),('F',[(-4.38,5.79)]),('G',[(4.23,2.55)]),('H',[(6,.28)])]:
 probe['framing'][k]=[[cast(k,(x,y,z))for z in ([.62,1.68] if x==4.23 else [.11,1.83])]for x,y in pts]
for t in [(-10.44,.43,1.6),(-8,5.95,1.6),(-4.38,5.79,1.6),(-3.8,4.23,1.6)]:probe['sight'][str(t)]=aim((0,0,1.62),t)
for z in [.51,.75,1.16,1.48,1.8]:
 a=(-5.95,1.54,z)
 lit=ray(a,sv,2000);target=ray(a,-sv,10)
 probe['shadow'].append([z,lit,target,cast('D',target[1])if target[1]else None])
for name,pts in {'崖后回场':[(-10.44,.43),(-10.44,5.77),(-8.87,6.09),(-4.38,5.84),(-3.8,4.23),(0,0)],'逼近石壁':[(0,0),(-4.32,.04),(-5.95,1.54)],'迎日下山':[(-5.95,1.54),(-4,2.48),(-.75,.14),(5.81,.34),(10,.84)],'临谷':[(0,0),(.28,7.96)]}.items():
 fail={};zs=[];length=0
 for a,b in zip(pts,pts[1:]):
  A=Vector(a);B=Vector(b);length+=(B-A).length
  for j in range(1+math.ceil((B-A).length/.15)):
   v=A.lerp(B,j/math.ceil((B-A).length/.15))
   for ox,oy in [(0,0),(.25,0),(-.25,0),(0,.25),(0,-.25)]:
    x=v.x+ox;y=v.y+oy
    z=ray((x,y,3.12),(0,0,-1),8)
    if not z[0].startswith(('岩坪','风草','碎屑')):fail[z[0]]=[round(x,2),round(y,2)]
    elif not ox and not oy:zs.append(z[1][-1])
 probe['routes'][name]={'points':pts,'metres':round(length,2),'obstacles':fail,'height':[min(zs),max(zs)]}
counts={};zz=[]
for x in range(-15,16):
 for y in range(-15,16):
  tag,pt=ray((x/5,y/5,2.7),(0,0,-1),4)
  counts[tag]=counts.get(tag,0)+1
  if pt:zz.append(pt[-1])
probe['space']=[counts,min(zz),max(zz)]
probe['drop']=[ray((0,y,2),(0,0,-1),165) for y in (8.1,9.8,12.1,18)]
probe['hash']=hashlib.sha256(path.read_bytes()).hexdigest()
probe['output']=bpy.path.abspath(s.render.filepath)
(root/('实测.json'if actual else '试测.json')).write_text(json.dumps(probe,ensure_ascii=False,indent=2),encoding='utf8')
print('check ok')
