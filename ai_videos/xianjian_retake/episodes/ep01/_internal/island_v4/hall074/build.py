from pathlib import Path
import bpy,sys,json
w=Path(__file__).resolve().parent
p=(w.parent/'inn056/motion/pose.py').read_text('utf8')
exec(p[:p.index('scenePath=')])
scenePath=w.parent/'inn056/hall.blend'
meta=json.loads(scenePath.with_suffix('.json').read_bytes())
exec(p[p.index('assert hashlib'):p.index('if hall:\n for i in range(25)')])
s.frame_end=216
s.render.use_overwrite=True
s.display.render_aa='8'
for o in list(bpy.data.objects):
 if o.type=='MESH' and (o.name=='Return' or o.location.x>2.35 or (o.location.y>5 and o.scale.z>.45 and o.location.x>-1.3 and o.location.x<0)):bpy.data.objects.remove(o,do_unlink=True)
box('Lintel',(2.45,1.12,2.4),(.86,.85,.146),'877562')
box('Room',(3.22,.6,1.45),(.04,2.2,1.45),'67564D')
box('RoomFloor',(2.5,.5,-.055),(.82,2.1,.052),'A28972')
box('Jamb',(2.38,1.95,1.15),(.74,.046,1.15),'756452')
box('Leaf',(2.38,.29,1.15),(.74,.048,1.15),'806552')
for i in range(33):box('floor seam',(0,-4+i*.36,.0002),(1.66,.002,.0005),'BEB09C')
for begin,end in [(-4.7,.23),(2,7.64)]:
 for i in range(1,int((end-begin)/.16)+1):
  y=begin+i*.16
  box('lattice',(1.58,y,1.57),(.014,.011,.71),'917258')
  for z in (1.02,2.12):box('key',(1.57,y-.04,z),(.01,.042,.011),'917258')
  if i%5==0:box('beam',(1.551,y,1.23),(.041,.041,1.23),'866856')
 for z in [.05,.76,.86,1.16,2,2.29]:box('rail',(1.565,(begin+end)/2,z),(.023,(end-begin)/2,.015 if z>1 else .035),'917258')
for i in range(8):
 y=i*1.5-3
 box('rafter',(0,y,2.72),(1.68,.083,.1),'876A55')
box('roof',(0,1,3),(1.7,7,.08),'B49A7F')
for i in range(5):
 box('panel',(-1.4+i*.72,7.46,1.4),(.034,.04,1.4),'765A49')
for z in [.2,1,2.34]:box('panel',(0,7.46,z),(1.65,.042,.027),'765A49')
for i in range(7):box('baluster',(-3.88,2+i*.78,.75),(.05,.048,1.55),'98836C')
for z in [.35,.9,2.2]:box('distant',(-3.89,3,z),(.05,5,.05),'AA8C76')
def camera(n,eye,target,lens):
 cam=bpy.data.objects.new(n,bpy.data.cameras.new(n));s.collection.objects.link(cam);cam.data.lens=lens
 cam.location=V(eye);cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler();return cam
cam=camera('HallAct01',(-1.29,-3.92,1.51),(-.19,0,1.12),32)
wide=camera('master',(-1.39,-4.33,1.55),(.12,.2,1.24),22)
s.camera=cam
exec(p[p.index('pal='):p.index('def walk(')])
pal.update({1:('D4B89A','674A39','F7E8D3'),2:('884462','6A4334','F1C1A8'),3:('302E39','702F39','E8D9C3'),4:('446081','324867','95B6D0'),5:('407870','355959','A8C5BE')})
# The two routes share a doorway but separate inside. Each foot is pinned between successive ground contacts.
locs=[(),(-1.256,-.92),(-.595,-.85),(.786,-1.24),(.579,.10),(.253,.99)]
moves={4:(1.92,4.23,[(.579,.10),(.61,.41),(.97,.80),(1.49,.98),(2.06,1.05),(2.55,.87),(2.85,.65)]),5:(3.06,5.58,[(.253,.99),(.455,1.20),(.82,1.41),(1.43,1.53),(2.03,1.52),(2.62,1.25),(2.8,.74)])}
def track(n,t):
 a,b,pts=moves[n];k=len(pts)-1
 z=min(k,max(0,(t-a)*k/(b-a)));j=min(k-1,int(z));u=z-j
 x,y=[V((*pts[v],0)) for v in (j,j+1)]
 p0=(y-V((*pts[max(j-1,0)],0)))*.5 if j else V()
 p1=(V((*pts[min(j+2,k)],0))-x)*.5 if j<k-1 else V()
 return x.lerp(y,smooth(u))+p0*u*(1-u)**2-p1*u*u*(1-u),z
