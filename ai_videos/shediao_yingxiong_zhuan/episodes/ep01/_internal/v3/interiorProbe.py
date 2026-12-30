from pathlib import Path
import sys,math
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import *
def run(pl):
 s,d,fi,m=opening(pl)
 def loc(o):return [round(float(v),5)for v in o.matrix_world.translation]
 def row(o):
  ob=o
  while ob.parent:ob=ob.parent
  return dict(n=o.name,t=o.type,p=o.parent.name if o.parent else None,base=ob.name,hide=o.hide_render,anchor=o.name in m['anchors'],at=loc(o),size=[round(v,4)for v in o.dimensions],animated=o.animation_data is not None,light=[o.data.type,o.data.energy]if o.type=='LIGHT'else None)
 record={}
 cast={o['portrait']:o for o in s.objects if o.get('portrait','')}
 for q in m['cuts']:
  frames=[]
  for f in [q['start'],(q['start']+q['end'])//2,q['end']]:
   s.frame_set(f)
   obj={k:[loc(face.parent.parent.parent),loc(face),[round(math.degrees(a),1)for a in face.parent.parent.parent.rotation_euler]]for k,face in cast.items()}
   light={o.name:round(o.data.energy,3)for o in s.objects if o.type=='LIGHT'}
   u=s.camera
   props=[row(o)for o in s.objects if o.parent==None and o.type=='EMPTY'and o.scale.x>.0005]
   frames.append(dict(f=f,cam=loc(u),lens=u.data.lens,actors=obj,lights=light,props=props))
  record[q['sid']]=frames
 save(V/'retake'/('interior_'+pl+'.json'),{'frames':record,'layers':[row(o)for o in s.objects]})
 print(pl,len(s.objects),flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]:run(pl)
