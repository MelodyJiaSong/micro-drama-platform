import bpy as b,sys,pathlib
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import math
p=pathlib.Path(sys.argv[-1])
code=(p.parent/'palace01'/'contacts_probe.py').read_text('utf8')
exec(code[code.index('def fmt('):code.index('cast=group')])
log=(p/'corner.txt').open('w',encoding='utf8')
def say(*t): print(*t,file=log,flush=True)
say(b.data.filepath)
def nearby(o):
 lo,hi=box(o)
 return o.type in ('MESH','CURVE') and lo[0]<-8 and hi[0]>-10 and hi[1]>19.9 and lo[1]<21.55 and lo[2]<2.1 and hi[2]>-.05
walls=[o for o in group('palace · 青石墙与竖扶壁') if nearby(o)]
say('实体墙件',len(walls))
wmesh=unite(walls)
W=tree(wmesh)
for o in group('北侧石座与铜扣木匣'):
 m=mesh(o);t=tree(m)
 contacts=t.overlap(W)
 say(o.name,extent(m[0]),'与墙实面相交',len(contacts))
 if contacts:
  say('交叠对象',[(k.name,len(t.overlap(tree(mesh(k))))) for k in walls if t.overlap(tree(mesh(k)))])
for y in (20.6,20.78,20.93):
 for z in (.41,.9,1.023,1.142,1.254,1.472):
  hit=W.ray_cast(Vector((-8.4,y,z)),Vector((-1,0,0)),2)[0]
  say('墙所在',y,z,fmt(hit) if hit is not None else None)
lid=b.data.objects['匣盖']
v,fs=mesh(lid)
pivot=Vector((-9.2511,20.781,1.117))
for deg in (0,15,30,45,60,75,90):
 tr=Matrix.Rotation(-math.radians(deg),3,'Y')
 vs=[pivot+tr@(j-pivot) for j in v]
 say('假设后轴朝上开启',deg,extent(vs),'实面相交',len(tree((vs,fs)).overlap(W)))
obs=[o for o in b.context.visible_objects if nearby(o)]
alllocal=tree(unite(obs))
for x,y in [(-8.455,20.78),(-8.42,20.72),(-8.4,20.65),(-8.415,20.48)]:
 pos=Vector((x,y,.15))
 ground=alllocal.ray_cast(pos,Vector((0,0,-1)),.2)[0]
 records=[alllocal.find_nearest(Vector((x,y,z/100)),1)[3] for z in range(25,181,2)]
 say('朝西取匣',x,y,'足点',fmt(ground) if ground is not None else None,'立身中心线最小净距',min(t for t in records if t is not None),'至匣扣水平距离',math.hypot(x+8.8871,y-20.781))
say('END')
log.close()