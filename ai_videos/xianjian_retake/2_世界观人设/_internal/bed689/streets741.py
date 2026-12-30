"""仅在后台内存中设置东向、南向通路勘景相机，核验门位和横街连续性。"""
import sys,json,hashlib,bpy
from pathlib import Path
from mathutils import Vector as V
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from setup_room import gpu
from evidence698 import sha,read
v,k=sys.argv[sys.argv.index('--')+1:]
assert k=='yuhang'
m=R/v;f=m/(k+'_689.blend')
doc=read(m/(k+'_daylight.json'))
assert doc['project']==sha(f)
assert doc['changes']['endpoints']==[[6.41,-39.471,0],[18.348,-16.03,0]]
d=m/'inspection/streets_yuhang'
d.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False)
s=bpy.context.scene
gpu(s);s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.cycles.samples=24;s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.045
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.render.image_settings.color_mode='RGB'
def shoot(key,view,eye,aim,lens=24,scale=None):
 pic=d/(key+'.jpg');rec=pic.with_suffix('.json')
 if rec.exists():
  old=read(rec)
  assert old['project']==doc['project']and old['program']==sha(Path(__file__))and old['image']==sha(pic)
  return
 data=bpy.data.cameras.new(key)
 o=bpy.data.objects.new(key,data)
 s.collection.objects.link(o)
 o.location=eye
 o.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
 data.lens=lens;data['meter']=s.objects['inn_front'].data['meter']
 s.render.resolution_x=1440;s.render.resolution_y=810
 if scale:
  data.type='ORTHO';data.ortho_scale=scale;data.clip_start=eye[2]-2.49
  o.rotation_euler=(0,0,0)
  s.render.resolution_x=1600;s.render.resolution_y=1800
 s.camera=o
 bpy.context.view_layer.update()
 s.render.filepath=str(pic)
 bpy.ops.render.render(write_still=True)
 rec.write_text(json.dumps(dict(label='街口勘景 · '+view,project=doc['project'],source=sha(m/(k+'_daylight.json')),image=sha(pic),eye=eye,aim=aim,lens=lens,scale=scale,program=sha(Path(__file__))),ensure_ascii=False,indent=2),'utf8')
 print('SAVED',key,flush=True)
shoot('both','北上南下，井东向南接横街',(6.79,-26.572,39),(6.79,-26.572,0),scale=28.57)
shoot('south','从井东经竹篱向南',(10.049,-21.931,1.654),(11.312,-27.849,1.386),24)
shoot('east','沿门前石路向东',(7.285,-15.893,1.648),(14.581,-16.051,1.35),25)
shoot('north','从横街朝北回客栈',(11.367,-40.116,1.68),(10.708,-35.161,1.737),22)

