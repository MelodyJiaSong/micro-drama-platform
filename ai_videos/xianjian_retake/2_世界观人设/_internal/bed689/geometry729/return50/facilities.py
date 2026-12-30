"""Retest changed botanical volumes, kitchen and post-fight approach using evaluated meshes."""
data={'trees':{},'pots':{},'fixtures':{},'passes':{},'walking':{},'carry':{},'scans':{},'lens':{},'kitchen':{}}
def objname(stem,n):return stem+('.%03d'%n if n else '')
def intersect(b,a):
 return all(b[0][j]<=a[1][j]and b[1][j]>=a[0][j]for j in range(3))
def exact(n):
 ob=sc.objects[n].evaluated_get(dep)
 vs=ob.to_mesh()
 try:
  pts=[ob.matrix_world@v.co for v in vs.vertices]
  faces=[tuple(t.vertices) for t in vs.loop_triangles]
  return BVHTree.FromPolygons(pts,faces,all_triangles=True)
 finally:ob.to_mesh_clear()
def tagged(n):return n.startswith(('街后香樟','街后老枝','街后枝梢','街后深浅叶团','树后密篁','枝叶','翠竹','柳','根须','巷尾乔木','春柳','树梢','樟叶','冠叶','主枝','侧枝','曲木'))
building=((-14.96,-13.842,.002),(13.47,6.986,10.58))
recorded=load(B/rev/(key+'_finish.json'))['grove']
can=sc.objects['街后深浅叶团'].evaluated_get(dep)
assert can.matrix_world.is_identity
data['trees']['leafCount']=len(can.data.vertices)
for record in recorded:
 n=record['trunk']
 pts=record['pieces']
 segment=record['leaves']
 assert len(pts)==19 and len(set(pts))==19
 allpts=[tuple(t.co)for t in can.data.vertices[slice(*segment)]]
 box=[[fn(x[j]for x in allpts)for j in range(3)]for fn in (min,max)]
 woody=[sigs[z] for z in pts]
 extent=[[fn(t[k][j]for t in woody)for j in range(3)]for k,fn in enumerate((min,max))]
 data['trees'][n]=dict(root=v3(sc.objects[n].matrix_world.translation),solids=pts,bounds=extent,leafExtent=box,n=len(allpts),woodInBox=intersect(extent,building),leavesInBox=intersect(box,building))
candidates=[n for n,s in sigs.items() if n.startswith(('街后香樟','街后老枝','街后枝梢','街后深浅叶团','树后密篁')) and intersect(building,s)]
wallNames=[n for n,s in sigs.items() if not tagged(n) and intersect(building,s) and s[1][2]>.20 and any(x in n for x in ('厨','窗','顶','屋','瓦','墙','檐','廊','杉','檩','壁','飞椽','西厢','额枋','压脊','横梁','梁柱','檩木','柱','灶','柜','罗汉','炉','床','门','屉','桌','篾灯','锅'))]
data['trees'].update(envelope=building,woodRisk=candidates,components=len(wallNames),clashes=[],checks={})
for n in candidates:
 targets=[x for x in wallNames if intersect(sigs[x],sigs[n])]
 if not targets:continue
 v=exact(n);data['trees']['checks'][n]=len(targets)
 for t in targets:
  hits=v.overlap(exact(t))
  if hits:data['trees']['clashes'].append([n,t,len(hits),hits[:4]])
 del v
print('TREES',key,len(candidates),len(wallNames),len(data['trees']['clashes']),flush=True)
for n,s in sigs.items():
 if n.startswith(('锅盖','锅钮','铸铁锅','砖砌炉灶','厨窗','灶背','厨廊西墙','木桶','厨后','移窗腰枋','老缸','碗架陶罐','旧窑砖')) or n in ('桌面.005','桌面.006','架顶.004'):data['kitchen'][n]=s[:2]
for i in range(4):
 knob=objname('锅钮',i);lid=objname('锅盖',i)
 pot=sc.objects[lid]['对应锅']
 a=sigs[knob]
 handle=V(((a[0][0]+a[1][0])/2,(a[0][1]+a[1][1])/2,a[1][2]))
 checks=[]
 for x0 in (.191,0,-.191):
  for step in [0.68,.717,.748,.78,.81,.849,.89,.93,.98,1.02]:
   x=handle.x+x0;y=handle.y-step
   p=place(x,y,0,pi/2)
   arm=1 if x0>=0 else -1
   # Reach sphere for a bent-forward actor. The shoulder moves ~0.17 m forward and lowers by 0.11 m.
   shoulder=V((x-arm*.191,y+.17,1.27))
   delta=handle-shoulder
   sight=ray(shoulder,delta,delta.length-.014)
   checks.append(dict(standing=p,shoulder=v3(shoulder),dist=rr(delta.length),sight=sight))
 clear=[t for t in checks if not t['standing']['contact'] and not t['standing']['missing'] and not t['sight'][1]]
 data['pots'][lid]=dict(pot=pot,knob=knob,handle=v3(handle),opening=ray(handle+V((0,0,.009)),(0,0,1),3.4),liftSide=[ray(handle+V((s*.31,t*.31,-.10)),(0,0,1),1.3)for s,t in [(1,0),(0,1),(-1,0),(0,-1)]],sampled=len(checks),free=len(clear),closest=min(clear,key=lambda v:v['dist'])if clear else checks[:3])
