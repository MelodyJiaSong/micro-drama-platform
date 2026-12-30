"""厨房静态持盘近距复查，保留原排演与路线，只在本次内存场景增加观察镜头。"""
from pathlib import Path
import sys,math,json,bpy
w=Path(__file__).resolve().parent
sys.path.insert(0,str(w))
from through import *
import body691 as man
from setup_room import render
from bpy_extras.object_utils import world_to_camera_view
def main(v,mode,*flags):
 d=w/v;src=d/'yuhang_689.blend';out=d/'inspection/house_yuhang'
 r=d/'yuhang_kitchen_carry.json'
 carry=json.loads(r.read_bytes())
 actor=d/'yuhang_actor_kitchen.json'
 block=json.loads(actor.read_bytes())
 assert digest(actor)==carry['source'] and digest(src)==block['project']==carry['project']
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 tree,names=world(s,exterior=True)
 rows=block['trace'];fig=[];records=[];errors=[]
 for i,(a,b,x,y,h,t,stride) in enumerate(rows):
  p,q,parts,colors=man.mannequin(x,y,h,t,0,stride,load='carry')
  dl,dr=block['boots'][i][2:4];dx=(dr-dl)/2
  left=V((-sin(t),cos(t),0))
  for pt in p:
   scale=min(1,max(0,(.921-pt.z+h)/.792))
   pt.z+=scale*(dx if (pt.x-x)*left.x+(pt.y-y)*left.y>0 else -dx)
  hit=BVHTree.FromPolygons(p,q).overlap(tree)
  assert [i,len(p),len(hit)]==carry['tests'][i] and not hit
  stats={}
  for label in ['圆木盘','白瓷小碗','袍袖','手']:
   subset={j for f,n in zip(q,parts) if n.endswith(label) for j in f}
   minimum=30;near=[]
   for j in sorted(subset):
    point,_,k,dst=tree.find_nearest(p[j],minimum)
    if k is not None and dst<minimum:
     near=[j,round(dst,6),names[k],list(p[j]),list(point),len(subset)];minimum=dst
   assert near
   stats[label]=near
  records.append(stats)
  fig.append((p,q,colors))
 closest={label:min(range(len(rows)),key=lambda i:records[i][label][1]) for label in records[0]}
 print('MIN',[(label,i,records[i][label][1:3])for label,i in closest.items()],flush=True)
 a=carry['reach'][-1];pt=a['point']
 hp,hf,hn,hc=man.mannequin(-10.786,-2.836,.002,pi/2,a['bend'],0,load='reach')
 hand=[hp[j]for f,n in zip(hf,hn)if n=='右手' for j in f]
 assert math.dist(max(hand,key=lambda q:q.y),pt)<.00001
 lower,_,idx,gap=tree.ray_cast(V(pt),V((0,0,-1)),1)
 assert names[idx]==a['under'] and abs(gap-a['distance'])<.0001
 fig.append((hp,hf,hc));T=len(rows)
 dst=d/'yuhang_kitchen_detail.json'
 qi=closest['圆木盘'];focus=V(records[qi]['圆木盘'][3]);other=V(records[qi]['圆木盘'][4])
 def centre(i):
  x,y,h,yaw=rows[i][2:6];return V((x+.393*cos(yaw),y+.393*sin(yaw),h+1.1))
 views=[
   ('overtray',qi,focus+V((-.113,.287,.84)),(focus+other)*.5,29,(focus,other)),
   ('trayback',qi,focus+V((-.927,1.38,.553)),(focus+other)*.5,35,(focus,other)),
   ('handpan',T,(-10.287,-2.563,1.72),(V(pt)+lower)/2,46,(V(pt),lower)),
   ('panside',T,(-11.107,-2.368,1.511),(V(pt)+lower)/2,48,(V(pt),lower))]
 for label,i in [('before',196),('swing',218),('face',223),('cross',233),('pass',241),('inside',249)]:
  c=centre(i)
  eye=(-10.967,-6.545,1.726) if i<225 else (-10.185,-5.199,1.932)
  if label=='before':eye=(-11.58,-8.902,1.762)
  views.append((label,i,eye,c,20,(c,c+V((.09,.09,.10)))))
 materials=[mat('等身 · 青衣','316B72',.811),mat('等身 · 木','B79879',.813),mat('等身 · 靴','1F2426',.697),mat('排演 · 木盘','814938',.699),mat('排演 · 碗','CCCDBC',.329)]
 s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
 cams={};info={};objs={}
 for label,i,eye,aim,lens,pts in views:
  name='kitchen_'+label;p,q,c=fig[i]
  ob=man.put(s,'厨房补测 · '+label,p,q,c,materials);objs[name]=ob;ob.hide_render=True
  cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));s.collection.objects.link(cam)
  cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.clip_start=.017
  bpy.context.view_layer.update()
  frames=[];raw=[]
  for z in pts:
   xy=world_to_camera_view(s,cam,z);ray=z-V(eye)
   hit,n,j,dist=tree.ray_cast(V(eye),ray.normalized(),max(.01,ray.length-.003))
   contact=names[j] if j is not None else ''
   delta=round((hit-z).length,6) if j is not None else None
   target=(a['under'] if i==T and z==lower else '')
   raw.append(dict(object=contact,offset=delta,target=target))
   same_surface=bool(contact and contact==target and delta<.07)
   frames.append([list(xy),'' if same_surface else contact])
  print(name,i,[(round(fr[0],3),round(fr[1],3),obs)for fr,obs in frames],flush=True)
  cams[name]=dict(camera=cam.name)
  info[name]=dict(index=i,eye=list(eye),aim=list(aim),lens=lens,frames=frames,rays=raw)
 doc=dict(site='yuhang',project=carry['project'],layout=carry['layout'],source=digest(r),program=digest(Path(__file__)),
          nearest=closest,results=records,hand=[pt,list(lower)],views=info,limits='人物、托盘、碗上采样顶点至固定布景三角面的最近距离。锅上方间隔按指尖垂线。靴底、物理平衡、动态关节及端盘受力不在本检查中。')
 if mode=='test':save(dst,doc);return
 previous=json.loads(dst.read_bytes());assert previous['program']==doc['program'] and previous['source']==doc['source'] and previous['nearest']==closest
 assert all(not ob and .01<u<.99 and .01<w1<.99 and z>0 for c in info.values()for (u,w1,z),ob in c['frames'])
 for name,ob in objs.items():
  ob.hide_render=False
  render(s,cams,out,[name],1272,15)
  ob.hide_render=True
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])

