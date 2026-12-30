import bpy,sys,os
from pathlib import Path
from mathutils import Vector as V
p=Path(__file__).resolve().parent/'m17'/'yuhang_689.blend'
bpy.ops.wm.open_mainfile(filepath=str(p))
for o in bpy.context.scene.objects:
 if o.type=='LIGHT'and o.data.type=='SUN':print(o.name,o.data.energy,list(o.data.color),o.data.angle,o.matrix_world.to_quaternion()@V((0,0,-1)))
print(bpy.context.scene.world.color)

