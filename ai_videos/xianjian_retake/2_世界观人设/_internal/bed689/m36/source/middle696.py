"""实机中间客房的走位不只是一条线。重开同一总装，测去、回、转身、转角与门扇余量。"""
from pathlib import Path
import sys,math
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work))
from through import *
import body691 as man
from setup_room import render
from bpy_extras.object_utils import world_to_camera_view
def run(v,k,mode):
 d=work/v;src=d/(k+'_689.blend');h=d/'inspection'/('house_'+k)
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 pid=digest(src);f=d/(k+'_actor_middle.json')
 r=json.loads(f.read_bytes());assert r['project']==pid and not r['intersections']
 route=r['trace'];assert len(route)>80
 tree,names=world(s)
 tests=[];contacts=[];poses={};feet=[];nearest={'手':.4,'袖':.4,'肘':.4,'肩':.4}
 def test(action,idx,x,y,z,yaw,stride,load=None):
  ff={};forward=V((cos(yaw),sin(yaw),0));side=V((-sin(yaw),cos(yaw),0))
  support=[]
  for sign in (-1,1):
   toe=sign*stride*.117;foot=V((x,y,3.881))+forward*toe+side*(.127*sign)
   samples=[]
   for j in range(25):
    angle=2*math.pi*(j%12)/12
    if j<12:pt=foot+forward*(.049+.134*cos(angle))+side*(.061*sin(angle))
    elif j<24:pt=foot+forward*(.058+.144*cos(angle))+side*(.065*sin(angle))
    else:pt=foot+forward*.049
    at,_,idx2,_=tree.ray_cast(pt,V((0,0,-1)),.48)
    assert idx2 is not None,(action,idx,pt)
    samples.append(at.z)
   level=max(samples)+.0025
   ff[sign]=(toe,level)
   support.append([round(min(samples),5),round(level,5),sum(1 for q in samples if level-q<.004),len(samples)])
  feet.append(support)
  z=min(a[1]for a in ff.values())-.018
  pv,pf,parts,c=man.mannequin(x,y,z,yaw,0,stride,load=load,footfalls={k:(a,b-z)for k,(a,b)in ff.items()})
  cross=BVHTree.FromPolygons(pv,pf).overlap(tree)
  if cross:contacts.append([action,idx,x,y,yaw,sorted({parts[t]+' × '+names[j]for t,j in cross})])
  for label,minimum in nearest.items():
   for t in {v for a,n in zip(pf,parts)if n.endswith(label)for v in a}:
    hit,_,n,gap=tree.find_nearest(pv[t],minimum)
    if n is not None:minimum=min(minimum,gap)
   nearest[label]=minimum
  tests.append([action,idx,len(pv),len(cross),x,y,z,yaw,stride])
  poses[action,idx]=pv,pf,c
 for i,(a,b,x,y,z,t,q) in enumerate(route):test('入房',i,x,y,z,t,q)
 for i in reversed(range(len(route))):
  a,b,x,y,z,t,q=route[i];test('退场',i,x,y,z,t+math.pi,q)
 for i in range(49):
  test('转身',-1-i,route[0][2],route[0][3],route[0][4],i*math.pi/24,0)
 for sign in [-1,1]:
  for i in range(28):
   test('岔口向西'if sign==-1 else'岔口向东',-1-i,.355+sign*i*.06,-1.246,3.602,(math.pi if sign==-1 else 0),.119*sin(i*.442))
 print('BODY',len(tests),nearest,len(contacts),contacts[:4],flush=True)
 s.render.resolution_x=1152;s.render.resolution_y=648;s.render.resolution_percentage=100
 mat0=[mat('试姿青衣','2F787A',.808),mat('试姿木胎','C69C72',.818),mat('试姿靴','191C1F',.674)]
 views=[('threshold','入房',12,(-1.088,2.231,5.361),25),
 ('chair','入房',78,(2.65,.236,5.809),27),
 ('turn','入房',102,(2.374,.132,5.871),28),
 ('bedside','入房',153,(-1.394,1.889,5.677),29),
 ('out','退场',27,(2.089,3.001,5.532),24),
 ('junction','转身',-31,(-1.438,-3.644,5.653),29)]
 locs={};actors={};cams={}
 for name,stage,i,eye,lens in views:
  pv,pf,c=poses[stage,i];ob=man.put(s,'中间客房 · '+name,pv,pf,c,mat0)
  ob.hide_render=True;actors[name]=ob
  shot='middle_pose'+name
  cam=bpy.data.objects.new(shot,bpy.data.cameras.new(shot));s.collection.objects.link(cam)
  pos=next(row for row in tests if row[0]==stage and row[1]==i)
  aim=V(pos[4:7])+V((0,0,.915))
  cam.location=eye;cam.data.lens=lens;cam.rotation_euler=(aim-V(eye)).to_track_quat('-Z','Y').to_euler()
  cam.data.clip_start=.024;bpy.context.view_layer.update()
  frames=[]
  for pt in [max(pv,key=lambda x:x.z),aim, min(pv,key=lambda x:x.z)]:
   raw=world_to_camera_view(s,cam,pt);ray=pt-V(eye)
   a,n,j,dist=tree.ray_cast(V(eye),ray.normalized(),max(ray.length-.005,.02))
   frames.append([list(raw),names[j]if j is not None else ''])
  locs[shot]=dict(action=stage,i=i,eye=list(eye),aim=list(aim),lens=lens,frames=frames)
  print(shot,[(round(x[0],2),round(x[1],2),y)for x,y in frames],flush=True)
  cams[shot]=dict(camera=shot)
 doc=dict(site=k,project=pid,layout=r['layout'],program=digest(Path(__file__)),source=digest(f),feet=feet,measurements=tests,nearest=nearest,contacts=contacts,views=locs,limits='固定人物尺寸，带正常摆臂。每一帧以同一现场三角面碰撞求交。没有模拟摔倒、任意伸手、门扇同时摆动和衣摆动力学。')
 record=d/(k+'_middlepass.json')
 if mode=='test':
  record.write_text(json.dumps(doc,ensure_ascii=False,indent=2),'utf8')
  if contacts:raise ValueError(contacts[:2])
  return
 if contacts:raise ValueError(contacts[:2])
 old=json.loads(record.read_bytes())
 assert old['measurements']==tests and old['source']==doc['source'] and old['program']==doc['program']
 for name,ob in actors.items():
  shot='middle_pose'+name
  if (h/(shot+'.jpg')).exists():continue
  ob.hide_render=False;render(s,cams,h,[shot],1152,10);ob.hide_render=True
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])
