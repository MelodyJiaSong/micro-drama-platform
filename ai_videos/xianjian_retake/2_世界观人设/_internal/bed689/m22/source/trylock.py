import bpy,sys
from math import radians
from pathlib import Path
s=bpy.context.scene
h=s.objects['Cube']
m=s.objects['Camera']
m.location=(.112,0,.2)
t=m.constraints.new('TRANSFORM');t.target=h;t.target_space='LOCAL';t.owner_space='LOCAL'
t.map_from='ROTATION';t.map_to='LOCATION';t.map_to_x_from='X'
t.from_min_x_rot=radians(-3.0);t.from_max_x_rot=0
t.to_min_x=.022;t.to_max_x=0;t.mix_mode='ADD';t.use_motion_extrapolate=False
print([p.identifier for p in t.bl_rna.properties if p.identifier.startswith(('to_','from_'))])
for mode in ['LOCAL','WORLD']:
 for k in [0,-1,-2,-3,-5,5]:
  t.target_space=t.owner_space=mode;h.rotation_euler.x=radians(k);bpy.context.view_layer.update()
  print(k,mode,t.is_valid,t.mute,round(m.matrix_world.translation.x,6),t.to_min_x,t.to_max_x,round(h.matrix_world.to_euler().x,5))

