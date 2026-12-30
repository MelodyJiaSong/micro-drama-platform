  log[n+'goal']=list(target)
  if n=='r':log['axis']=list(bladeaxis)
 log.update(root=list(hip),pelvis=list(hiprot),torso=list(chest),face=list(head))
 return log
def smooth(xs,seconds):
 a=np.array(xs,dtype=float);sd=seconds*fps;radius=math.ceil(sd*3.85)
 w=np.exp(-np.arange(-radius,radius+1)**2/(2*sd**2));w/=w.sum()
 if a.ndim==1:return np.convolve(np.pad(a,[radius,radius],mode='edge'),w,mode='valid')
 return np.stack([smooth(y,seconds)for y in a.T],axis=1)
def unit(a):return a/np.linalg.norm(a,axis=1)[:,None]
def prepare():
 global path,hQ,spineQ,faceQ,goalVectors,cOffsets,weapon,legs
 legs=[{n:footprint(j/fps,n)for n in 'lr'}for j in range(N)]
 samples=[estimate(j/fps,j+1)for j in range(N)]
 def field(k,dt):return smooth([r[k]for r in samples],dt)
 hQ=unit(field('pelvis',.078));spineQ=unit(field('torso',.074));faceQ=unit(field('face',.093))
 path=field('root',.107)
 # The pelvis travels through each stride instead of stopping at every plant.
 # Reserve a small bend in BOTH legs, even while crossing between support feet.
 centers={n:np.array([tuple(fr[n][0]-Q(hQ[j])@(rest[n+'3'][0]-rest['body'][0]))for j,fr in enumerate(legs)])for n in 'lr'}
 for _ in range(4):
  for n,p in centers.items():
   delta=path[:,:2]-p[:,:2]
   path[:,:2]-=delta*np.maximum(0.,1-.478/np.maximum(.001,np.linalg.norm(delta,axis=1)))[:,None]
  path[:,:2]=smooth(path[:,:2],.047)
 caps=np.stack([p[:,2]+np.sqrt(np.maximum(.18,(bone_size(n+'3')+bone_size(n+'4')-.019)**2-np.sum((path[:,:2]-p[:,:2])**2,axis=1)))for n,p in centers.items()]).min(axis=0)
 z=path[:,2]-.006
 # Broad anticipation of a deep plant, not a hard one-frame vertical correction.
 for _ in range(5):
  z-=smooth(np.maximum(0,smooth(z,.034)-caps+.002),.055)*1.22
 path[:,2]=smooth(z,.04)
 print('leg reach overshoot',max(path[:,2]-caps),flush=True)
 cOffsets={n:field(n+'clav',.064)for n in 'lr'}
 goalVectors={n:field(n+'goal',.058 if n=='r'else .09)for n in 'lr'}
 weapon=unit(field('axis',.040))
def actor(t,f):
 i=f-1
 hip=V(path[i]);pelvis=Q(hQ[i]);chest=Q(spineQ[i]);back=pelvis.slerp(chest,.47)
 rb=rest['body'][0];spine=hip+pelvis@(rest['back'][0]-rb)
 sternum=spine+back@(rest['chest'][0]-rest['back'][0])
 def top(p):return sternum+chest@(p-rest['chest'][0])
 neck=top(rest['head'][0])
 for k,h,q in [('body',hip,pelvis),('back',spine,back),('chest',sternum,chest),('head',neck,Q(faceQ[i]))]:
  segment(k,h,h+Z,f,q)
 log=dict(f=f,hip=list(hip),neck=list(neck),limbDelta=[])
 for n,sg in [('l',1),('r',-1)]:
  ankle,turn,lift=legs[i][n];start=hip+pelvis@(rest[n+'3'][0]-rb)
  pole=V((1,.29 if n=='l'else -.57,0)).lerp(turn@V((0,-1,0)),.52)
  knee=hinge(start,ankle,bone_size(n+'3'),bone_size(n+'4'),pole)
  segment(n+'3',start,knee,f);segment(n+'4',knee,ankle,f);segment(n+'5',ankle,ankle+X,f,turn)
  log[n+'sole']=[ankle.x,ankle.y,lift];log[n+'knee']=list(knee)
  clav=top(rest[n+'0'][0])
  shoulder=clav+V(cOffsets[n][i]).normalized()*bone_size(n+'0')
  segment(n+'0',clav,shoulder,f)
  d=V(goalVectors[n][i]);a=bone_size(n+'1');b=bone_size(n+'2')
  axis=d.normalized();reach=a+b-.012
  arm=d.length;extent=.5*(arm+reach-sqrt((arm-reach)**2+.026**2))
  wrist=shoulder+axis*extent
  # A down-and-out elbow pole follows the ribs. Transport the previous pole near singular directions.
  guide=(chest@rot(-90))@V((-.51,sg*.864,-.89))
  hint=guide-axis*axis.dot(guide)
  if n in lastpole:
   prev=lastpole[n]-axis*lastpole[n].dot(axis)
   if prev.length>.15:
    hint=prev.normalized().lerp(hint.normalized(),min(.39,.38*hint.length))
  lastpole[n]=hint.normalized()
  elbow=hinge(shoulder,wrist,a,b,lastpole[n])
  segment(n+'1',shoulder,elbow,f);segment(n+'2',elbow,wrist,f)
  log[n+'elbow']=list(elbow);log[n+'wrist']=list(wrist)
  log['limbDelta']+=[abs((wrist-elbow).length-b),abs((ankle-knee).length-bone_size(n+'4'))]
  if n=='r':
   grip=wrist+(wrist-elbow).normalized()*.044
   ax=V(weapon[i]);across=V((-.25,1.,.24))
   # Use the cutting plane, rather than a vertical up-vector, through the overhead arc.
   if ax.y>.57:across.x-=1.33*ease((ax.y-.57)/.3)
   tangent=across.cross(ax).normalized()
   normal=ax.cross(tangent).normalized()
   def align():return Matrix((tangent,normal,ax)).transposed().to_quaternion()
   # Limit the cutting edge gradually as it approaches the ground.
   for k in range(3):
    worst=(grip+ax*1.094+tangent*.13).z
    if worst>.24:break
    ax.z+=(.109+.131*math.exp((worst-.24)/.131)-worst)/1.094
    ax.normalize();tangent=across.cross(ax).normalized();normal=ax.cross(tangent).normalized()
   point(blade,f,grip,align())
   edge=grip+ax*.532
   log['edge']=list(edge);log['tip']=list(grip+ax*1.094+tangent*.13);log['grip']=list(grip)
 frame_log.append(log)
 return edge
