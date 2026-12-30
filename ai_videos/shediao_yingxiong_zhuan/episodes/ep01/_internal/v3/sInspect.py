import sys
from pathlib import Path
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import *
s,_,_,_=opening('shed')
result={}
for f in (1,66,87,113,148,182,210,269,272,297,318,379,380,407,447,451,452,513):
 s.frame_set(f);row={}
 for o in s.objects:
  if o.get('portrait',''):
   p=o.parent.parent;q=p.parent
   row[o['portrait']]=[[[round(t,4)for t in v]for v in [a.location,a.rotation_euler,a.delta_location,a.delta_rotation_euler,a.scale,a.delta_scale,a.matrix_world.translation]]for a in (q,p,o.parent)]
 result[f]=row
save(V/'retake'/'shed_talk.json',result)