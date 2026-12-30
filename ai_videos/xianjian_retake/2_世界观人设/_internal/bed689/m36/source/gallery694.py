"""Check three room sills, the entire loaded gallery, and rigid footfalls in both directions.
Temporary static mannequins only. The master is read, never overwritten.
"""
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
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 source={};data={};project=digest(src)
 for label in ['loft','west','middle','bed','through']:
  f=d/(k+('_actor_' if label!='through' else '_')+label+'.json')
  source[label]=digest(f)
  data[label]=r=json.loads(f.read_bytes());assert r['project']==project
 tree,names=world(s,exterior=True)
 contacts=[];pedals=[];tests={};mesh={};spacing={}
 def test(key,idx,p,q,parts,colors):
  hit=BVHTree.FromPolygons(p,q).overlap(tree)
  if hit:contacts.append([key,idx,sorted({parts[u]+' × '+names[w]for u,w in hit})])
  tests.setdefault(key,[]).append([idx,len(p),len(hit)])
  mesh[key,idx]=p,q,colors,parts
  tray_ids=sorted({j for face,n in zip(q,parts)if n in ('圆木盘','白瓷小碗')for j in face})
  assert len(tray_ids)>100
  best=None
  for j in tray_ids:
   point,_,k1,gap=tree.find_nearest(p[j],best[1] if best else 5)
   if k1 is not None and (not best or gap<best[1]):
    best=[idx,gap,names[k1],j,list(p[j]),list(point),len(tray_ids)]
  assert best
  spacing.setdefault(key,[]).append(best)
 for label in ['loft','west','middle','bed']:
  block=data[label]
  assert not block['ground'] and not block['intersections']
  rows=block['trace']
  for i,(a,b,x,y,h,t,stride) in enumerate(rows):
   if label!='loft' and (y>.625 or i>32):break
   p,q,parts,colors=man.mannequin(x,y,h,t,0,stride,load='carry')
   dl,dr=block['boots'][i][2:4];dx=(dr-dl)/2
   left=V((-sin(t),cos(t),0))
   for pt in p:
    scale=min(1,max(0,(.921-pt.z+h)/.792))
    pt.z+=scale*(dx if (pt.x-x)*left.x+(pt.y-y)*left.y>0 else -dx)
   test(label,i,p,q,parts,colors)
  print(label,len(tests[label]),'faults',len(contacts),contacts[-1:],flush=True)
 # stair loads. Each transition has two planted soles, both leading feet,
 # both directions and three pelvis positions during transfer of weight.
 treads=data['through']['measurements']['上楼梯']['steps'];assert len(treads)==22
 for direction in [1,-1]:
  yaw=pi if direction==1 else 0
  for j in range(21):
   a,b=(j,j+1) if direction==1 else (j+1,j)
   for lead in (-1,1):
    sols={}
    for side,idx in [(-lead,a),(lead,b)]:
     (cx,cy,h),name=treads[idx]
     # An ankle sits a little behind the footprint centre.
     x0=cx+.056*direction;y0=cy-.127*direction*side
     samples=[]
     for u in range(12):
      theta=2*pi*u/12
      x=x0-direction*(.049+.134*cos(theta));y=y0-.061*sin(theta)
      hits=[]
      for dx,dy in [(0,0),(.004,0),(-.004,0),(0,.004),(0,-.004)]:
       pt,_,ii,dist=tree.ray_cast(V((x+dx,y+dy,h+.081)),V((0,0,-1)),.162)
       if ii is not None:hits.append((pt.z,names[ii]))
      if not hits:raise ValueError(('sole over gap',idx,u,x,y))
      samples.append(max(hits))
     highest=max(val[0] for val in samples)
     assert max(abs(c[0]-h)for c in samples)<.018,(idx,samples)
     sols[side]=dict(index=idx,x=x0,y=y0,level=highest+.002,range=[min(z for z,n in samples),highest],
       names=sorted({n for z,n in samples}),count=len(samples))
    for phase in (.36,.5,.64):
     x=sols[-lead]['x']*(1-phase)+sols[lead]['x']*phase
     z=min(obj['level']for obj in sols.values())-.024
     ff={sd:(-direction*(row['x']-x),row['level']-z) for sd,row in sols.items()}
     p,q,parts,colors=man.mannequin(x,-2.835,z,yaw,0,0,load='carry',footfalls=ff)
     n=len(pedals)
     test('stairs',n,p,q,parts,colors)
     head=max(p,key=lambda x:x.z);a1,_,ii,dist=tree.ray_cast(head,V((0,0,1)),15)
     pedals.append(dict(step=j,direction=direction,lead=lead,phase=phase,origin=[x,-2.835,z],
      shoes=[sols[-1],sols[1]],head=list(head),clear=dist if ii is not None else 15,ceiling=names[ii] if ii is not None else ''))
 print('stairs',len(pedals),'faults',len(contacts),contacts[:2],contacts[-1:],'overhead',min(q['clear']for q in pedals),flush=True)
 def find(card,x,y,yaw=None):
  rows=data[card]['trace']
  idx=min((i for i,n,h in tests[card]),key=lambda i:math.dist(rows[i][2:4],(x,y))+(0 if yaw is None else .1*abs(sin((rows[i][5]-yaw)/2))))
  return (card,idx)
 def stair(step,direction=1):
  return 'stairs',next(i for i,s in enumerate(pedals) if s['step']==step and s['direction']==direction and s['phase']==.5 and s['lead']==(1 if step%2 else -1))
 poses=[
 ('west',find('west',-7.59,-.50),(-8.172,2.24,5.147),(-7.59,-.47,4.587),25),
 ('middle',find('middle',.35,-.50),(.871,2.17,5.145),(.35,-.47,4.587),25),
 ('bed',find('bed',7.75,-.50),(7.04,2.425,5.097),(7.75,-.47,4.59),27),
 ('turn',find('loft',-9.204,-1.237,-pi*.75),(-9.328,-4.679,5.106),(-9.001,-1.356,4.61),32),
 ('landing',find('loft',-9.204,-2.834,-pi*.25),(-6.238,-2.72,5.87),(-9.063,-2.757,4.597),27),
 ('lower',stair(0),(.944,-4.989,1.89),(-1.512,-2.835,1.082),29),
 ('stair',stair(9),(-3.544,-7.504,4.619),(-4.791,-2.835,2.704),39),
 ('descend',stair(12,-1),(-3.538,-5.314,4.79),(-5.622,-2.835,3.092),27),
 ('upper',stair(19),(-9.94,-2.727,5.522),(-7.888,-2.835,4.518),19)]
 materials=[mat('等身 · 青衣','316B72',.811),mat('等身 · 木','B79879',.813),mat('等身 · 靴','1F2426',.697),mat('排演 · 木盘','814938',.699),mat('排演 · 碗','CCCDBC',.329)]
 cameras={};info={};actors={}
 s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
 for key,(card,idx),eye,aim,lens in poses:
  p,q,colors,parts=mesh[card,idx];tray=[p[i] for f,n in zip(q,parts)if n=='白瓷小碗'for i in f]
  ob=man.put(s,'回廊 · '+key,p,q,colors,materials)
  actors[key]=ob;ob.hide_render=True
  name='loft_block'+key;cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));s.collection.objects.link(cam)
  cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.clip_start=.025
  bpy.context.view_layer.update()
  sight=[]
  for pt in [max(p,key=lambda q:q.z),max(tray,key=lambda q:q.z)]:
   xy=world_to_camera_view(s,cam,pt);ray=pt-V(eye)
   a,n,i,dist=tree.ray_cast(V(eye),ray.normalized(),max(ray.length-.005,.02))
   sight.append(dict(frame=list(xy),occluder=names[i]if i is not None else ''))
  cameras[name]=dict(camera=cam.name)
  info[key]=dict(origin=card,index=idx,eye=eye,aim=aim,lens=lens,targets=sight)
  print('VIEW',key,card,idx,[(list(map(lambda x:round(x,2),t['frame'][:2])),t['occluder'])for t in sight],flush=True)
 record=dict(site=k,space='yuhang.loft',project=project,layout=data['loft']['layout'],sources=source,program=digest(Path(__file__)),prototype=digest(Path(man.__file__)),
  tests=tests,spacing=spacing,contacts=contacts,tray=.448,footfalls=pedals,views=info,limit='检验各踏步双脚着地及转移重心的离散姿态，采用 0.448 米股长与 0.418 米小腿。未模拟腾空、步态动力学、承重、抓握与液体。')
 print('SPACING',[(n,len(rows),min(rows,key=lambda row:row[1])[:3])for n,rows in spacing.items()],flush=True)
 location=d/(k+'_gallery.json')
 if mode=='render':
  keep=json.loads(location.read_bytes())
  assert keep['project']==record['project']and keep['tests']==record['tests'] and keep['program']==record['program'] and keep['sources']==record['sources']
 else:save(location,record)
 assert not contacts and all(not a['occluder'] and all(.012<=x<=.988 for x in a['frame'][:2])for b in info.values() for a in b['targets'])
 if mode=='render':
  for key,*_ in poses:
   actors[key].hide_render=False
   render(s,cameras,d/'inspection'/('house_'+k),['loft_block'+key],1280,16)
   actors[key].hide_render=True
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])
