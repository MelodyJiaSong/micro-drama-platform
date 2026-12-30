import bpy as b, json, numpy as np
from mathutils import Vector as V
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view as project
k=Path(__file__).parent;s=b.context.scene
d=json.loads((k/'action.json').read_text())
class View:
 def __init__(self,cam):
  self.cam=b.data.objects[cam]
  self.pts={}
 def check(self,f,q):
  m=self.cam.matrix_world.normalized().inverted()
  for key in ['lwr','rwr','root','lank','rank','head','tip','a0','a1']:
   point=V(q[key])
   if key=='head':point.z+=.227
   if key.endswith('ank'):point.z-=.084
   p=project(s,self.cam,point)
   self.pts.setdefault(key,[]).append([p.x,p.y])
 def out(self):
  print(self.cam.name)
  for k,x in self.pts.items():
   a=np.array(x);print(k,'range',a.min(0).round(3),a.max(0).round(3),'f',a[:,1].argmax()+1,'out',np.sum(((a<0)|(a>1)).any(1)))
v=[View('Action coverage'),View('Body mechanics')]
for j,q in enumerate(d):
 s.frame_set(j+1)
 for w in v:w.check(j+1,q)
for w in v:w.out()

