"""Kitchen rehearsal. Static test mannequins only. No project or animation is written."""
from pathlib import Path
import sys, math
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work))
from through import *
import body691 as man
from setup_room import render
from bpy_extras.object_utils import world_to_camera_view

def main(v,k,mode):
 d=work/v;src=d/(k+'_689.blend')
 if mode=='render' and (d/'superseded.txt').exists():raise SystemExit('工程已有新版，跳过尚未启动的旧相机。')
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 ref=d/(k+'_actor_kitchen.json')
 block=json.loads(ref.read_bytes());assert not block['ground'] and not block['intersections']
 assert block['project']==digest(src)
 tree,names=world(s,exterior=True)
 rows=block['trace'];mesh=[];tests=[];contacts=[]
 for i,(a,b,x,y,h,t,stride) in enumerate(rows):
  p,q,parts,colors=man.mannequin(x,y,h,t,0,stride,load='carry')
  dl,dr=block['boots'][i][2:4];dx=(dr-dl)/2
  left=V((-sin(t),cos(t),0))
  for pt in p:
   scale=min(1,max(0,(.921-pt.z+h)/.792))
   pt.z+=scale*(dx if (pt.x-x)*left.x+(pt.y-y)*left.y>0 else -dx)
  hit=BVHTree.FromPolygons(p,q).overlap(tree)
  if hit:contacts.append([i,sorted({parts[u]+' × '+names[w]for u,w in hit})])
  tests.append([i,len(p),len(hit)])
  mesh.append((p,q,colors))
 print('TRAY',len(tests),'faults',len(contacts),contacts[:2],flush=True)
 # Reach to the near side of the western pan. End in free space just above its handle.
 reaches=[]
 for j in range(19):
  x,y=-10.786,-2.836
  a=j/18*.731
  points,faces,parts,colors=man.mannequin(x,y,.002,pi/2,a,0,load='reach')
  hit=BVHTree.FromPolygons(points,faces).overlap(tree)
  if hit:contacts.append(['reach'+str(j),sorted({parts[u]+' × '+names[w]for u,w in hit})])
  hand=[points[i] for f,n in zip(faces,parts) if n=='右手'for i in f]
  furthest=max(hand,key=lambda q:q.y)
  a1,nn,idx,dist=tree.ray_cast(furthest,V((0,0,-1)),1)
  reaches.append(dict(bend=a,point=list(furthest),under=names[idx] if idx is not None else '',distance=dist,clashes=len(hit)))
 print('REACH',reaches[-1],contacts[-1:],flush=True)
 mesh.append((points,faces,colors))
 def find(x,y,yaw=None):
  return min(range(len(rows)),key=lambda i:math.dist(rows[i][2:4],(x,y))+(0 if yaw is None else .1*abs(sin((rows[i][5]-yaw)/2))))
 poses=[
 ('corridor',find(-5.6,-8.55),(-2.807,-8.58,1.692),(-5.953,-8.55,1.158),24),
 ('return',find(-7.46,-8.55),(-10.52,-8.462,1.438),(-5.65,-8.57,1.012),23),
 ('bend',find(-10.5,-8.55,3*pi/4),(-8.211,-9.159,1.782),(-10.936,-8.161,1.10),21),
 ('sill',find(-10.5,-7.57),(-10.735,-4.973,1.677),(-10.361,-7.91,1.073),23),
 ('turn',find(-10.5,-3.067,.942),(-7.47,-4.289,1.936),(-10.47,-3.17,1.046),26),
 ('reach',len(rows),(-8.927,-3.691,1.541),(-10.473,-2.476,1.177),30)]
 materials=[mat('等身 · 青衣','316B72',.811),mat('等身 · 木','B79879',.813),mat('等身 · 靴','1F2426',.697),mat('排演 · 木盘','814938',.699),mat('排演 · 碗','CCCDBC',.329)]
 cameras={};info={}
 s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
 for key,idx,eye,aim,lens in poses:
  p,q,colors=mesh[idx]
  ob=man.put(s,'厨房 · '+key,p,q,colors,materials)
  name='kitchen_'+key;cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));s.collection.objects.link(cam)
  cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.clip_start=.025
  bpy.context.view_layer.update()
  probes=[max(p,key=lambda q:q.z),max(p[-100:],key=lambda q:q.z) if key=='reach' else p[-34]]
  sight=[]
  for pt in probes:
   xy=world_to_camera_view(s,cam,pt);ray=pt-V(eye)
   a,n,i,dist=tree.ray_cast(V(eye),ray.normalized(),max(ray.length-.005,.02))
   sight.append(dict(frame=list(xy),occluder=names[i]if i is not None else ''))
  cameras[name]=dict(camera=cam.name)
  info[key]=dict(index=idx,eye=eye,aim=aim,lens=lens,targets=sight)
  print('VIEW',key,idx,[(list(map(lambda x:round(x,2),t['frame'][:2])),t['occluder'])for t in sight],flush=True)
  ob.hide_render=True
 receipt=dict(site=k,space='yuhang.kitchen',project=block['project'],layout=block['layout'],source=digest(ref),count=len(rows),
  tray=.448,tests=tests,contacts=contacts,reach=reaches,views=info,limits='只验证木盘和小碗的离散过门体积，以及空手探至锅边的取景；不推断手指抓握、接触热锅、连续步伐或平衡。')
 save(d/(k+'_kitchen_carry.json'),receipt)
 assert not contacts
 assert all(not a['occluder'] and all(.01<=x<=.99 for x in a['frame'][:2])for b in info.values() for a in b['targets'])
 if mode=='render':
  for key,*a in poses:
   ob=s.objects['厨房 · '+key];ob.hide_render=False
   render(s,cameras,d/'inspection'/('house_'+k),['kitchen_'+key],1232,16)
   ob.hide_render=True
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])

