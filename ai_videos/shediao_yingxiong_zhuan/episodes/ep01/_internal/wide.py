import bpy,sys,math,json,time,hashlib,subprocess,os
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];places=args[1:]or list(json.loads((base/'places.json').read_text(encoding='utf8')))
tl=json.loads((base/'timeline.json').read_text(encoding='utf8'))
def render(pl):
 root=base/'sets'/pl
 fp=root/(pl+'.blend')
 meta=json.loads((root/'scene.json').read_text('utf8'))
 assert meta['model']==hashlib.sha256(fp.read_bytes()).hexdigest()
 bpy.ops.wm.open_mainfile(filepath=str(fp),load_ui=False)
 s=bpy.context.scene
 s.display.shading.color_type='OBJECT' if mode=='white'else 'MATERIAL'
 if mode=='white':s.display.shading.show_cavity=False;s.display.shading.light='STUDIO'
 s.render.image_settings.quality=92
 d=root/mode;d.mkdir(exist_ok=True)
 if mode=='sample' or mode=='refs':
  for cut in [min(meta['cuts'],key=lambda x:tl[x['n']-1]['lens'])]:
   r=tl[cut['n']-1];f=int((cut['start']+cut['end'])*.5)
   s.frame_set(f);s.render.filepath=str(root/'wide.jpg')
   for ob in list(s.camera.data.animation_data.drivers) if s.camera.data.animation_data else []: pass
   s.camera.data.animation_data_clear();s.camera.data.lens=21;s.render.resolution_percentage=150
   (root/'wide.json').write_text(json.dumps({'blend':meta['model'],'frame':f,'lens':21,'camera':list(s.camera.location),'key':cut['key']}),'utf8')
   if mode=='sample':
    s.render.resolution_percentage=60
    bpy.ops.render.render(write_still=True);continue
   fixed=set(meta['anchors'])
   for ob in s.objects:
    if ob.type=='MESH':ob.hide_render=ob.name not in fixed
   bpy.ops.render.render(write_still=True)
  return
 s.render.filepath=str(d)+'/'
 s.render.use_overwrite=False
 t=time.time()
 bpy.ops.render.render(animation=True)
 print('TIME',pl,mode,time.time()-t,flush=True)
for p in places:render(p)
