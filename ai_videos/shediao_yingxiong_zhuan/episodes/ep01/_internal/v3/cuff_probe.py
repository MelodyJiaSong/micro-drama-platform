import sys
from pathlib import Path
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import *
s,_,_,_=opening('inn')
s.frame_set(319)
out={}
for face in s.objects:
 k=int(face.get('portrait',0))
 if not k:continue
 out[k]=[]
 for sh in face.parent.parent.children:
  if simple(sh)!='肩':continue
  for obj in sh.children:
   if obj.type=='MESH':out[k].append([obj.name,[[round(c,4)for c in q]for q in obj.bound_box[::6]],list(obj.location),list(obj.scale),obj.material_slots[0].material.name])
 print(k,out[k][:3])
save(V/'retake/innsleeve.json',out)