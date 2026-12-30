"""在两处补景以等身替身连接入口、厨房侧门及楼梯转角，实测端点。"""
from pathlib import Path
import math,sys,json,itertools
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
import actors692
from through import *
def generate():
 output={}
 def walk(key,label,points,turn=True):
  seq=output.setdefault(key,[])
  def step(u,v,a,phase=0,kind='走位'):
   seq.append((label,kind,u,v,0,a,phase))
  prev=None
  for p,q in itertools.pairwise(points):
   dx,dy=q[0]-p[0],q[1]-p[1];lateral=key=='linkannex'and min(p[1],q[1])==max(p[1],q[1])==-1.428;theta=math.pi*.5 if lateral else math.atan2(dy,dx)
   if prev is not None:
    angle=math.atan2(math.sin(theta-prev),math.cos(theta-prev))
    for j in range(1,n:=max(1,math.ceil(abs(angle)/.16))):step(*p,prev+j*angle/n,kind='转角')
   prev=theta
   count=math.ceil(math.hypot(dx,dy)/.052)
   for j in range(count+1):
    a=j/count;step(p[0]+a*dx,p[1]+a*dy,theta,0 if lateral or not j or j==count else .619*math.sin(.681*j),'侧身移位'if lateral else'走位')
  if turn:
   for j in range(36):step(*points[-1],prev+j*math.pi/18,kind='回身')
 for code,points in {
 'annex':[(-1.124,-2.826),(-.592,-2.826),(-.592,-1.428),(-2.836,-1.428),(-3.035,-1.524),(-4.15,-1.524),(-4.15,-1.48),(-4.15,-.191),(-3.419,.201),(-3.385,.69),(-3.152,1.52),(-3.152,2.971),(-4.168,3.244)],
 'lower':[(-10.501,-8.55),(-13.534,-8.55),(-13.534,-2.637),(-13.239,-2.43),(-13.239,.01),(-12.839,.56),(-12.83,1.46),(-12.758,2.96),(-11.17,3.159),(-9.79,3.259)]}.items():
  key='link'+code
  walk(key,'由梯脚入厢房' if code=='annex' else '由灶间侧门入西间',points)
  walk(key,'原路反向',points[::-1])
  if code=='annex':
   walk(key,'床前至面架',[(-4.168,3.244),(-3.152,2.971),(-3.152,1.52),(-3.152,.62),(-3.053,.49)],False)
   walk(key,'床前至西椅外',[(-4.168,3.244),(-6.456,3.19),(-6.456,1.385)],True)
   walk(key,'床前至壁柜前',[(-4.168,3.244),(-6.45,3.38),(-6.68,5.18)],True)
  else:
   walk(key,'入口至巾架',[(-13.239,-2.43),(-13.239,-.01),(-13.192,1.46)],False)
   walk(key,'西客床至西椅外',[(-9.79,3.259),(-12.561,3.189),(-12.567,1.385)],True)
   walk(key,'西客床至壁柜前',[(-9.79,3.259),(-12.48,3.38),(-12.68,5.18)],True)
 return output
if __name__=='__main__':
 ver,k,stamp=sys.argv[sys.argv.index('--')+1:]
 d=R/ver
 assert k in ('yuhang','yuhang_after')and stamp.isalnum()
 actors692.scenarios=generate
 # Reuse the unchanged mannequin and BVH functions. Save measured evidence separately.
 write=actors692.save
 def store(path,values):
  values['pathSource']=digest(Path(__file__))
  file=path.with_name(path.stem+'_'+stamp+'.json')
  assert not file.exists();write(file,values)
 actors692.save=store
 # Restrict acceleration to the two room volumes, stair foot and kitchen connector.
 # Same evaluated triangles, plus at least .8 m beyond the extreme sampled points.
 def local(scene,exterior=False):
  dg=bpy.context.evaluated_depsgraph_get();verts=[];faces=[];names=[]
  for o in scene.objects:
   if o.type not in ('MESH','CURVE','SURFACE')or o.hide_render or o.hide_viewport:continue
   ob=o.evaluated_get(dg);mx=ob.matrix_world
   pts=[mx@V(pt)for pt in ob.bound_box]
   if any(min(q[i]for q in pts)>hi or max(q[i]for q in pts)<lo for i,(lo,hi)in enumerate([(-14.9,.77),(-9.91,6.96),(-.39,4.14)])):continue
   mesh=ob.to_mesh()
   try:
    a=len(verts);verts.extend(mx@v.co for v in mesh.vertices)
    for face in mesh.loop_triangles:faces.append(tuple(a+i for i in face.vertices));names.append(o.name)
   finally:ob.to_mesh_clear()
  print('Cropped eval',len(names),flush=True)
  return BVHTree.FromPolygons(verts,faces,all_triangles=True),names
 actors692.world=local
 actors692.evaluate(ver,k,['linkannex']if stamp=='v2'else [])
