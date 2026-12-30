"""把之前被隔扇挡住的总览副机调回室内，保留旧的总览和正机位数据。"""
from pathlib import Path
import json,sys,hashlib,os,bpy
from mathutils import Vector
V=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):return json.loads(p.read_text('utf8'))
def wr(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
def shoot(pl,poses):
 p=V/'sets'/pl/'tailor'/'spatial';d=V/'qc/compares'/pl/'wides';d.mkdir(exist_ok=True,parents=True)
 meta=rd(p/'scene.json');fp=p/(pl+'.blend')
 assert sha(fp)==meta['model']and meta['model']==rd(p/'camera.json')['binding']['model']
 bpy.ops.wm.open_mainfile(filepath=str(fp),load_ui=False)
 s=bpy.context.scene
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 assert any(x.type=='OPTIX'for x in prefs.devices)
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 anchors=set(meta['anchors'])
 for ob in s.objects:
  if ob.type in ('MESH','CURVE','FONT'):ob.hide_render=ob.name not in anchors
  if ob.type=='LIGHT'and ob.parent:ob.hide_render=True
 s.render.engine='CYCLES';s.cycles.device='GPU'
 s.cycles.samples=24;s.render.resolution_percentage=100
 s.render.resolution_x=3200;s.render.resolution_y=1800
 s.render.image_settings.quality=97;s.render.image_settings.file_format='JPEG'
 s.render.use_persistent_data=True
 assert s.cycles.use_denoising and not s.render.use_motion_blur
 for name,loc,aim,mm,sid in poses:
  if (d/(name+'.json')).is_file():continue
  frame=next(t for t in meta['cuts']if t['sid']==sid);f=(frame['start']+frame['end'])//2
  s.frame_set(f);cam=bpy.data.cameras.new('广角总览');q=bpy.data.objects.new(name,cam);s.collection.objects.link(q);s.camera=q;cam.sensor_width=36.;cam.lens=mm
  q.location=loc;q.rotation_euler=(Vector(aim)-q.location).to_track_quat('-Z','Y').to_euler()
  cam.dof.use_dof=False;bpy.context.view_layer.update()
  t=d/(name+'.jpg');s.render.filepath=str(t)
  bpy.ops.render.render(write_still=True)
  key=dict(model=meta['model'],eye=list(loc),at=list(aim),mm=mm,mode='atlas',size=3200,spp=24,lighting=meta['render'])
  key['from']=sid
  wr(d/(name+'.json'),dict(binding=key,source=pl+'.blend',frame=f,key=frame['key'],fov=__import__('math').degrees(cam.angle),matrix=[list(c)for c in q.matrix_world],renderer=s.render.engine,dimensions=[s.render.resolution_x,s.render.resolution_y],image=sha(t),script=sha(Path(__file__)),anchors=sorted(anchors)))
  print(name,sha(t),flush=True)
if __name__=='__main__':
 shoot('last',[('window',(-.38,-1.703,1.385),(.054,.431,.957),17.9,'f15'),('set', (1.936,-2.612,1.603),(.084,.57,1.057),21.45,'f16'),('willow',(-1.638,-1.58,1.486),(.314,.628,.877),22.74,'f17')])
