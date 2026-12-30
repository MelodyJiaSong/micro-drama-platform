"""采相对局部姿态用于校手与接物，不渲染。"""
from pathlib import Path
import bpy,sys,math,numpy as np
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import *
from mathutils import Vector
def path(pl):
 s,d,p,a=opening(pl)
 faces={int(o['portrait']):o for o in s.objects if o.get('portrait','')}
 moving={}
 def keep(k,o):
  assert k not in moving
  moving[k]=o
 for k,item in faces.items():
  if k>9:continue
  head=item.parent;b=head.parent
  keep('h'+str(k),head);keep('b'+str(k),b);keep('m'+str(k),b.parent)
  for j,t in enumerate(sorted([o for o in b.children if o.type=='EMPTY'and simple(o)=='肩'],key=lambda o:-o.location.x)):
   e=next(o for o in t.children if simple(o)=='肘')
   w=next(o for o in e.children if simple(o)=='掌根')
   for lab,obj in zip(['s','e','w'],[t,e,w]):
    keep(lab+str(k)+str(j),obj)
 keep('cam',s.camera)
 for o in s.objects:
  if o.type in ('EMPTY','MESH','CURVE')and o.name.startswith(('接触掌_','私银','银宝','公文','纸上 · 郭','纸上 · 楊','束口袋','缰绳','长枪','红缨','杨家枪','枪尖','长矛','枪头','双戟','短戟','钢刀','官刀','铁链','绳结','麻绳','断绳','索头','弓身','弓弦','大弓','箭羽','箭头','箭簇','飞箭','银盘','腰牌','公文卷','银子','陶碗','匕首','青釉碗','鸡汤','绿鞘短剑','书信','碗口')):
   keep(o.name,o)
 keys=list(moving);pos=np.empty((s.frame_end,len(keys),4,4),'f');lens=[]
 print(pl,len(keys),s.frame_end,flush=True)
 for frame in range(1,s.frame_end+1):
  s.frame_set(frame)
  pos[frame-1]=np.array([np.array(o.matrix_world) for o in moving.values()])
  lens.append([s.camera.data.lens,s.camera.data.sensor_width])
 out=V/'retake'/('matrix_'+pl+'.npz')
 np.savez_compressed(out,fix=dig(p),maker=dig(Path(__file__)),frames=pos,lens=lens,names=keys)
 print(pl,dig(out),flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]:path(pl)
