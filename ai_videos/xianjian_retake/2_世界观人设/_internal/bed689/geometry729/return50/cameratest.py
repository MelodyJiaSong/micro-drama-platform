"""保存机位核准与16:9横幅取样。仅测静态锥体、机身和视线，不渲染图像。"""
data={'views':{},'extra':{},'rig':{},'sensor':'36 mm horizontal 16:9, body radius 0.16 m'}
for room,r in m.items():
 ref=B/rev/(key+'_'+(''if room=='bed'else room)+'views.json')
 specs=load(ref) if ref.exists() else r['views']
 data['views'][room]={};data['extra'][room]={}
 for label,w in dict(specs,**r['views']).items():
  dest=(data['views']if label in r['views'] else data['extra'])[room]
  obj=sc.objects.get(w['camera'])
  if obj is None:dest[label]=None;continue
  M=obj.matrix_world;eye=M.translation;ori=M.to_quaternion();fwd=ori@V((0,0,-1));fwd.normalize()
  fit=obj.data;dist=math.dist(eye,w['eye'])
  target=V(w['target']);along=(target-eye);depth=along.length
  dx=rr((along-fwd*depth).length)
  ortho=fit.type=='ORTHO'
  err=rr(abs(fit.ortho_scale-w['span'])) if ortho and w.get('span') else rr(abs(fit.lens-w['lens']))
  hit=ray(eye,fwd,depth+.5)
  fr=fit.view_frame(scene=sc)
  x0,x1=min(t.x for t in fr),max(t.x for t in fr)
  y0,y1=min(t.y for t in fr),max(t.y for t in fr)
  tests=[]
  for u in range(1,18):
   for v in range(1,10):
    plane=V((x0+(x1-x0)*u/18,y0+(y1-y0)*v/10,fr[0].z))
    if ortho:p=eye+ori@V((plane.x,plane.y,0));vec=fwd
    else:p=eye;vec=ori@plane.normalized()
    tests.append(ray(p,vec,min(28,depth+9))[:2])
  dest[label]=dict(camera=obj.name,type=fit.type,eye=v3(eye),aim=v3(target),eyeDelta=rr(dist),targetDelta=dx,lensOrScaleDelta=err,body=near(eye),clip=rr(fit.clip_start),axis=hit,frameNearest=min(tests),underHalf=sum(d<.5 for d,n in tests),underQuarter=sum(d<.25 for d,n in tests),far=sum(d>min(28,depth+9)-.005 for d,n in tests),nearestLabels=collections.Counter(n for d,n in tests if d<.5),seen=collections.Counter(n.split('.')[0] for d,n in tests).most_common(7))
def rig(x,y,z,yaw,name):
 wide=name in ('wide','reverse')
 lens,dist,at,eh,heights=(18,2.13,.93,1.45,[.085,.79,1.39,1.64,1.757])if wide else (35,2.042,1.26,1.54,[.798,1.131,1.387,1.56,1.763])if name=='medium' else (50,1.487,1.541,1.563,[1.334,1.46,1.626,1.76])
 q=V((x,y,z))
 eye=q+V((cos(yaw)*dist,sin(yaw)*dist,eh))
 target=q+V((0,0,at));right=V((-sin(yaw),cos(yaw),0))
 d,n=near(eye,.8)
 if d<.165:return None
 axes=(target-eye).to_track_quat('-Z','Y').inverted();margins=[];rays=0
 for h in heights:
  width=.105 if h>1.5 else .281 if h>=1.1 else .191
  for off in [-width,0,width]:
   loc=q+V((0,0,h))+off*right
   local=axes@(loc-eye)
   edge=max(abs(local.x*2*lens/36/local.z),abs(local.y*2*lens/20.25/local.z))
   if edge>.99:return None
   margins.append(1-edge)
   face=loc-eye
   if ray(eye,face,face.length-.018)[1]:return None
   rays+=1
 return dict(eye=v3(eye),aim=v3(target),lens=lens,headMargin=rr(d-.16),nearest=n,frameMargin=rr(min(margins)),visible=rays)
for title,p in {
 'cook':(-8.65,-3.12,0),'backKitchen':(-13.534,-4.2,0),'cookDoor':(-10.501,-8.55,0),'wellReverse':(7.93,-19.52,0),'outerTree':(-11.77,-14.36,0),'east':(13.69,-16.03,0),'south':(10.95,-26.58,0),'southEnd':(6.41,-39.471,0),'eastEnd':(18.348,-16.03,0),'southTurn':(10.95,-39.471,0),'wellJunction':(9.978,-18.668,0),'inn':(3.4,-17.94,0),'hall':(3.4,-8.68,0),'counter':(-3.92,-8.46,0),'loft':(-5.6,-1.243,3.6),
 'loftWest':(-7.59,-1.243,3.6),'loftMiddle':(.355,-1.243,3.6),'loftBed':(7.75,-1.31,3.6),
 'kitchen':(-10.501,-3.1,0),'lower':(-11.17,3.159,0),'annex':(-4.168,3.244,0),
 'sickbed':(1.52,2.25,0),'bed':(7.75,2.674,3.6),'store':(9.63,2.691,0),'west':(-6.135,3.65,3.6),'middle':(1.02,3.502,3.6),
 'lowerDoor':(-13.239,-.1,0),'annexDoor':(-4.15,-.192,0)}.items():
 readings=[]
 for k in range(72):
  t=k*pi/36
  shots={k:rig(*p,a,k)for k,a in [('wide',t),('reverse',t+pi),('medium',t),('close',t)]}
  count=sum(bool(x)for x in shots.values())
  if count==0:continue
  if readings and count<max(x[0]for x in readings):continue
  stat=place(*p,t)
  if stat['missing'] or stat['contact']:continue
  readings.append((count,min(q['headMargin']for q in shots.values()if q),t,shots,stat))
 if readings:
  cnt,margin,t,shots,stat=max(readings)
  data['rig'][title]=dict(angle=rr(t),body=stat,count=cnt,shots=shots)
 else:data['rig'][title]=dict(count=0,xyz=p)

