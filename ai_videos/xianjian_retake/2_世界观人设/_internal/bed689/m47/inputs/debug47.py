"""隔离 m47 保存前后的求值差异。仅在进程内复核隐藏件，随后退出。"""
import bpy,sys,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from revLight700 import fingerprint,sha
from finish729 import tag,root
m=R/'m47';f=m/'yuhang_689.blend'
expected='20227aac59b0e7a0905c1bde6caa98b8dba0bc5b171d5bbd952eb8d4b52ea9bb'
bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False)
s=bpy.context.scene;bpy.context.view_layer.update()
items=[o for o in s.objects if o.hide_viewport]
record=dict(project=sha(f),expected=expected,actual=fingerprint(s),hidden={o.name:[list(o.location),list(o.matrix_world.translation),o.hide_render]for o in items})
print('RELOAD',s.name,len(s.objects),record['actual'],len(items),list(record['hidden'].items())[:2],flush=True)
for o in items:
 if tag(o)in ('背阴苔缝','盆中水'):o.hide_viewport=False
bpy.context.view_layer.update()
record['shown']=fingerprint(s)
print('SHOWN',record['shown'],record['shown']==expected,flush=True)
for o in items:
 if tag(o)in ('背阴苔缝','盆中水'):o.hide_viewport=True
bpy.context.view_layer.update()
record['again']=fingerprint(s)
print('REPEAT',record['again'],record['again']==expected,flush=True)
(m/'diagnostic.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
# Diagnostic images are not part of the deliverable.
from setup_room import gpu
gpu(s);s.render.use_persistent_data=True
s.cycles.samples=13;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True
s.render.resolution_percentage=100;s.render.resolution_x=1184;s.render.resolution_y=666
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
out=m/'diagnostic';out.mkdir(exist_ok=True)
from mathutils import Vector as V
for key in ['inn_wash','inn_front','inn_reverse','inn_side','south','north','east','inn_wide','kitchen_front','hall_front','loft_front']:
 if key in s.objects:s.camera=s.objects[key]
 else:
  src=json.loads((R/'m46/inspection/streets_yuhang'/(key+'.json')).read_bytes())
  data=bpy.data.cameras.new(key);o=bpy.data.objects.new(key,data);s.collection.objects.link(o)
  o.location=src['eye'];o.rotation_euler=(V(src['aim'])-V(src['eye'])).to_track_quat('-Z','Y').to_euler()
  data.lens=src['lens'];s.camera=o
 s.render.filepath=str(out/(key+'.jpg'))
 bpy.ops.render.render(write_still=True);print('DIAGNOSTIC',key,flush=True)

