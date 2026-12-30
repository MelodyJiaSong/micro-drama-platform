"""仅渲染勘景证据。每一机位与当前工程、相机绑定。"""
import bpy,sys,json,hashlib,time
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path[:0]=[str(R),str(Path.cwd())]
from setup_room import gpu
from tools.open_environment import set_inn_plan
from mathutils import Vector
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
v,k,*only=sys.argv[sys.argv.index('--')+1:]
m=R/v;file=m/(k+'_689.blend');ident=sha(file)
assert json.loads((m/(k+'_daylight.json')).read_bytes())['project']==ident
bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
s=bpy.context.scene
cards=json.loads((m/(k+'_layout.json')).read_bytes())
gpu(s);s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.cycles.samples=24;s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.045
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.render.image_settings.color_mode='RGB'
def frame(c,p):
 if c not in cards:return
 card=cards[c]
 views=json.loads((m/(k+'_'+(''if c=='bed'else c)+'views.json')).read_bytes())
 if p not in views:return
 key=c+'_'+p
 plan=p=='plan'
 if c in ('bed','store'):folder=k+('_store' if c=='store'else '');key=p
 else:folder=('plans_'if plan else 'house_')+k
 dest=m/'inspection'/folder;dest.mkdir(exist_ok=True,parents=True)
 pic=dest/(key+'.jpg');rec=dest/(key+'.receipt.json')
 cam=s.objects[views[p]['camera']];s.camera=cam
 if rec.exists():
  old=json.loads(rec.read_bytes())
  assert old['project']==ident and old['image']==sha(pic) and old['view']==views[p]
  return
 if pic.exists():raise ValueError('未绑定的旧图 '+str(pic))
 s.render.resolution_x=1440;s.render.resolution_y=810
 if plan:set_inn_plan(cam,c,s)
 bpy.context.view_layer.update()
 meter=cam.data['meter']
 if abs(meter-s.view_settings.exposure)>.001:s.update_tag();s.frame_set(s.frame_current)
 assert s.camera==cam and abs(meter-s.view_settings.exposure)<.001 and s.cycles.device=='GPU'
 print('CAMERA',cam.name,cam.data.type,meter,flush=True)
 s.render.filepath=str(pic)
 bpy.ops.render.render(write_still=True)
 rec.write_text(json.dumps(dict(project=ident,image=sha(pic),view=views[p],camera=cam.name,exposure=s.view_settings.exposure,projection=cam.data.type,device=s.cycles.device,eye=list(cam.matrix_world.translation),axis=list(cam.matrix_world.to_quaternion()@Vector((0,0,-1))),lens=cam.data.lens,samples=s.cycles.samples,program=sha(Path(__file__))),ensure_ascii=False,indent=2),'utf8')
 print('SAVED',c,p,flush=True)
order=['inn','lower','annex','loft','hall','kitchen','bed','store','sickbed','west','middle']
if only:
 for f in only:frame(*f.split('_',1))
else:
 for p in ['front','reverse','side','wide']:
  for c in order:frame(c,p)
 for c,p in [('inn','wash'),('hall','diagonal'),('loft','cut'),('sickbed','exit'),('bed','desk'),('store','foot')]:frame(c,p)
 for c in order:frame(c,'plan')
