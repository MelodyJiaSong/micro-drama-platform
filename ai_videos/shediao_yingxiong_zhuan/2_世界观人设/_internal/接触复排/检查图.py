import bpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
for a in sys.argv[sys.argv.index('--')+1:]:
 k,fs=a.split('.')
 bpy.ops.wm.open_mainfile(filepath=str(p/(k+'.blend')),load_ui=False)
 s=bpy.context.scene;c=s.camera
 for n in fs.split(','):
  s.camera=bpy.data.objects['手部特写']if 'c'in n else c
  s.frame_set(int(n.strip('c')))
  s.render.resolution_percentage=64
  s.cycles.samples=3;s.cycles.max_bounces=1
  s.render.filepath=str(p/(k+'_'+n+'.png'));bpy.ops.render.render(write_still=True)