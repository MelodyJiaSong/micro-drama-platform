import bpy as b,sys,os
from pathlib import Path
U=Path(__file__).absolute().parent/'oval6'
def vec(x):return [round(v,3)for v in x]
for k in ('0035','0012','0016','0034'):
 b.ops.wm.read_factory_settings(use_empty=True);sc=b.context.scene;sc.render.fps=30
 f=Path('C:/workspace/motion_library/exports/clip_'+k+'/root_cleaned_mesh.fbx')
 b.ops.import_scene.fbx(filepath=str(f),use_anim=True)
 print(k,'SCAN',[(x.name,x.type,vec(x.dimensions),vec(x.location),vec(x.scale),len(x.data.vertices)if x.type=='MESH' else 0)for x in sc.objects][:6],flush=True)
 for o in sc.objects:
  if o.type=='ARMATURE':
   bones=o.data.bones
   print('arm',o.name,len(bones),str(o.matrix_world),o.animation_data.action.frame_range[:],len(o.animation_data.action.layers))
   if k=='0035':
    print('BONES',[(p.name,vec(o.matrix_world @ p.head_local),vec(o.matrix_world @ p.tail_local)) for p in bones if 'Hand' not in p.name or p.name.endswith('Hand')][:44])
    print('POSE',[(p.name,vec(o.matrix_world @ p.head))for p in o.pose.bones[:20]])
   break
