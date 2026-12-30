from pathlib import Path
import sys,collections
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
folder=w/sys.argv[sys.argv.index('--')+1]
def inspect(k,old):
 data=w.parent/'instances'/k if old else folder
 src=data/(k+('_688.blend'if old else '_689.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(src))
 s=bpy.context.scene;eg=bpy.context.evaluated_depsgraph_get();result={}
 layout=json.loads((data/('layout688.json' if old else k+'_layout.json')).read_bytes())
 for card,L in layout.items():
  v={}
  for view,d in L['views'].items():
   cam=s.objects[d['camera']];m=cam.matrix_world;eye=m.translation
   target=V(d['target']);T=(target-eye).length
   frame=cam.data.view_frame(scene=s);x=max(p.x for p in frame);y=max(p.y for p in frame);z=frame[0].z
   samples=[]
   for iy in range(-4,5):
    for ix in range(-6,7):
     pt=V((ix*.15*x,iy*.222*y,z))
     if cam.data.type=='ORTHO':orig=m@V((pt.x,pt.y,-cam.data.clip_start));vec=m.to_quaternion()@V((0,0,-1))
     else:vec=(m.to_quaternion()@pt).normalized();orig=eye+vec*(cam.data.clip_start*pt.length/-pt.z)
     ok,hit,normal,idx,obj,world=s.ray_cast(eg,orig,vec,distance=90.0)
     samples.append([obj.name if ok else '-',round((hit-eye).length,3)if ok else 99,round((hit-target).length,2) if ok else 99])
   ctr=samples[len(samples)//2]
   v[view]={'center':ctr,'focus':round(T,2),'near':round(cam.data.clip_start,3),'T':list(target),'first':collections.Counter(j[0].split('.')[0] for j in samples).most_common(3),'before':len([1 for _,a,b in samples if a<T*.65]),'count':len(samples),'lens':round(cam.data.lens,2)}
  result[card]=v
 save(folder/(k+('_oldcam.json' if old else '_allcam.json')),result)
 print('done',k,old,flush=True)
 if not old: 
  fixed=[(o.name,[round(float(x),3)for x in o.location],[round(float(x),3) for x in o.dimensions]) for o in s.objects if o.type=='MESH'and (o.name.split('.')[0]in ('楼板','柱','墙裙','垫脚','隔墙','房门侧墙','门楣','格窗','山墙','门框'))]
  save(folder/(k+'_fixed.json'),fixed)
for k in ('yuhang','yuhang_after'):
 for old in (True,False):inspect(k,old)

