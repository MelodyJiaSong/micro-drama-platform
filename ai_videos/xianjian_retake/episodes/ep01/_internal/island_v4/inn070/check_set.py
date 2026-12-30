from pathlib import Path
import bpy,hashlib,json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent
config=json.loads((p/'porch.json').read_text(encoding='utf8'))
s=bpy.context.scene
assert len([i for i in bpy.data.images if i.packed_file])>=2
assert len([ob for ob in s.objects if ob.name.startswith('Ring')])==2
for row in [config['wide'],*config['shots']]:
 cam=s.objects[row['camera']];s.camera=cam
 assert (cam.location-V(row['eye'])).length<1e-5 and abs(cam.data.lens-row['lens'])<1e-5
 assert (cam.rotation_euler.to_matrix()@V((0,0,-1))-(V(row['target'])-cam.location).normalized()).length<1e-5
 for name,point in row.get('screen',{}).items():
  x,y,z=world_to_camera_view(s,cam,s.objects[name].location)
  assert abs(x*960-point[0])<.02 and abs((1-y)*540-point[1])<.02
 print('Verified',cam.name,cam.data.lens,len(row.get('screen',{})))

