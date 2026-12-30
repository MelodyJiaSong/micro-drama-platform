"""依据同版工程和部件挂接生成庭院剖视与西舍开闭对照。"""
from pathlib import Path
import sys,bpy,json,math,hashlib
from mathutils import Vector as V
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from setup_room import render
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
v,k,mode=sys.argv[sys.argv.index('--')+1:]
m=R/v;file=m/(k+'_689.blend')
bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
s=bpy.context.scene
bpy.context.view_layer.update()
parts=[]
def one(name):
 o=s.objects[name]
 return [round(c,5)for c in o.matrix_world.translation]
for tag,name,xy in [('门石','门石',[3.4,-12.879]),('井心','水面',[7.52,-20.731]),('井后桶','洗衣桶',[5.87,-20.061]),('提桶','汲水桶',[7.804,-20.041]),('东侧空盆','洗衣盆.002',[11.227,-17.426]),('东侧木桶','院东木桶',[12.688,-18.611]),('西舍南门轴','西舍 · 南扇',[-8.334,-18.962]),('西舍北门轴','西舍 · 北扇',[-8.334,-17.514])]:
 if '门轴'in tag and v!='m40':xy[0]=-8.389
 p=one(name);assert math.dist(p[:2],xy)<.002,(tag,p,xy)
 parts.append(dict(label=tag,object=name,origin=p))
for idx,x,y in [(86,6.12,-21.631),(87,9.10,-19.751)]:
 c=next(c for c in s.collection.children_recursive if c.name.startswith('事件'+str(idx)))
 assert len(c.objects)==28
 assert all(len(o.users_collection)==1 for o in c.objects)
 pot,=[o for o in c.objects if o.name.split('.')[0]=='洗衣盆']
 cloth,=[o for o in c.objects if o.name.split('.')[0]=='洗衣布']
 assert math.dist(one(pot.name)[:2],[x,y])<.002
 center=cloth.matrix_world@(sum((V(q) for q in cloth.bound_box),V())/8)
 assert math.dist(center.xy,[x,y])<.46
 parts.append(dict(label=c.name,object=pot.name,origin=one(pot.name),cloth=list(center),pieces=len(c.objects)))
markers=m/(k+'_court729.json')
report=dict(project=sha(file),parts=parts,program=sha(Path(__file__)),scope='站在院内朝客栈正门。S5/M001 的井和西舍来自实机，门槛及米制尺度为设计。衣盆属事件86、87，角色带盆时关掉对应集合。')
if markers.exists():assert json.loads(markers.read_bytes())==report
else:markers.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('MEASURED',parts,flush=True)
if mode=='render':
 d=m/'inspection/court_yuhang';d.mkdir(exist_ok=True,parents=True)
 def shot(key,eye,aim,lens,scale=None):
  f=d/(key+'.jpg');meta=f.with_suffix('.json')
  if meta.exists():
   receipt=json.loads(meta.read_bytes())
   assert receipt['image']==sha(f)and receipt['source']==sha(markers)
   return
  data=bpy.data.cameras.new('勘景'+key)
  o=bpy.data.objects.new('勘景'+key,data)
  s.collection.objects.link(o);o.location=eye
  o.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
  data.lens=lens;data['meter']=s.objects['inn_front'].data['meter']
  if scale:
   o.rotation_euler=(0,0,0);data.type='ORTHO';data.ortho_scale=scale;data.clip_start=eye[2]-2.8
  render(s,{key:dict(camera=o.name)},d,[key],1920 if scale else 1440,22)
  meta.write_text(json.dumps(dict(project=sha(file),source=sha(markers),program=sha(Path(__file__)),image=sha(f),eye=eye,aim=aim,lens=lens,scale=scale),indent=2),'utf8')
 shot('yard',(1.64,-19,26),(1.64,-19,0),40,28)
 shot('well',(7.27,-24.08,3.216),(7.388,-20.25,.44),28)
 shot('apron',(8.541,-16.694,1.694),(11.841,-18.035,.288),33)
 shot('cottage',(-2.66,-19.61,1.64),(-8.44,-18.238,1.88),25)
 for name in ('西舍 · 南扇','西舍 · 北扇'):
  ctrl=s.objects[name];ctrl.rotation_euler.z=ctrl['极限']
 shot('opened',(-4.56,-18.18,1.55),(-8.44,-18.238,1.338),28)