def gait(n,t,j,angle):
 a,b,pts=moves[n];k=len(pts)-1
 z=(t-a)*k/(b-a);i=floor((z-(j+1)/2)/2)*2+(j+1)/2
 def land(v):
  t0=a+min(k,max(0,v))*(b-a)/k
  az=orient(n,t0) if v>0 else (-13 if n==4 else -43)
  return track(n,t0)[0]+right(az)*j*.115,az
 p0,r0=land(i-.5);p1,r1=land(i+1.5);u=max(0,min(1,z-i))
 return p0.lerp(p1,smooth(u))+Z*(.081+.091*sin(pi*u)),yaw(r0+(r1-r0)*smooth(u)+j*5)
def orient(n,t):
 return curve(t,[(0,-37),(.82,-46),(1.45,-22),(1.86,-6),(2.56,115),(2.86,124),(3.5,93),(4.21,24)]) if n==4 else curve(t,[(0,-59),(.62,-40),(1.72,-50),(2.4,-29),(2.91,-6),(3.68,112),(4.12,99),(4.82,78),(5.57,26)])
def person(n,t):
 global actor
 actor='C'+str(n);main,dark,trim=pal[n];old=False
 size={1:.995,2:.911,3:1.025,4:.976,5:.983}[n]
 base=V((*locs[n],0));breath=.006*sin(3.45*t+n);bend=0;arms={};stride=0
 if n==1:
  angle=51+9*env(t,.4,1,2.3,3.5)+6*ramp(t,4.4,5.47)
  look=curve(t,[(0,86),(.73,91),(1.63,92),(2.08,117),(3.76,112),(4.49,101),(5.33,92)])
  tilt=4+13*env(t,.25,.79,1.25,1.9)+6*ramp(t,4.9,5.62)
  bend=6*env(t,.11,.66,1.13,1.88)+2*ramp(t,4.9,5.5)
  look+=9*env(t,6.24,6.77,7.03,7.6)+16*ramp(t,8.48,9.15)
  tilt+=8*env(t,6.4,6.81,6.87,7.37)-6*ramp(t,7.54,8.38)
  bend+=4*env(t,6.45,6.86,6.97,7.41)
 elif n==2:
  angle=curve(t,[(0,-47),(.8,-65),(1.2,-58),(1.94,51),(2.48,85),(3.84,69),(4.57,50),(5.41,-51)])
  look=curve(t,[(0,-88),(.76,-84),(1.05,-80),(1.69,89),(2.28,117),(2.95,133),(3.6,113),(4.45,102),(5.14,-85),(6,-90)])
  tilt=-6+10*env(t,.18,.42,.48,.85)+10*env(t,1.59,2,2.14,2.64)-4*ramp(t,4.8,5.6)
  bend=8*env(t,-.5,.3,.93,1.46)+6*env(t,1.5,2,2.4,3.18)
  arms[-1]=(-.38,.375,.008,env(t,1.46,2.34,3.01,4.13))
  angle+=curve(t,[(0,0),(5.72,0),(6.49,29),(6.96,26),(7.86,3),(8.32,6),(8.68,63),(9.12,151)])
  look+=curve(t,[(0,0),(5.79,0),(6.33,95),(6.53,118),(6.86,106),(7.39,0),(8.39,0),(8.66,104),(9.08,221)])
  tilt+=13*env(t,5.93,6.37,6.81,7.33)+13*ramp(t,8.26,8.84)
  bend+=5*env(t,5.56,5.94,6.04,6.58)
  arms[1]=(.401,.25,-.218,env(t,6.03,6.58,6.79,7.43))
  base+=V((.026,.088,0))*ramp(t,8.53,9.14)
 elif n==3:
  angle=curve(t,[(0,-52),(1.48,-61),(2.43,-52),(3.6,-67),(4.21,-69),(5.42,-85),(6.48,-77),(7.15,-74),(7.84,-79),(8.94,-65)])
  look=curve(t,[(0,-92),(.5,-87),(1.14,-81),(2.13,-94),(2.91,-131),(3.62,-120),(4.11,-125),(5.24,-145),(5.72,-143),(6.22,-107),(6.69,-104),(7.59,-111),(8.14,-108),(8.72,-92),(9.05,-91)])
  tilt=3+6*env(t,1.82,2.15,2.25,2.8)-3*env(t,3.02,3.48,3.61,4.46)+7*env(t,5.74,6.29,7.49,8.59)+6*env(t,6.52,6.86,6.94,7.43)
  bend=2*env(t,1.7,2.18,2.44,3.04)+3.8*env(t,5.84,6.64,7.22,8.28)+1.7*ramp(t,8.54,9)
  arms[1]=(.225,.142,-.519,env(t,5.02,5.82,6.41,7.26))
 else:
  angle=orient(n,t);base,z=track(n,t)
  stride=-cos(z*pi)*min(1,z,6-z)
  if n==4:
   look=curve(t,[(0,-56),(.33,-72),(.99,-45),(1.49,-28),(1.71,-19),(2.23,125),(2.72,122),(3.5,80),(4.23,22)])
   tilt=4+10*env(t,.88,1.26,1.47,1.95)+8*env(t,2.19,2.58,2.73,3.21)
   arms[1]=(.144,.22,-.39,env(t,-1,0,1.55,2.23))
  else:
   look=curve(t,[(0,-69),(.59,-80),(1.07,-36),(1.84,-45),(2.49,-9),(2.78,-21),(3.34,119),(3.95,97),(4.62,69),(5.58,23)])
   tilt=1+6*env(t,1.46,1.95,2.32,2.71)+10*env(t,3.5,3.87,4.14,4.77)
   arms[-1]=(-.12,.296,-.356,env(t,.24,.91,2.85,3.47))
  bend=5*env(t,moves[n][0]-.26,moves[n][0]+.38,moves[n][1]-.53,moves[n][1])
 r=right(angle);f=fw(angle);rot=yaw(angle)
 shift=[0,-.024*env(t,0,.74,1.42,2.09),-.036+.068*env(t,1.2,2.2,4.11,5.27),.056*env(t,1.63,2.55,4.46,6.25)-.043*env(t,5.9,6.93,7.45,8.28)-.026*ramp(t,8.38,9.02),-.04*env(t,.12,.89,1.47,2.16),.049*env(t,.42,1.13,2.06,3.28)][n]
 hips=base+X*shift+Z*(.882*size+breath-.034*abs(stride))
 torso=(Z+f*tan(radians(bend))).normalized();tr=Z.rotation_difference(torso)@rot