for label,xx,yy,angle in [('cookA',-10.219,-2.532,pi/2),('cookB',-8.011,-2.532,pi/2),('table',-9.249,-3.741,-pi/2),('chop',-10.994,-3.875,pi),('crocks',-11.136,-6.355,pi),('water',-11.87,-2.65,pi/2),('entry',-10.505,-7.601,pi/2),('hallEntry',-6,-8.55,pi),('corner',-13.532,-8.526,pi/2),('trunk',-13.534,-4.25,pi/2),('upper',-13.534,-2.01,pi/2),('door',-13.239,-1.511,pi/2),('after',3.4,-7.753,pi/2),('afterSouth',2.217,-8.644,pi/2)]:
 stands=[place(xx,yy,0,angle+i*pi/18)for i in range(36)]
 data['fixtures'][label]=dict(center=[xx,yy],faces=stands[0],range=len(stands),bad=[[i,v['missing'],v['contact']]for i,v in enumerate(stands) if v['missing'] or v['contact']],up=ray((xx,yy,.4),(0,0,1),6.5))
 if label in ('entry','hallEntry','corner','cookA','cookB','after'):
  data['carry'][label]=[place(xx,yy,0,angle+t,'carry')for t in [0,pi]]
for label,start,end,z in [('kitchenWest',(-13.534,-8.55),(-13.534,-1.563),0),('kitchenNorth',(-11.542,-2.653),(-7.161,-2.653),0),('kitchenDoor',(-10.501,-8.55),(-10.501,-2.638),0),('after',(3.4,-11.692),(3.4,-3.051),0),('gallery',(-9.178,-1.235),(11.931,-1.235),3.6)]:
 samples=[]
 a=atan2(end[1]-start[1],end[0]-start[0])
 n=math.ceil(math.dist(start,end)/.099)
 for i in range(n+1):
  x,y=[a0+(a1-a0)*i/n for a0,a1 in zip(start,end)]
  stand=place(x,y,z,a)
  base=support((x,y,z));alt=ray((x,y,z+.4),(0,0,1),8.0)
  width=[]
  lateral=V((-sin(a),cos(a),0))
  for h in [.081,.142,.278,.456,.732,.805,1.014,1.205,1.37,1.49,1.62,1.737,1.785]:
   lr=[ray((x,y,z+h),lateral*sign,2.5)[:2]for sign in (-1,1)]
   width.append([rr(lr[0][0]+lr[1][0]),h,*lr])
  samples.append(dict(station=i,body=stand,ground=base,nearest=min(width),upper=alt))
 data['walking'][label]=samples
for n in ('inn_front','inn_side','inn_wide','inn_reverse','inn_wash','kitchen_front','kitchen_fire','kitchen_reverse','hall_front','loft_wide'):
 c=sc.objects.get(n)
 if c is None:continue
 eye=c.matrix_world.translation;ori=c.matrix_world.to_quaternion();fr=c.data.view_frame(scene=sc)
 views=[];xs=[v.x for v in fr];ys=[v.y for v in fr]
 for i in range(33):
  for j in range(19):
   xx=min(xs)+(max(xs)-min(xs))*(i+.5)/33;yy=min(ys)+(max(ys)-min(ys))*(j+.5)/19
   d,nm,pt=ray(eye,ori@V((xx,yy,fr[0].z)),64)
   views.append((d,nm,i,j))
 targets=[]
 for label,xyz in [('bucket',(7.804,-20.041,1.321)),('lintel',(3.4,-12.918,3.101)),('stove',(-10.229,-1.611,.845)),('table',(1.728,-6.204,.81))]:
  axis=V(xyz)-eye;p=ori.inverted()@axis
  u=(p.x*fr[0].z/p.z-min(xs))/(max(xs)-min(xs));v=(p.y*fr[0].z/p.z-min(ys))/(max(ys)-min(ys))
  if p.z<0 and 0<u<1 and 0<v<1:targets.append([label,rr(u),rr(v),rr(axis.length),ray(eye,axis,axis.length+.2)])
 data['lens'][n]=dict(eye=v3(eye),body=near(eye),count=len(views),nearest=min(views),underHalf=sum(v[0]<.5 for v in views),underOne=sum(v[0]<1 for v in views),sky=sum(not v[1]for v in views),dominant=collections.Counter(v[1].split('.')[0]for v in views).most_common(18),targets=targets)

data['detour']={}
for lane,route in [('blocked',[(-2.544,-39.631),(-4.051,-42.256),(-4.426,-44.9)]),('detour',[(-2.544,-39.631),(-2.94,-42.256),(-3.27,-43.4),(-4.426,-44.9)]),('offset',[(-2.544,-39.631),(-3.357,-42.029),(-3.516,-43.059),(-4.426,-44.9)])]:
 rows=[];turns=[]
 for p,r in zip(route,route[1:]):
  yaw=atan2(r[1]-p[1],r[0]-p[0]);N=math.ceil(math.dist(p,r)/.04)
  for i in range(N+1):
   x,y=[q+(s-q)*i/N for q,s in zip(p,r)]
   floor=support((x,y,0),.081,.105)
   z=min(.02,floor[0] or 0.)
   pp=[place(x,y,z,yaw+j*pi) for j in [0,1]]
   camera=[(h,*near((x,y,z+h),1.5)) for h in (1.24,1.56,1.78)]
   rows.append(dict(xy=[x,y],poses=pp,floor=floor,camera=camera,head=ray((x,y,z+.34),(0,0,1),7)))
  turns.extend([place(*r,0,yaw+i*pi/18) for i in range(36)])
 data['detour'][lane]=dict(rows=rows,turns=turns)
 print('DETOUR',lane,len(rows),sum(bool(p['contact'] or p['missing'])for v in rows for p in v['poses']),sum(bool(p['contact'] or p['missing'])for p in turns),min(y[1]for v in rows for y in v['camera']),flush=True)
