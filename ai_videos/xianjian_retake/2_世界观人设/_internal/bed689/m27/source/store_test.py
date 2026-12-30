"""Checks on the assembled full geometry, including the bottom landing and the route from the back hall."""
import json,math,collections
from cellar import xy
from roomlib import w,V,BASE,coords,digest
def check(s,objs,lay,req,trace,rect_dist,open_objs,storeviews):
 grid=json.loads((w/'game/grid_lower.json').read_bytes())
 seen=set(tuple(v)for v in grid['seen']);blocked=set(tuple(v)for v in grid['blocked'])
 assert len(seen)==129 and len(blocked)==41
 edges=[(p,(p[0]+dx,p[1]+dy)) for p in sorted(seen)for dx,dy in [(1,0),(0,1)] if (p[0]+dx,p[1]+dy) in seen]
 def fitting(row,a,b):
  return min((rect_dist(a,b,o),o[6],o[:6]) for o in row)
 # Check low props even when a person could step over them. PAL98 may exclude
 # a prop's footprint; a visual obstruction is not the same as a full-height wall.
 def blocks(foot):return [q for q in objs if q[2]<foot+1.805 and q[5]>foot+.016]
 # A threshold is a walking surface only if the evaluated top is flat, low,
 # spans the door and is actually reached along this route. Never drop a higher one.
 foot=-3.587
 candidates=blocks(foot)
 sills=[o for o in candidates if o[6]=='卧 · 门槛木']
 req(len(sills)==1,'缺少南门槛')
 sill=sills[0]
 locations=[]
 for i in range(35):
  y=-.711+i*.014
  obj,h=trace(coords((4.628,y,foot+.18)),(0,0,-1),.30)
  locations.append([round(y,4),obj,round(.18-h,5) if h is not None else None])
 pass_sill=(sill[0]<4.32 and sill[3]>4.97 and sill[1]<-.469<sill[4] and sill[4]-sill[1]<.20
   and 0<sill[5]-foot<=.05 and len([r for r in locations if r[1]==sill[6]])>=8
   and all(o and h is not None and -.035<h<.05 for _,o,h in locations))
 req(pass_sill,('南门槛落脚面不连续',locations))
 row=[q for q in candidates if q!=sill or not pass_sill]
 hits=[];missed=[];narrow=[];contacts=[];gaps=[];measurements=[]
 for a,b in [(a,a)for a in sorted(seen)]+edges:
  r,n,box=fitting(row,xy(*a),xy(*b));measurements.append((r,n))
  if r<.20499:narrow.append([a,b,n,round(r,5)])
  if r<.1799:hits.append([a,b,n,round(r,5),box])
  if a==b:
   x,y=xy(*a)
   rays=[trace(coords((x+i,y+j,-3.41)),(0,0,-1),.32)for i in(-.013,.013)for j in(-.018,.018)]
   if not any(t[0]and .12<t[1]<.20 for t in rays):gaps.append([a,rays])
 for q in sorted(blocked):
  r,n,box=fitting(row,xy(*q),xy(*q));contacts.append([q,round(r,5),n])
  if r>.18:missed.append([q,n,round(r,4),box])
 req(not hits,('柴房走位碰撞',len(hits),[q[:4]for q in hits[:4]]))
 req(not gaps,('柴房落脚面',gaps[:3]))
 req(not missed,('柴房不可走点未表现',[q[:3]for q in missed]))
 route=[(-.59,-1.11),(.89,-1.11),(4.628,-1.11),(4.628,.827)]
 obstructions=[]
 for a,b in zip(route,route[1:]):
  r,n,box=fitting(row,a,b)
  if r<.20499:narrow.append([a,b,n,round(r,5)])
  if r<.1799:obstructions.append((a,b,n,box,r))
 req(not narrow,('柴房净距预警',narrow[:7]))
 req(not obstructions,('大堂至柴房受阻',obstructions))
 steps=[(4.633,5.41),(4.273,5.41),(4.021,5.41),(3.775,5.41),(3.412,5.41),(2.951,5.41),(2.563,5.41),(2.573,5.78)]
 prev=None;stair=[]
 for a in steps:
  n,D=trace(coords((*a,-.53)),(0,0,-1),3.135)
  z=-.53-D if D else -100
  req(n is not None and -3.6<=z<=-2.205 and (prev is None or -.055<z-prev<.335),('攀柴不连续',a,n,z,prev))
  prev=z
  # head and shoulder clearance during climbing, above the adjacent course
  shapes=[q for q in open_objs if q[5]>z+.341 and q[2]<z+1.805]
  r,m,box=fitting(shapes,a,a);stair.append((a,n,z,m,r))
  req(r>=.18,('攀柴时受阻',a,n,z,m,r))
 pole=next(o for o in objs if o[6]=='卧 · 独杆')
 req(pole[0]>2.30 and pole[3]<3.2 and pole[1]>5.2 and pole[4]<6.2 and -.146<pole[5]<-.107,('杆顶未对洞',pole))
 req(len([q for q in objs if q[6].startswith('卧 · 独杆')])==1 and len([q for q in objs if q[6].startswith('卧 · 陶酒坛')])==11,'柴房器物数量')
 camera={}
 for key,a in storeviews.items():
  cam=s.objects[a['camera']];origin=cam.matrix_world.translation;vec=cam.matrix_world.to_quaternion()@V((0,0,-1))
  subject,ray=trace(origin,vec,44)
  camera[key]=[subject,round(ray,5)if ray else 0]
  req(subject and ray>.255,(key,'柴房机位被遮挡',subject,ray))
  req((origin-V(a['eye'])).length<.002 and (V(a['target'])-origin).normalized().dot(vec)>.9998 and abs(a['lens']-cam.data.lens)<.002,(key,'柴房相机偏移'))
 print('STORE',len(hits),len(missed),len(gaps),min(measurements),len(edges),flush=True)
 return dict(grid=digest(w/'game/grid_lower.json'),standing=len(seen),neighbours=len(edges),blocked=len(blocked),contacts=contacts,lowThreshold=.016,thresholdTrace=locations,missed=missed,hits=hits,gaps=gaps,minimum=min(measurements),narrow=narrow,route=route,obstructions=obstructions,pole=pole,steps=stair,cameras=camera)

