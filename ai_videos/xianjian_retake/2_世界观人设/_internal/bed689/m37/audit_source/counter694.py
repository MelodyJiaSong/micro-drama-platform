"""A reproducible walk behind the inn desk and a non-contact reach over the daybook."""
from pathlib import Path
import sys,math
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from through import *
from setup_room import render
from bpy_extras.object_utils import world_to_camera_view
import body691 as man
def run(v,k,mode):
 d=work/v;src=d/(k+'_689.blend')
 if mode=='render' and (d/'superseded.txt').exists():raise SystemExit('本版已进入返修，保留已有证据。')
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 ref=d/(k+'_actor_hall.json')
 block=json.loads(ref.read_bytes());assert not block['ground'] and not block['intersections'] and block['project']==digest(src)
 plan=json.loads((d/(k+'_layout.json')).read_bytes())
 anchors=plan['hall']['anchors']
 props=['果盘','浅口盘','账卷','算盘','柜上蓝巾','柜角盆栽']
 bins={}
 for n in [*props,'廊口方箱','柜台']:
  ob=s.objects[anchors[n][0]]
  pts=[ob.matrix_world@V(q) for q in ob.bound_box]
  lo,hi=([round(f(q[i]for q in pts),5)for i in range(3)]for f in (min,max))
  bins[n]=dict(name=ob.name,low=lo,high=hi,middle=[round((a+b)*.5,5)for a,b in zip(lo,hi)])
 print('ORDER',[(n,bins[n]['middle']) for n in props],flush=True)
 tree,names=world(s,exterior=True)
 l=block['trace'];near=[(i,r) for i,r in enumerate(l) if r[0]=='柜面绕到柜台后']
 def find(x,y,yaw=None):
  return min(near,key=lambda item:math.dist(item[1][2:4],(x,y))+(0 if yaw is None else .1*abs(sin((item[1][5]-yaw)/2))))
 vals=[];touched=[];found=[]
 for j in range(24):
  t=j/23;lean=t*.68
  x=-3.60-.046*t;y=-10.66+.122*t
  points,faces,parts,colors=man.mannequin(x,y,.003,pi/2,lean,0,load='book')
  hit=BVHTree.FromPolygons(points,faces).overlap(tree)
  if hit:touched.append([j,sorted({parts[i]+' × '+names[w]for i,w in hit})])
  probes=[points[i] for f,n in zip(faces,parts)if n=='右手'for i in f]
  pt=max(probes,key=lambda x:x.y);p,no,ix,h=tree.ray_cast(pt,V((0,0,-1)),1.5)
  vals.append(dict(lean=lean,origin=[x,y],tip=list(pt),hit=names[ix] if ix is not None else '',gap=h,contacts=len(hit)))
  if j==23:found=(points,faces,colors,pt)
 print('HAND',vals[-1],touched[:2],touched[-2:],flush=True)
 # Ray samples through the left end of the desk, including the crate, top mouldings and slab overhang.
 spans=[]
 for yi in range(13):
  for hi in [.12,.399,.523,.737,.962,1.013,1.267,1.51,1.759]:
   y=-9.30-.081*yi;x=-5.102
   gaps=[]
   for sign in (-1,1):
    p,no,ix,h=tree.ray_cast(V((x,y,hi)),V((sign,0,0)),1.88)
    gaps.append([h if ix is not None else 1.88,names[ix] if ix is not None else ''])
   spans.append(dict(y=y,h=hi,w=round(sum(a[0] for a in gaps),5),faces=gaps))
 print('GAP',min(spans,key=lambda x:x['w']),flush=True)
 # Opposing camera pairs show the opening, inner aisle and operation from the customer side.
 poses=[
 ('approach',find(-4.267,-8.56),(-1.26,-6.548,1.776),(-4.337,-9.529,1.042),29),
 ('gap',find(-5.10,-9.883),(-5.26,-6.733,1.756),(-4.655,-10.19,1.069),26),
 ('behind',find(-4.543,-11.331),(-2.587,-11.375,1.784),(-4.813,-10.901,1.186),20),
 ('pivot',find(-3.599,-10.66,pi/2),(-4.601,-7.473,1.902),(-3.392,-10.543,1.012),32),
 ('ledger',None,(-2.101,-8.285,1.793),(-3.63,-10.113,1.307),37),
 ('reverse',None,(-5.491,-11.504,1.741),(-3.628,-9.82,1.184),32)]
 palette=[mat('等身 · 青衣','316B72',.811),mat('等身 · 木','B79879',.813),mat('等身 · 靴','1F2426',.697)]
 info={};cams={};bodies={}
 s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
 for label,item,eye,aim,lens in poses:
  if item is not None:
   index,row=item
   _,_,x,y,z,t,stride=row
   points,faces,parts,colors=man.mannequin(x,y,z,t,0,stride)
   target=V((x,y,1.233))
  else:
   index=None;points,faces,colors,target=found
  bodies[label]=man.put(s,'柜边 · '+label,points,faces,colors,palette)
  bodies[label].hide_render=True
  name='hall_register_'+label;cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));s.collection.objects.link(cam)
  cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.clip_start=.025
  bpy.context.view_layer.update()
  sight=[]
  for pt in [max(points,key=lambda q:q.z),target]:
   xy=world_to_camera_view(s,cam,pt);ray=pt-V(eye)
   a,n,i,dist=tree.ray_cast(V(eye),ray.normalized(),max(ray.length-.005,.02))
   sight.append(dict(frame=list(xy),occluder=names[i]if i is not None else ''))
  cams[name]=dict(camera=cam.name)
  info[label]=dict(index=index,eye=eye,aim=aim,lens=lens,targets=sight)
  print('VIEW',label,index,[(list(map(lambda x:round(x,2),t['frame'][:2])),t['occluder'])for t in sight],flush=True)
 record=dict(site=k,space='yuhang.hall',project=block['project'],layout=block['layout'],source=digest(ref),objects=bins,walk=[i for i,r in near],probes=spans,turns=sum(r[1]=='回身'for i,r in near),reach=vals,views=info,
  limit='以等身替身检验进入柜后、转身、向账册伸手及两向视线。手止于账册上方，不演示抓取。')
 save(d/(k+'_counter.json'),record)
 assert not touched and vals[-1]['hit'].split('.')[0]=='旧册'
 assert all(not a['occluder'] and all(.012<=x<=.988 for x in a['frame'][:2]) for b in info.values() for a in b['targets'])
 if mode=='render':
  for label,*_ in poses:
   bodies[label].hide_render=False
   render(s,cams,d/'inspection'/('house_'+k),['hall_register_'+label],1232,15)
   bodies[label].hide_render=True
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])

