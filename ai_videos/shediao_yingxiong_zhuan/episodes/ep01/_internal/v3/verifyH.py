import bpy,sys,os,json,hashlib
from pathlib import Path
base=Path(__file__).resolve().parent
for pl in sys.argv[sys.argv.index('--')+1:]:
 root=base/'sets'/pl
 dest=root/os.environ.get('NEST','takeH')
 fp=dest/(pl+'.blend')
 meta=json.loads((dest/'scene.json').read_text('utf8'));assert hashlib.sha256(fp.read_bytes()).hexdigest()==meta['model']
 bpy.ops.wm.open_mainfile(filepath=str(fp),load_ui=False)
 s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH'
 s.render.resolution_x=768;s.render.resolution_y=432;s.render.resolution_percentage=100
 s.display.shading.show_cavity=False;s.display.shading.color_type='MATERIAL';s.display.shading.light='STUDIO';s.display.shading.show_shadows=False
 out=dest/'contacts';out.mkdir(exist_ok=True)
 for q in meta['cuts']:
  if q['sid']not in (os.environ.get('SID','').split()or meta['contactPass']['shots']):continue
  for t in (0,.25,.5,.75,1):
   s.frame_set(round(q['start']+t*(q['end']-q['start'])))
   s.render.filepath=str(out/('%03d_%03d.jpg'%(q['n'],t*100)))
   bpy.ops.render.render(write_still=True)
 (out/'binding.json').write_text(json.dumps({'model':meta['model'],'mode':'material','px':768}),encoding='utf8')
