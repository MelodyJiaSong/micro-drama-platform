import bpy,sys,os
from pathlib import Path
from mathutils import Vector as V
p=Path(__file__).resolve().parent/'m18'/'yuhang_689.blend'
bpy.ops.wm.open_mainfile(filepath=str(p))
s=bpy.context.scene
for o in s.objects:
 if o.type!='LIGHT':continue
 x,y,z=o.matrix_world.translation
 if -1<x<12 and -1<y<7 and (z<5.65):
  print(o.name,o.data.type,'XYZ',*(round(a,2) for a in [x,y,z]),round(o.data.energy),round(getattr(o.data,'size',0),2),round(getattr(o.data,'size_y',0),2))