feet="""   if n in moves:foot,shoe=gait(n,t,j,angle)
   else:
    foot=base+Z*.081+right({1:51,2:0,3:-58}[n])*.129*j+fw({1:51,2:0,3:-58}[n])*j*.055
    shoe=yaw(angle*.62+j*14)
   knee=joint(hip,foot,f,.414*size)
"""
exec((Path(__file__).read_text('utf8').split('def person(n,t):')[1].split('feet="""')[0].join(['def person(n,t):',''])+p[p.index(' shoulder=hips+'):p.index('   foot=base+')]+feet+p[p.index("  limb('thigh"):p.index('def animate(')]).replace("if n==1:\n  a=shoulder+r*.129","if n==1:\n  a=shoulder-r*.129").replace("dark if n!=4 else '3F6082'","'2E2B32' if n==3 else '3F6082' if n==4 else dark").replace("dark if n!=4 else '467EAC'","'39353B' if n==3 else '467EAC' if n==4 else dark").replace('a+f*.135-Z*.179,(.064,.028,.22)', 'a+f*.154-Z*.122,(.088,.029,.171)').replace("if old or n==3:", """if n==1:
  headpart('tail',(0,.151,.003),(.042,.041,.158),hc,cloth)
 if n!=3:
  speak=sum(env(t,b-.065,b,b+.034,b+.103) for b in [.10,.32,.57,.84,1.06,1.45,1.83,2.01,2.22,2.48,2.71,2.94,3.17,5.76,5.99,6.32,6.49,6.68,6.88,7.05,7.62,7.84,8.03,8.21,8.4]) if n==2 else 0
  headpart('mouth',(0,-.1,-.066),(.025,.009,.003+.012*speak),'995B52')
 if old or n==3:""").replace("shape('contact'+sign,V((foot.x,foot.y,.002)),(.097,.179,.002)", "shape('contact'+sign,V((foot.x,foot.y,.002)),(.069,.126,.002)").replace("j*.251,.089+.204*j*stride,-.534","j*.247,.075+.167*j*stride,-.563"))
def still(k,name):
 s.frame_set(k+1);s.render.filepath=str(w/(name+'.png'));bpy.ops.render.render(write_still=True)
if 'full' in args:frames=range(1,217)
else:frames=[1,35,55,69,75,83,101,136]
for fr in frames:
 for n in range(1,6):person(n,(fr-1)/24)
s.frame_set(1)
bpy.context.view_layer.update()
if 'full' in args:
 bpy.ops.wm.save_as_mainfile(filepath=str(w/'hall_review.blend'))
 s.frame_end=216
 bpy.ops.render.render(animation=True)
else:
 for fr in frames:still(fr-1,'k'+str(fr))

