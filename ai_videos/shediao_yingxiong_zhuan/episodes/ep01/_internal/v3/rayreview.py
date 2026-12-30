import bpy,sys,json,math,time,hashlib,os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as proj
from pathlib import Path
base=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
places=args or list(json.loads((base/'places.json').read_text(encoding='utf8')))
tl=json.loads((base/'timeline.json').read_text(encoding='utf8'))
def vec(p):return [round(float(u),4)for u in p]
def top(o):
 while o and o.parent:o=o.parent
 return o.name if o else ''
def audit(pl):
 root=base/'sets'/pl;model=root/(pl+'.blend');meta=json.loads((root/'scene.json').read_text('utf8'))
 assert meta['model']==hashlib.sha256(model.read_bytes()).hexdigest()
 bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False)
 s=bpy.context.scene;cam=s.camera
 cache={};stats={}
 for x in s.objects:
  if x.type=='EMPTY'and x.name.startswith('头颈'):
   y=top(x)
   if y.startswith('演员'):cache[y]=x
 def testhit(graph,pt):
  v=pt-cam.location
  hit,ax,n,i,obj,m=s.ray_cast(graph,cam.location,v.normalized(),distance=v.length+.1)
  return [top(obj),obj.name if obj else '',round((cam.location-ax).length,3)if obj else -1]
 for cut in meta['cuts']:
  r=tl[cut['n']-1];sid=r['sid'];e=Vector(r['eye']);a=Vector(r['at'])
  assert sid==cut['sid']
  rows=[]
  for u in (0,.25,.5,.75,1):
   f=round(cut['start']+u*(cut['end']-cut['start']));s.frame_set(f)
   graph=bpy.context.evaluated_depsgraph_get()
   raw=proj(s,cam,a)
   hit=testhit(graph,a)
   item=dict(f=f,look=vec(raw),atHit=hit,faces={})
   for k in r['actors']:
    name='演员%02d'%int(k);obj=cache[name]
    origin=obj.matrix_world@Vector((0,-.061,.073));forward=obj.matrix_world.to_3x3()@Vector((0,-1,0))
    uv=proj(s,cam,origin)
    los=None
    if -.1<=uv[0]<=1.1 and -.1<=uv[1]<=1.1 and uv[2]>.04:los=testhit(graph,origin)
    item['faces'][k]=dict(xyz=vec(origin),screen=vec(uv),cos=round(forward.normalized().dot((cam.location-origin).normalized()),3),hit=los,clear=bool(los and los[0]==name))
   rows.append(item)
  stats[sid]=rows
 lost=[sid for sid,g in stats.items()if not any(d['clear'] for p in g for d in p['faces'].values())]
 bad=[sid for sid,g in stats.items()if any(abs(p['look'][0]-.5)>.018 or abs(p['look'][1]-.5)>.018 or p['look'][2]<0 for p in g)]
 print(pl,'camera',bad,'no face',lost,flush=True)
 dest=root/'raycheck.json'
 dest.write_text(json.dumps(dict(model=meta['model'],camera=bad,lost=lost,shots=stats),ensure_ascii=False),'utf8')
for p in places:audit(p)
