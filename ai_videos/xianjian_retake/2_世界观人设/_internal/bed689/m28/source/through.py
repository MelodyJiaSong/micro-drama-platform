"""Reopen the delivered geometry. Check direct lines of travel through the inn on the evaluated mesh."""
from pathlib import Path
import sys,math,hashlib,json
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r))
from lodge import *
from mathutils.bvhtree import BVHTree
from math import ceil,hypot,cos,sin
def world(s,exterior=False):
 ply=bpy.context.evaluated_depsgraph_get();verts=[];faces=[];names=[]
 for original in s.objects:
  if original.type not in ('MESH','SURFACE','CURVE') or original.hide_render or original.hide_viewport:continue
  o=original.evaluated_get(ply);mt=o.matrix_world
  box=[mt@V(p)for p in o.bound_box]
  if not exterior and any(max(v[i]for v in box)<a or min(v[i]for v in box)>b for i,(a,b)in enumerate([(-14.2,12.74),(-13.963,6.01),(-.16,6.4)])):continue
  mesh=o.to_mesh()
  try:
   base=len(verts);verts.extend(mt@u.co for u in mesh.vertices)
   for tri in mesh.loop_triangles:
    a,b,c=tri.vertices
    faces.append((base+a,base+b,base+c));names.append(original.name)
  finally:o.to_mesh_clear()
 print('triangles',len(faces),flush=True)
 return BVHTree.FromPolygons(verts,faces,all_triangles=True),names
def routes():
 result={}
 def walk(k,z,pts):result[k]=[(*p,z)for p in pts]
 walk('卧房出门至回廊西段',3.6,[(7.75,2.254),(7.75,-1.423),(4.68,-1.423),(1.54,-1.237),(-7.866,-1.237),(-9.204,-1.237),(-9.204,-2.834),(-8.26,-2.834)])
 walk('回廊西尽头',3.6,[(-9.204,-2.834),(-9.204,-11.379)])
 walk('回廊东端花盆',3.6,[(7.75,-1.423),(8.54,-1.423),(11.314,-1.31)])
 for k,(x,X,y,Y,z,d)in GUESTS.items():
  if k=='lower':path=[(d,-2.43),(d,y),(d,.393),(x+2.68,.393)]
  elif k=='annex':path=[(d,-1.48),(d,y),(d,.494)]
  elif k=='sickbed':path=[(d,-2.52),(d,y),(d,.874),(d,3.297),(4.293,3.297)]
  else:path=[(d,-1.24),(d,y),(d,.626),(d-.854,.626),(d-.854,3.689),(X-2.542,3.689)]
  walk('房间入口_'+k,z,path)
 walk('西客房沿桌前绕到床尾',3.6,[(-7.59,-.048),(-7.448,.233),(-6.96,.312),(-6.635,.237),(-6.255,-.063),(-4.314,-.063),(-4.314,3.682)])
 walk('中客房绕桌往床畔',3.6,[(.355,.632),(-.183,1.317),(-.08,3.502),(2.546,3.502)])
 walk('大堂至一楼厢房',0,[(-.152,-2.77),(-.152,-1.509),(-4.15,-1.509)])
 walk('大堂入口至梯脚',0,[(ENTRY,-13.704),(ENTRY,-11.326),(ENTRY,-3.465),(ENTRY,-2.826),(-1.124,-2.826)])
 walk('从梯脚依次到两扇格门',0,[(-1.124,-2.826),(1.52,-2.826),(1.52,-1.557),(9.631,-1.557),(9.631,.833)])
 walk('柴房出门至北席',0,[(9.631,1.762),(9.631,-3.104)])
 walk('门外绕桌东侧至第二席',0,[(9.631,-2.56),(11.368,-2.56),(11.368,-7.179),(9.65,-7.179)])
 walk('北席西侧至堂门',0,[(9.631,-2.56),(7.688,-2.56),(7.688,-10.806),(ENTRY,-10.806)])
 walk('柜面绕到柜台后',0,[(-3.927,-8.55),(-5.091,-8.655),(-5.091,-9.083),(-5.091,-9.651),(-5.134,-10.677),(-4.849,-11.331),(-3.599,-11.331),(-3.599,-10.66)])
 walk('从柜前到厨房砖廊',0,[(ENTRY,-8.531),(-3.927,-8.55),(-6,-8.55),(-10.501,-8.55)])
 walk('厨房砖廊入内',0,[(-10.501,-8.55),(-10.501,-7.6),(-10.501,-3.067),(-8.067,-3.067)])
 walk('厨房至补景侧门',0,[(-10.501,-8.55),(-13.534,-8.55),(-13.534,-1.636),(-13.239,-1.636),(-13.239,-1.004)])
 result['上楼梯']=[(-1.45+.165,-2.835,0)]+[(-1.45-(i+.5)*.34,-2.835,(i+1)*.18)for i in range(20)]+[(-8.454,-2.835,3.6)]
 return result
