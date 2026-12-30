"""用资产主页同一组正交取景参数拍出整间房。"""
from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path[:0]=[str(work),str(Path.cwd())]
from setup_room import *
from tools.open_environment import inn_plan_frame,set_inn_plan
v,k,scale,spp,*cards=sys.argv[sys.argv.index('--')+1:];scale=int(scale)
f=work/v; folder=f/'inspection'/('plans_'+k);folder.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(f/(k+'_689.blend')))
s=bpy.context.scene
gpu(s);s.render.resolution_percentage=100;s.cycles.samples=int(spp);s.cycles.use_denoising=True;s.render.use_persistent_data=True
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
for card in cards:
 key=card+'_plan';s.camera=s.objects[('after_' if k.endswith('_after') else '')+key]
 span,ratio=inn_plan_frame(card)
 s.render.resolution_x=scale;set_inn_plan(s.camera,card,s)
 s.render.filepath=str(folder/(key+'.jpg'))
 bpy.context.view_layer.update()
 bpy.ops.render.render(write_still=True)
 print('RENDERED',key,span,ratio,flush=True)

