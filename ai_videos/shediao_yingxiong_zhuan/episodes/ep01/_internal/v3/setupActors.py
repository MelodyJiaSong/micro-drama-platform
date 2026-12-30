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
  if k>16:continue
  head=item.parent;b=head.parent
  keep('h'+str(k),head);keep('b'+str(k),b);keep('m'+str(k),b.parent)
  for j,t in enumerate(sorted([o for o in b.children if o.type=='EMPTY'and simple(o)=='肩'],key=lambda o:-o.location.x)):
   e=next(o for o in t.children if simple(o)=='肘')
   w=next(o for o in e.children if simple(o)=='掌根')
   for lab,obj in zip(['s','e','w'],[t,e,w]):
    keep(lab+str(k)+str(j),obj)
 keep('cam',s.camera)
 for o in s.objects:
  if o.type in ('EMPTY','MESH','CURVE')and (simple(o)in ('枪','弓背','角弓','羽箭','箭杆','弓弦','短戟','指掌','握持位','刀','矛','梨花板','木盘 · 乌木镶口','赏钱 · 落','托盘','素服包','雪貂帽','革索','缰','绳圈','套绳','牵索','麻袋','破席','狼牙棒','甲冑','足镫','马身','马头','马鞍','马颈','缰绳','坐骑','门扇','前壁','白布','麻绳','绳缚','断绳') or o.name.startswith(('缰绳','铜钱 ·','手掌架','兵器','长矛','座马','接触掌_','掌法_','枪锋','去路冷箭','长柄','拦路兵','腕扣','弓手','松明 ','红缨线.066'))):
   keep(o.name,o)
 nodes=[(o.name,o.parent.name if o.parent else None,o.type) for o in s.objects]
 save(V/'retake'/('links_'+pl+'.json'),nodes)
 keys=list(moving);pos=np.empty((s.frame_end,len(keys),4,4),'f');lens=[]
 print(pl,len(keys),s.frame_end,flush=True)
 for frame in range(1,s.frame_end+1):
  s.frame_set(frame)
  pos[frame-1]=np.array([np.array(o.matrix_world) for o in moving.values()])
  lens.append([s.camera.data.lens,s.camera.data.sensor_width])
 out=V/'retake'/('pole_'+pl+'.npz')
 np.savez_compressed(out,fix=dig(p),maker=dig(Path(__file__)),frames=pos,lens=lens,names=keys)
 print(pl,dig(out),flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]:path(pl)
