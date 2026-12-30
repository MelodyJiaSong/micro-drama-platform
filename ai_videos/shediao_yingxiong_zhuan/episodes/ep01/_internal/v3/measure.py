"""重开成片绑定的 .blend，实测表演和相机。起始坐标按主舞台的骨架根记录，非摄影机推测。"""
import bpy,math,hashlib,json,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
base=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
script=read(base/'timeline.json')
def pt(p):return [round(e,5)for e in p]
def job(pl):
 path=base/'sets'/pl;fp=path/(pl+'.blend');badge=path/'camera.json';db=read(path/'scene.json')
 assert sha(fp)==db['model']
 marker={'model':db['model'],'script':sha(Path(__file__)),'sequence':db['sequence']}
 if badge.is_file()and read(badge).get('binding')==marker:return
 bpy.ops.wm.open_mainfile(filepath=str(fp),load_ui=False)
 s=bpy.context.scene
 assert s.render.fps==24 and s.render.fps_base==1
 camera=s.camera;people={int(o.name[2:4]):o for o in s.objects if o.type=='EMPTY' and o.name.startswith('演员')and not o.parent}
 shots={}
 def pose(k):
  actor=people[k]
  b=next(y for y in actor.children if y.name.startswith('躯干'))
  h=next(y for y in b.children if y.name.startswith('头颈'))
  point=h.matrix_world@Vector((0,-.09,.026));w=world_to_camera_view(s,camera,point)
  fwd=actor.matrix_world.to_quaternion()@Vector((0,-1,0))
  return dict(xyz=pt(actor.matrix_world.translation),bearing=round(math.degrees(math.atan2(fwd.x,-fwd.y)),2),head=pt(point),project=pt(w),scale=pt(actor.matrix_world.to_scale()))
 for c in db['cuts']:
  q=script[c['n']-1];key=c['key'];assert q['key']==key
  out=[]
  for t in [0,.25,.5,.75,1]:
   f=c['start']+int(t*(c['end']-c['start']));s.frame_set(f)
   row=dict(frame=f,lens=round(camera.data.lens,4),dof=round(camera.data.dof.focus_distance,4),at=pt(camera.matrix_world.translation),rotation=pt(camera.matrix_world.to_quaternion()),actors={k:pose(int(k))for k in q['actors']})
   assert all(a['scale'][0]>.1 for a in row['actors'].values()),(pl,key,f)
   out.append(row)
  shots[key]=out
 badge.write_text(json.dumps(dict(binding=marker,shots=shots),ensure_ascii=False,indent=1),'utf8')
 print('MEASURE',pl,len(shots),flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]or read(base/'places.json'):job(pl)