def inspect(f,k):
 path=f/(k+'_689.blend');bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene
 spatial,names=world(s)
 def ray(origin,vec,lim=3.7):
  hit,normal,idx,d=spatial.ray_cast(V(origin),V(vec),lim)
  return (lim,'') if idx is None else (d,names[idx])
 def rd(x):return round(x,5)
 def coord(pt):return [rd(v)for v in pt]
 portals=[
  ('bed','loft',7.75,-.5,3.6,'Y',.20),
  ('middle','loft',.355,-.5,3.6,'Y',.073),
  ('west','loft',-7.59,-.5,3.6,'Y',.073),
  ('sickbed','hall',1.52,-1,0,'Y',.073),
  ('annex','hall',-4.15,-1,0,'Y',.073),
  ('lower','kitchen',-13.239,-1,0,'Y',.073),
  ('store','hall',9.634,-.96,0,'Y',.072),
  ('kitchen','hall',-6,-8.55,0,'X',.116),
  ('hall','inn',3.4,-12.5,0,'Y',.105)]
 hits=[];entry=[];checked={};failures=[]
 for u,v,x,y,z,a,probe in portals:
  widths=[]
  for delta in (0,probe,-probe):
   q=x+(delta if a=='X'else 0);w=y+(delta if a=='Y'else 0)
   left,right=((0,-1,0),(0,1,0))if a=='X'else((-1,0,0),(1,0,0))
   for h in (.19,.76,.95,1.292,1.72,1.93):
    a1,l=ray((q,w,z+h),left);a2,r2=ray((q,w,z+h),right)
    widths.append([a1,a2,l,r2])
  side1=min(widths,key=lambda j:j[0]);side2=min(widths,key=lambda j:j[1])
  width=rd(2*min(side1[0],side2[1]))
  zbot,foot=ray((x,y,z+.351),(0,0,-1),.6);ztop,top=ray((x,y,z+.351),(0,0,1),4.0)
  height=rd(zbot+ztop)
  entry.append(dict(start=u,end=v,origin=[x,y,z],axis=a,width=width,height=height,jambs=[side1[2],side2[3]],under=foot,over=top,sill=rd(.351-zbot)))
  if width<.66 or height<1.96 or not foot or not top:failures.append([u,v,width,height,top,foot])
 for label,pts in routes().items():
  staircase=label=='上楼梯'
  samples=[]
  for p,q in zip(pts,pts[1:]):
   m=max(1,ceil(math.dist(p,q)/.045))
   if staircase:samples.append(p)
   else:
    for i in range(m):samples.append(tuple(a+(b-a)*i/m for a,b in zip(p,q)))
  samples.append(pts[-1])
  problems=[];ground=[];mins=(1.,'',[]);ceilings=(8.,'',[]);stairs=[]
  for x,y,z in samples:
   d,base=ray((x,y,z+.179),(0,0,-1),.30)
   h=z+.179-d
   if not base or abs(z-h)>.075:
    ground.append([coord((x,y,z)),base,rd(h-z)])
    continue
   if staircase:stairs.append([coord((x,y,h)),base])
   c,beam=ray((x,y,h+.22),(0,0,1),6.5)
   ceilings=min(ceilings,(c+.22,beam,coord((x,y,h))))
   if c+.22<1.86:problems.append((beam,coord((x,y,h)),rd(c+.22),'head'))
   for iz in range(19):
    a=.1+iz*.0946
    radius=.218 if a<1.197 else .264 if a<1.616 else .161
    if staircase and a<.27:radius=.128
    for j in range(12):
     phi=j*pi/6
     h1,hit=ray((x,y,h+a),(cos(phi),sin(phi),0),.458)
     mins=min(mins,(h1,hit,coord((x,y,h+a))))
     if h1<radius-.0001:problems.append((hit,coord((x,y,h+a)),rd(h1),rd(radius)))
  nearby=sorted(set(q[0]for q in problems));warnings=sorted(set(q[1]for q in ground))
  data=dict(trace=pts,stations=len(samples),distance=rd(sum(math.dist(a,b)for a,b in zip(pts,pts[1:]))),minFree=[rd(mins[0]),*mins[1:]],ceiling=[rd(ceilings[0]),*ceilings[1:]],gaps=ground,contacts=len(problems),blocked=nearby,examples=problems[:4],steps=stairs)
  checked[label]=data
  if problems or ground:hits.append([label,nearby,problems[:1],warnings,ground[:1]])
 print('portals',failures,flush=True)
 print('routes',len(checked),sum(n['stations']for n in checked.values()),'issues',len(hits),flush=True)
 for q in hits:print(str(q)[:268],flush=True)
 result=dict(site=k,project=digest(path),layout=digest(f/(k+'_layout.json')),portals=entry,measurements=checked,incomplete=failures,contacts=hits)
 save(f/(k+'_through.json'),result)
 return not failures and not hits
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 assert all([inspect(r/args[0],k)for k in (args[1:]or('yuhang','yuhang_after'))])

