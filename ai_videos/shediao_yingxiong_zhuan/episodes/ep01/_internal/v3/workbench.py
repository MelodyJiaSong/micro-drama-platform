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
 s.render.image_settings.quality=94
 if mode in ('refs','white'):s.render.resolution_x=1600;s.render.resolution_y=900
 if mode=='white':s.display.shading.show_shadows=True;s.display.shading.studio_light='paint.sl' if any(x.name=='paint.sl' for x in bpy.context.preferences.studio_lights)else s.display.shading.studio_light
 if mode in ('sample','test','middle'):s.display.shading.show_cavity=False
 d=root/mode;d.mkdir(exist_ok=True)
 if mode in ('sample','refs','test','middle'):
  for cut in meta['cuts']:
   if mode=='test' and str(cut['n']) not in os.environ.get('SHOT','').split(','):continue
   r=tl[cut['n']-1];f=int((cut['start']+cut['end'])*.5)
   s.frame_set(f);s.render.filepath=str(d/('%03d.jpg'%cut['n']))
   if mode in ('sample','test','middle'):
    s.render.resolution_percentage=40 if mode=='sample' else 70
    bpy.ops.render.render(write_still=True);continue
   fixed=set(meta['anchors'])
   for ob in s.objects:
    if ob.type in ('MESH','CURVE'):ob.hide_render=ob.name not in fixed
   bpy.ops.render.render(write_still=True)
  return
 s.render.filepath=str(d)+'/'
 s.render.use_overwrite=False
 t=time.time()
 bpy.ops.render.render(animation=True)
 print('TIME',pl,mode,time.time()-t,flush=True)
for p in places:render(p)
