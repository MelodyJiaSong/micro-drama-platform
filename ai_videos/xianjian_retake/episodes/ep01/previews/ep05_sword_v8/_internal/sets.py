from pathlib import Path
import json,hashlib,subprocess
w=Path(__file__).resolve().parent.relative_to(Path.cwd());out=w.parent;p=out.parent;e=p.parent
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
save=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
a=read(p/'ep05_arc_v7/audio_preview.json');items=a['items']
refs={x['name']:x['path'] for i in items for r in i['referencePacks'] for x in r['images']}
for num in [30,3]:
 f=next(e.parents[1].glob(f'2_*/background/yuhang/bg{num}_*/*.png'));refs[f.stem.split('_')[1]]=f.as_posix()
places=['十里坡山径']*8+['十里坡山神庙']*10+['余杭水岸']*2+['竹篱小巷']*2+['丁家堂屋']+['柜台与门']*2+['客栈回廊','密道开启']+['二楼中客房']*9
cast=['李逍遥','醉道士','白苗使者','王小虎','香兰','李大娘','蓝巾随从','青衣随从','赵灵儿 · LY45 全身三视图','LY45 · 正脸与侧脸','蜂巢']
actors='0 - 0 - 0 A 0 0 0 1 01 01 01 - 0 0 01 0 02 02 03 03 04 - 05 06 0 0 - 089 089 089 67 089 67 089'.split()
keys=[i['chapter']+'_'+i['shot'] for i in items]
import bpy, math
from mathutils import Vector
def block(name,xyz,dims,col=(.48,.42,.35,1),ball=False):
 if ball:bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=xyz)
 else:bpy.ops.mesh.primitive_cube_add(location=xyz)
 ob=bpy.context.object;ob.name=name;ob.dimensions=dims;ob.color=col;return ob
def render(cam,path,objs):
 sc.camera=cam;sc.render.filepath=str(path.resolve())
 for ob in objs:ob.hide_render=False
 bpy.ops.render.render(write_still=True)
 for ob in objs:ob.hide_render=True
def camera(name,eye,target,lens):
 bpy.ops.object.camera_add(location=eye);c=bpy.context.object;c.name=name;c.data.lens=lens;c.data.clip_start=.02
 c.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler();return c
for idx,place in enumerate(dict.fromkeys(places)):
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
 sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.color_type='OBJECT';sc.display.shading.show_cavity=True;sc.display.render_aa='FXAA'
 sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
 d=w/f'set{idx}';d.mkdir(exist_ok=True)
 block('地坪',(0,0,-.09),(14,12,.18))
 anchors=[]
 def fixed(name,pos,dims):
  anchors.append(name);block(name,pos,dims,(.28,.23,.19,1))
 if idx in (0,2):
  for l in range(10):
   x=(-1)**l*(2.2+.37*(l%3));y=l-4
   fixed(('坡石' if idx==0 else '岸桩')+str(l),(x,y,.28),(.65,.65,.56))
   if idx==0:block('树干',(x,y,2),(.34,.36,4))
  if idx==2:fixed('水岸木桥',(3,1,.11),(2,6,.22))
 else:
  for side in [-1,1]:
   fixed('门柱'+str(side),(side*1.1,2.5,1.6),(.22,.22,3.2))
   fixed('墙'+str(side),(side*2.8,2.5,1.5),(3.2,.15,3))
   for z in range(4):block('横木',(side*2.8,2.39,z*.65+.35),(3.2,.1,.085))
  fixed('门楣',(0,2.5,3.1),(8,.36,.28))
  if idx==1:
   fixed('庙檐',(0,2.45,3.6),(10,4,.4))
   for l in range(3):fixed('石阶'+str(l),(0,1.45+l*.33,.08*(l+1)),(4,.33,.16*(l+1)))
  if idx in [7,8]:
   fixed('床榻',(2.8,1,.34),(2,2,.68));fixed('地板暗门',(-1,-1,.02),(1.1,1.1,.04))
  if idx==6 or idx==3:fixed('栏杆',(-2,0,.88),(.15,6,.16))
  if idx in (4,5,8):fixed('木桌',(-2.4,1,.4),(1.6,.9,.8))
 geo=sha if False else hashlib.sha256(str([(o.name,tuple(o.location),tuple(o.dimensions)) for o in sc.objects]).encode()).hexdigest()
 wide=camera('overview',(5,-9,6),(0,.5,1),25);render(wide,d/'wide.png',[])
 rows=[];prev='空景';art={}
 for j,site in enumerate(places):
  if site!=place:continue
  n=j+1;key=keys[j];objs=[];contacts={};points=[]
  def mark(name,pos,size,color):
   objs.append(block(name,pos,size,color,True))
  for code in actors[j]:
   if code in '-9A':continue
   name=cast[int(code)].split(' ·')[0];x,y={'0':(-.66,-.45),'1':(.86,1.04),'6':(-.46,2),'7':(.56,2),'8':(.64,-.8)}.get(code,(.7,.32))
   if n in [27,28]:x,y=-1,-1
   if n==34 and code=='0':x,y=-.2,.1
   h=1.25 if code=='3' else 1.72
   if n in (7,27,28,30,31,32,36):h=1.04
   color=(.12,.4,.8,1) if code=='0' else (.86,.48,.16,1) if code!='8' else (.19,.72,.5,1)
   mark(name,(x,y,(h-.29)/2),(.47,.32,h-.29),color);mark(name+'头',(x,y,h-.145),(.25,.26,.29),color)
   contacts[name]='地面' if idx in (0,1,2,3) else '木地板';points.append((x,y,h*.65))
  if not points:
   target={2:(0,0,.43),4:(0,.3,1.48),6:(0,0,.17),14:(0,.5,2.32),24:(1.24,2.24,1.1),29:(.6,-.8,.34)}[n]
   for l in ([-1,0,1] if n==4 else [0]):
    mark(items[j]['title'],(target[0]+l*.7,*target[1:]),{14:(.08,.05,1.5),29:(1,.7,.68),24:(.72,.12,.12),2:(.12,.05,.05)}.get(n,(.36,.28,.26)),(.9,.63,.16,1))
  else:target=tuple(sum(v)/len(v) for v in zip(*points))
  dist=1.1 if n==2 else 2 if n in (6,24,29) else 6 if n in (1,9,18) else 3.65
  eye=(target[0]+(n%5-2)*.53,target[1]-dist,target[2]+(.74 if n!=14 else -1.45))
  lens=32+n%4*2;cam=camera(key,eye,target,lens)
  bg=d/(key+'_bg.png');im=d/(key+'.png');render(cam,bg,[]);render(cam,im,objs)
  state=items[j]['detail']
  rows.append(dict(index=n,shot=key,camera=key,eye=eye,target=target,lens=lens,fixed=geo,enter=prev,view=state,exit=state,event=state,contacts=contacts,imageSha256=sha(im),backgroundSha256=sha(bg)))
  prev=state;art[key]=dict(path=refs[place],sha256=sha(refs[place]),tag='@图片1')
 sc.camera=wide;bpy.ops.wm.save_as_mainfile(filepath=str((d/'set.blend').resolve()))
 save(d/'appearance.json',art)
 save(d/'camera.json',dict(geometry=geo,anchors=anchors,shots=rows,layoutSha256=sha(d/'set.blend'),appearanceSha256=sha(d/'appearance.json'),wide=dict(camera='overview',path=(d/'wide.png').as_posix(),sha256=sha(d/'wide.png'))))

