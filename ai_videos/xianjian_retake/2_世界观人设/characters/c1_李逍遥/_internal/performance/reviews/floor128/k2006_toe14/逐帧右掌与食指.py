from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核表面.py').read_text('utf8').split('def ext_measure(')[0])
def deg(x,y):return math.degrees(math.acos(np.clip(unit(x)@unit(y),-1,1)))
def rotdeg(a,b):return math.degrees(math.acos(np.clip((np.trace(a.T@b)-1)/2,-1,1)))
def orient(t):
    send=curve(t/50,fields['send']);turn=curve(t/50,fields['turn'])
    low=gate(31,45,51,66,t)
    s=gate(28,39,52,69,t)
    pitch=2.315*s-math.atan(.72*send)*(1-s)
    k=.96*gate(27,34,39,45,t)+.98*gate(55,62,64,70,t)-.82*gate(30,36,39,46,t)
    v=unit(np.array([-k,-sin(pitch),cos(pitch)]))
    facing=rot(y=-7-2*turn+9*send-6*low)@np.array([-1.,0,.08])
    r=facing-v*(v@facing);z=unit(r);x=unit(np.cross(v,z))
    return face@np.stack([x,v,z],axis=1),float(np.linalg.norm(r))
old=u.parent/'k2006_toe13'
def read(p):return list(csv.DictReader(p.read_text('utf8').splitlines(),delimiter='\t'))
om=read(pub.parent/'toe13/motion.tsv')
ow=read(old/'右腕轨迹.tsv')
def out(name,headers,rows):
 with (u/name).open('x',encoding='utf8',newline='') as f:
  wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(headers.split())
  wr.writerows([[round(float(v),6) if isinstance(v,(float,np.floating)) else v for v in r] for r in rows])
data=[]
prev=None
for i,(l,m,oldm) in enumerate(zip(limbs,motion,om)):
    aa,hh=arm('R',i)
    kn=hh['distal0'][0].mean(axis=0);tip=hh['distal0'][-1].mean(axis=0)
    check=kn+unit(tip-kn)*.039
    palmline=hh['palm'][-1].mean(axis=0)-hh['palm'][0].mean(axis=0)
    r,z=orient(i)
    assert deg(r[:,1],palmline)<.00001
    assert abs(np.linalg.det(r)-1)<1e-10
    w=xyz('RW');f=vec(m,'fingertip')
    w0=vec(oldm,'rightWrist');f0=vec(oldm,'fingertip')
    assert np.max(abs(w-w0))==0
    er=np.linalg.norm(check-f)*1000
    if prev is None:prev=(r,w,f,f0)
    prevR,prevW,prevF,prevO=prev
    data.append([i,(w[1]-prevW[1])*1000,(f0[1]-prevO[1])*1000,(f[1]-prevF[1])*1000,float(ow[i]['palm_step_deg']),deg(r[:,1],prevR[:,1]),rotdeg(prevR,r),deg(f0-w,prevO-prevW),deg(f-w,prevF-prevW),np.linalg.norm(f-prevF)*1000,er,z,round(float(ground[i]['Rhand'])*1000,5)])
    prev=r,w,f,f0
head='U wrist_dy_mm old_tip_dy_mm tip_dy_mm old_palm_axis_deg palm_axis_deg palm_rotation_deg old_wrist_tip_deg wrist_tip_deg tip_shift_mm tip_error_mm projection_norm Rhand_floor_mm'
out('逐帧右掌与食指.tsv',head,data)
print('key frames')
for i in [33,34,35,41,42,43,54,55,56,64,65,66]:
 print(i,*(round(float(v),4) for v in data[i][1:]))
for n,k in enumerate(head.split()[4:],4):print(k,'max',max((round(float(r[n]),5),r[0]) for r in data),'min',min((round(float(r[n]),5),r[0]) for r in data))
fine=[]
for unitstep in [5,50]:
 last=None
 for j in range(81*unitstep+1):
  t=j/unitstep
  o,n=orient(t)
  if last is None:last=o
  fine.append([unitstep,t,deg(last[:,1],o[:,1]),rotdeg(last,o),n]);last=o
 sub=[r for r in fine if r[0]==unitstep]
 print('sampling',1/unitstep,'min projection',min((r[4],r[1]) for r in sub))
 for a,b in [(0,81),(33,34),(41,42),(54,55),(64,65)]:
  sel=[r for r in sub if a<r[1]<=b]
  print('step',a,b,'max axis',max((r[2],r[1]) for r in sel),'max 3d',max((r[3],r[1]) for r in sel))
out('小数帧转向复算.tsv','samplesPerFrame U axis_step_deg rotation_step_deg projection_norm',fine)
