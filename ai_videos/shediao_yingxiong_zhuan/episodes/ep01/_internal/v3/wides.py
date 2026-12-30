"""给 19 个场地留 16:9 广角总览。参数存在 wide.json，摄影机为副机，绝不改动表演摄影机和 .blend。"""
from pathlib import Path
import sys,os,json,hashlib
base=Path(__file__).resolve().parent
src=base/'render3.py'
exec(compile(src.read_text('utf8').replace('for pl in places:render(pl)',''),str(src),'exec'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# eye, aim, lens and frame source. Separate matched locations are variations in dressing and light.
poses={
 'bank':((-2.73,-8.54,2.3),(-.14,.88,1.21),25,'a01'),
 'inn':((.166,-2.84,1.65),(-.68,1.45,1.25),22,'a10'),
 'yard':((-2.64,-8.37,2.41),(-.18,-1.41,1.11),25,'a21'),
 'grove':((.96,-6.42,1.71),(0,.146,1.12),23,'a29'),
 'shut':((.151,-5.976,1.577),(-3.17,-1.391,1.35),25,'b01'),
 'guo':((.731,-2.917,1.594),(-.131,.287,.953),21,'b03'),
 'home':((-.277,-2.811,1.642),(-1.224,1.393,1.04),22,'b06'),
 'snow':((-2.64,-8.37,2.41),(-.18,-1.41,1.11),25,'b09'),
 'pine':((-1.687,-6.39,1.67),(-.349,.23,.936),23,'c33'),
 'shed':((.514,-2.915,1.47),(-.257,.087,.848),21,'c37'),
 'deal':((-1.101,-2.875,1.423),(-.173,.424,1.013),22,'d04'),
 'raid':((-2.64,-8.37,2.41),(-.18,-1.41,1.11),25,'d29'),
 'road':((.387,-5.613,1.543),(.037,-.193,1.134),22,'e14'),
 'turn':((.44,-5.013,1.831),(-.518,.012,1.231),23,'e19'),
 'bed':((.262,-3.01,1.41),(-.164,.021,1.061),21,'e24'),
 'stop':((.473,-3.024,1.518),(-.167,.241,.971),21,'f06'),
 'journey':((.188,-6.12,1.957),(-.241,.12,1.154),23,'f08'),
 'market':((-.674,-5.342,1.69),(.128,.347,1.251),21,'f14'),
 'last':((-.681,-2.822,1.49),(.132,.371,.953),21,'f19')}
def wide(pl):
 global s
 root=base/'sets'/pl;model=root/(pl+'.blend')
 meta=json.loads((root/'scene.json').read_text('utf8'))
 assert meta['model']==sha(model)
 position,aim,mm,sid=poses[pl]
 nm='wide' if mode=='atlas'else'testwide'
 out=root/(nm+'.jpg');receipt=root/(nm+'.json')
 key={'model':meta['model'],'from':sid,'eye':list(position),'at':list(aim),'mm':mm,'mode':mode,'size':int(os.environ.get('PX','3200')),'spp':int(os.environ.get('SPP','24')),'lighting':sha(src)}
 if receipt.exists()and out.exists():
  data=json.loads(receipt.read_text('utf8'))
  if data.get('binding')==key and data['image']==sha(out):print('REUSE',pl);return
 cut=next(c for c in meta['cuts']if c['sid']==sid)
 frame=(cut['start']+cut['end'])//2
 bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False)
 s=bpy.context.scene;s.frame_set(frame)
 cam=bpy.data.cameras.new('广角总览');q=add('场地总览',cam,None,position);s.camera=q;cam.sensor_width=36.;cam.lens=mm
 q.rotation_euler=(Vector(aim)-Vector(position)).to_track_quat('-Z','Y').to_euler()
 if mode=='atlas':
  gpu();lights(pl,meta);cam.dof.use_dof=False
 else:
  s.render.engine='BLENDER_WORKBENCH';s.display.shading.show_cavity=False;s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=False
  s.render.resolution_x=864;s.render.resolution_y=486
 anchors=set(meta['anchors'])
 for ob in s.objects:
  if ob.type in ('MESH','CURVE'):ob.hide_render=ob.name not in anchors
  if ob.type=='LIGHT' and ob.parent:ob.hide_render=True
 bpy.context.view_layer.update()
 s.render.filepath=str(out);s.render.image_settings.quality=97
 bpy.ops.render.render(write_still=True)
 receipt.write_text(json.dumps(dict(binding=key,source=pl+'.blend',frame=frame,key=cut['key'],fov=math.degrees(cam.angle),matrix=[list(c)for c in q.matrix_world],renderer=s.render.engine,dimensions=[s.render.resolution_x,s.render.resolution_y],image=sha(out),script=sha(Path(__file__)),anchors=sorted(anchors)),ensure_ascii=False,indent=1),'utf8')
 print('WIDE',pl,mode,flush=True)
for p in places:wide(p)
