import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V
def outline(o):
 z=o.data.size/2
 h=o.data.size_y/2 if o.data.shape in ('RECTANGLE','ELLIPSE')else z
 rot=o.matrix_world.to_3x3()
 def radius(i):
  a,b=z*rot[i][0],h*rot[i][1]
  return math.hypot(a,b)if o.data.shape in ('DISK','ELLIPSE')else abs(a)+abs(b)
 return [[round(o.matrix_world.translation[i]+sign*radius(i),4) for i in range(3)]for sign in (-1,1)]
def collect(s):
 return {o.name:dict(box=outline(o),src=list(o.location),category=o.users_collection[0].name) for o in s.objects if o.type=='LIGHT'and o.data.type=='AREA' and not o.hide_render}
if __name__=='__main__':
 v,k=sys.argv[sys.argv.index('--')+1:]
 root=Path(__file__).resolve().parent/v
 bpy.ops.wm.open_mainfile(filepath=str(root/(k+'_689.blend')))
 out=collect(bpy.context.scene)
 (root/(k+'_lightbox.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')

