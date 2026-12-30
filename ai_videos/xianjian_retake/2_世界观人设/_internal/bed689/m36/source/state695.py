"""Independent Blender geometry measurements. Does not write the .blend or create any animation."""
from pathlib import Path
from math import sin,cos
import bpy,sys,math,json,hashlib
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
base=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def vec(v):return [round(a,6) for a in v]
def verts(o,dg):
 obj=o.evaluated_get(dg)
 return [obj.matrix_world@q.co for q in obj.data.vertices]
def verify(rev,k):
 d=base/rev;pr=d/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(pr))
 s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
 a=json.loads((d/(k+'_layout.json')).read_bytes())
 out={'project':sha(pr),'instance':k,'layout':sha(d/(k+'_layout.json'))}
 def batch(name):return [o for o in s.objects if o.name.split('.')[0]==name and o.type=='MESH']
 after=k.endswith('_after')
 x,y=1.728,-6.204
 table=s.objects[a['hall']['anchors']['中席'][0]]
 z=max(t.z for t in verts(table,dg));assert abs(z-.811)<.0001
 cr=[]
 for label in ['中席白壶','中席茶杯','翻茶杯','泼茶']:
  obs=batch(label);print(label,len(obs),flush=True)
  for obj in obs:
   xyz=verts(obj,dg);mins=min(t.z for t in xyz)
   touch=[v for v in xyz if v.z<mins+.00005]
   w=max((u-v).length for u in touch for v in touch)
   l=obj.matrix_world.translation;print(label,vec(l),round(mins,5),len(touch),round(w,5),flush=True)
   assert all(abs(v.x-x)<.745 and abs(v.y-y)<.666 for v in xyz)
   assert -.0001<mins-z<(.0021 if label=='泼茶' else .0001)
   if label=='翻茶杯':assert len(touch)>=2 and w>.074
   cr.append(dict(name=label,at=vec(l),minZ=round(mins,6),contacts=len(touch),span=round(w,6)))
 assert [sum(o['name']==q for o in cr)for q in ['中席白壶','中席茶杯','翻茶杯','泼茶']]==[1,4-int(after),int(after),int(after)]
 seats=[]
 for obj in batch('座面'):
  p=obj.matrix_world.translation
  if abs(p.x-x)>1.3 or abs(p.y-y)>1.7 or p.z>1:continue
  ax=(obj.matrix_world.to_3x3()@V((0,0,1))).normalized()
  vs=verts(obj,dg);low,hi=min(v.z for v in vs),max(v.z for v in vs)
  print('seat',vec(p),vec(ax),low,hi,flush=True)
  seats.append(dict(at=vec(p),normal=vec(ax),lo=round(low,6),hi=round(hi,6)))
 assert len(seats)==4 and sum(abs(a['normal'][2])>.9999 for a in seats)==4-int(after)
 south=min(seats,key=lambda q:q['at'][1])
 expect=[x+.487+.2875*sin(.36),y-1.28-.2875*cos(.36),.1425] if after else [x,y-.928,.43]
 assert (V(south['at'])-V(expect)).length<.0001
 if after:assert abs(south['lo'])<.0001 and abs(south['hi']-.285)<.0001
 out.update(table=round(z,6),props=cr,seats=seats)
 if not after:
  s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
  refs={'井沿':(-.72,-20.731,.86),'井底':(-.72,-20.731,0),'左檐':(7.404,-25.95,3.395),'右檐':(-1.43,-25.95,3.395),'对面门':(3.456,-26.53,1.426),'门下缘':(3.46,-26.57,.138),'晾衣':(.698,-24.95,1.265),'大缸':(6.555,-25.794,.599),'巷口':(-2.611,-28.721,1.17),'脊线':(3,-29.1,4.646),'巷里':(-2.496,-33.5,1.61),'巷外':(-1.914,-20.7,1.61),'巷弯':(-3.748,-39.774,1.37)}
  points={}
  for name in ['cut','lane','street','bend']:
   cam=s.objects['inn_'+name];eye=cam.matrix_world.translation
   view={}
   for tag,pt in refs.items():
    vec0=V(pt);aim=vec0-eye
    u,v,w=world_to_camera_view(s,cam,vec0)
    if w<=0 or not (0<u<1 and 0<v<1):continue
    hit,L,N,ix,o,M=s.ray_cast(dg,eye,aim.normalized(),distance=aim.length-.018)
    view[tag]=[round(u,4),round(1-v,4),o.name if hit else '',round((L-vec0).length,4) if hit else 0]
   points[name]=view
   print(name,view,flush=True)
  out['placement']=points
  out['cutSource']=dict(sheet=sha(base/'film/inn_match.jpg'),alignment=sha(base/'film/inn_match.json'),frame=8169,sec=340.375)
  yard={}
  for name in ['井心','蓝布洗衣盆','蓝灰搭布','红晒布','蓝晒布','对门正中','巷口西墙']:
   q=a['inn']['anchors'][name];ob=s.objects[q[0]]
   raw=verts(ob,dg)
   yard[name]=dict(object=ob.name,origin=vec(ob.matrix_world.translation),center=vec(sum(raw,V((0,0,0)))/len(raw)),lo=vec(min(v[i]for v in raw)for i in range(3)),hi=vec(max(v[i]for v in raw)for i in range(3)))
  out['yard']=yard
  print('LAUNDRY',yard['蓝布洗衣盆'],yard['蓝灰搭布'],flush=True)
 (d/(k+'_state.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n','utf8')
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for name in args[1:]:verify(args[0],name)

