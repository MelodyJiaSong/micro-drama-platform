from pathlib import Path
from math import *
from mathutils import Vector as V,Quaternion as Q
import bpy,sys,json,hashlib
w=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:];site=args[0];hall=site=='hall'
scenePath=w.parent/(site+'.blend')
meta=json.loads((w.parent/(site+'.json')).read_bytes())
assert hashlib.sha256(scenePath.read_bytes()).hexdigest()==meta['layoutSha256']
bpy.ops.wm.open_mainfile(filepath=str(scenePath))
s=bpy.context.scene
s.timeline_markers.clear()
for o in list(bpy.data.objects):
 if o.type=='MESH' and o.name.startswith(('s2_','s3_')):bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.fps=24;s.frame_start=1 if hall else 371;s.frame_end=370 if hall else 874
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=10
s.display.render_aa='8'
sh=s.display.shading
sh.color_type='OBJECT';sh.light='STUDIO';sh.show_specular_highlight=False
sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='BOTH'
sh.curvature_ridge_factor=.65;sh.curvature_valley_factor=1.3
sh.cavity_ridge_factor=.44;sh.cavity_valley_factor=1.1
s.display.matcap_ssao_distance=.63
s.display.matcap_ssao_samples=10
s.world.color=(.76,.81,.84)
s.view_settings.view_transform='Standard'
s.render.filepath=str(w/'frames/')+'/'
bpy.context.preferences.filepaths.save_version=0
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0));I=Q((1,0,0,0))
def yaw(a):return Q(Z,radians(a))
def pitch(a):return Q(X,radians(a))
def right(a):return yaw(a)@X
def fw(a):return yaw(a)@(-Y)
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def ramp(t,a,b):return smooth((t-a)/(b-a))
def env(t,a,b,c,d):return ramp(t,a,b)*(1-ramp(t,c,d))
def curve(t,points):
 for (t0,v0),(t1,v1) in zip(points,points[1:]):
  if t<=t1:return v0+(v1-v0)*ramp(t,t0,t1)
 return points[-1][1]
def rgb(c):
 return tuple(((int(c[j:j+2],16)/255+.055)/1.055)**2.4 for j in (0,2,4))+(1,)
for o in bpy.data.objects:
 if o.type!='MESH':continue
 x=o.color[0]**.45
 o.color=rgb('E6E1D6' if x>.91 else 'D7D3C9' if x>.8 else 'B9B5A9' if x>.72 else 'A29C93' if x>.6 else '857D72')
 if o.name in ('P1','P2'):o.color=rgb('89725B')
 if o.name.startswith('Stone'):o.color=rgb('B0B0A8')
 if o.name in ('T1','D1','D2'):o.color=rgb('AA9074')
 if o.name in ('Hall','Corridor'):o.color=rgb('E4DFD3')
 if o.name.startswith('Ring'):o.color=rgb('56483C')
 if o.name=='Yard':o.color=rgb('EAE6DA')
 if not hall and o.location.y>3.2 and o.location.x<-.45 and o.scale.z>.3 and o.name.startswith('orb'):o.color=rgb('ABC4AC')
 if o.name=='Return':o.color=rgb('C3BCB0')
def lathe(name,levels,steps=20):
 v=[];f=[]
 for z,rad in levels:
  for j in range(steps):
   ang=j*2*pi/steps;v.append((cos(ang)*rad,sin(ang)*rad,z))
 for h in range(len(levels)-1):
  for j in range(steps):
   x=h*steps+j;y=h*steps+(j+1)%steps
   f.append((x,y,y+steps,x+steps))
 f+=[tuple(reversed(range(steps))),tuple(range(len(v)-steps,len(v)))]
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 for p in m.polygons:p.use_smooth=True
 return m
ball=lathe('round',[(sin(j*pi/14),max(.006,cos(j*pi/14))) for j in range(-7,8)])
cloth=lathe('cloth',[(-1,.88),(-.94,.99),(-.8,1),(.1,.91),(.77,.77),(.94,.68),(1,.52)])
bar=lathe('bevel',[(-1,.87),(-.9,1),(.9,1),(1,.87)])
body=lathe('body',[(-1,.67),(-.88,.77),(-.53,.74),(.12,.85),(.63,1),(.81,.96),(.93,.74),(1,.51)])
face=lathe('face',[(-1,.28),(-.86,.63),(-.37,.89),(.19,1),(.57,.91),(.97,.4),(1,.2)])
cache={};cols={};actor='set';fr=1
def shape(name,p,sz,color,rot=I,mesh=ball):
 key=actor+' '+name
 if key not in cache:
  if actor not in cols:
   col=bpy.data.collections.new(actor);s.collection.children.link(col);cols[actor]=col
  o=bpy.data.objects.new(key,mesh);cols[actor].objects.link(o);o.rotation_mode='QUATERNION';o.color=rgb(color)
  cache[key]=o
 else:o=cache[key]
 if o.rotation_quaternion.dot(rot)<0:rot=-rot
 o.location=p;o.scale=sz;o.rotation_quaternion=rot
 if actor!='set':
  for field in ('location','rotation_quaternion','scale'):o.keyframe_insert(data_path=field,frame=fr)
 return o
def limb(name,a,b,r,col,mesh=ball,l=1.12):
 shape(name,(a+b)*.5,(r,r,(a-b).length*.5*l),col,(b-a).to_track_quat('Z','Y'),mesh)
def box(name,p,sz,col):
 bpy.ops.mesh.primitive_cube_add(size=2,location=p)
 o=bpy.context.object;o.name=name;o.scale=sz;o.color=rgb(col);return o
if hall:
 for i in range(25):box('floor seam',(0,-4+i*.48,.0002),(1.66,.003,.0005),'CBC4B6')
 for i in range(12):
  for x in [-1.95,1.9]:
   if x<0:continue
   y=2.15+i*.31
   box('panel',(1.58,y,1.51),(.018,.014,.78),'A79A8C')
 for h in [.72,1.45,2.31]:box('panel',(1.59,3.9,h),(.025,1.86,.025),'A79A8C')
 for i in range(4):
  box('screen',(-.405+i*.259,3.777,1.3),(.012,.012,1.28),'988979')
 for h in [.71,1.87,2.54]:box('screen',(0,3.76,h),(.55,.018,.018),'988979')
else:
 for j in range(7):
  x=-2.18+j*.25;h=1.0+.33*sin(5*j)
  shape('willow'+str(j),V((x-.10,4,2.97-.6*h)),(.128,.112,.50*h),'94AE9B')
 for i in range(8):box('stone seam',(0,.32-i*.67,.0004),(4.5,.003,.0004),'C2BBAC')
 for i in range(-5,6):box('stone seam',(i*.96+.5,-2.2,.0005),(.003,2.5,.0004),'C2BBAC')
cams={r['index']:bpy.data.objects[r['camera']] for r in meta['shots']}
if not hall:
 o=bpy.data.objects.new('CAM.reaction',bpy.data.cameras.new('reaction'));s.collection.objects.link(o)
 o.location=(-.05,-3.36,1.51);o.rotation_euler=(V((-.74,-.92,1.45))-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.lens=55;cams[0]=o
for start,n in ([(1,1),(104,2)] if hall else [(371,3),(397,0),(451,4),(502,5),(748,6)]):
 marker=s.timeline_markers.new(f'R{n:02}' if n else '原镜 · 逍遥',frame=start);marker.camera=cams[n]
s.camera=cams[1 if hall else 3]
s.frame_set(s.frame_start)
# Actor right, forward and up are rotated together. Limbs use two-bone solutions.
pal={1:('5189C6','356189','CFE9FF'),2:('BB7390','7A4667','F9D6CE'),3:('45526B','273649','B5AD96'),4:('C29449','87642E','EBD695'),5:('5C998F','367068','C4E4DA'),6:('3A957B','216859','96D7BB')}
hair='37343B';skin='F3DDC1';boot='373C46'
def joint(a,b,hint,length):
 diff=b-a;unit=diff.normalized()
 plane=(hint-unit*hint.dot(unit)).normalized()
 return (a+b)*.5+plane*sqrt(max(.0001,length**2-diff.length_squared*.25))
def walk(t,way,dur,start,side):
 # piecewise curve through ground locations; support foot remains still during alternate swing
 def at(u):
  u=max(0,min(1,u));z=u*(len(way)-1);j=min(int(z),len(way)-2);v=z-j
  return V(way[j]).lerp(V(way[j+1]),v)
 count=2 if dur<1.7 else 6
 phase=(t-start)/dur*count
 t0=floor((phase-side)/2)*2+side
 landed=at((t0-0.5)/count)
 dest=at((t0+1.5)/count)
 u=min(1,max(0,phase-t0))
 offset=sin(pi*u)*min(.081,(dest-landed).length*.26)
 return at(phase/count),landed.lerp(dest,smooth(u))+Z*offset,phase
def person(n,t):
 global actor
 actor=f'C{n}'
 main,dark,trim=pal[n]
 male=n!=2;old=n==6
 loc={1:(-.88,-.16),2:(-.11,.23),3:(1.22,-.1),4:(.84,.63),5:(.39,1.17),6:(.895,0)}[n]
 if not hall and n==1:loc=(-.79,-.92)
 base=V((*loc,0));angle={1:68,2:81,3:-67,4:-36,5:-36,6:-62}[n];look=angle;tilt=0;lean=0;steps=None;arms={};bend=0
 breath=sin(3.8*t+n)*.006
 size={1:.985,2:.93,3:1.02,4:.985,5:.975,6:1}[n]
 if hall:
  if n==1:
   angle=68+9*ramp(t,7.7,9.85)+21*env(t,7.55,8.6,8.83,9.9)
   look=curve(t,[(0,64),(1.8,74),(3.9,64),(7,64),(8.74,143),(9.52,89),(13,80)])+sin(t*2)*2
   tilt=5+15*env(t,4.4,4.78,4.86,5.34)+10*env(t,6.3,6.56,6.61,7.28)-9*ramp(t,9.16,9.56)+6*env(t,11.1,11.6,12,12.65)
   bend=7*env(t,4.4,4.85,4.94,5.55)
   for sign in (-1,1):arms[sign]=(.04*sign,.25,-.32,ramp(t,7.65,8.44))
  elif n==2:
   angle=curve(t,[(0,62),(1.2,91),(3.01,85),(4.23,-64),(7.1,-64),(7.94,-186),(10,-184),(10.62,-163),(11.37,-240)])
   look=curve(t,[(0,70),(.93,92),(2.4,89),(3.98,-64),(6.86,-65),(7.7,-190),(9.4,-188),(10.52,-163),(11.18,-240)])
   steps=([(-.11,.23,0),(-.36,1.07,0),(-.65,1.93,0),(-.88,2.87,0),(-.94,3.91,0),(-.92,4.92,0),(-.89,5.96,0),(-.35,6.64,0),(-.05,6.83,0)],4.95,7.47)
   tilt=-5+7*env(t,1,1.4,1.56,2.1)+9*ramp(t,7,7.6)
   arms[-1]=(-.39,.44,-.08,env(t,.34,1.45,2.68,3.76))
   arms[1]=(.24,.38,-.14,env(t,4.54,5.12,5.98,6.97))
   bend=6*env(t,1.05,1.62,1.85,2.76)
  elif n==3:
   look=curve(t,[(0,-75),(1.44,-102),(3.6,-76),(6,-70),(8.33,-123),(9.36,-84),(12.2,-91),(13,-98),(14.62,-82)])
   tilt=1+4*sin(4*t)*env(t,9.2,9.63,14.6,15.18)
   for sign in (-1,1):arms[sign]=(-sign*.08,.25,-.27,1-ramp(t,7.95,9))
   arms[-1]=(-.32,.42,-.17,env(t,12.1,12.85,13.95,14.88)) if t>10 else arms[-1]
  else:
   delay=1.1 if n==4 else 1.86
   path=[(*loc,0),(1.20,.96,0),(1.62,1.15,0),(2.23,1.29,0)] if n==4 else [(*loc,0),(1.03,1.27,0),(1.64,1.38,0),(2.2,1.59,0)]
   angle=-38+150*ramp(t,delay-.68,delay+.22)
   look=-45+153*ramp(t,delay-.82,delay+.07)
   steps=(path,1.33 if n==4 else 1.85,delay)
   tilt=10*env(t,delay-.6,delay-.32,delay-.15,delay+.22)
 elif old:
  lean=-19;angle=-62
  look=curve(t,[(15,-32),(18.9,-32),(19.42,-78),(20.43,-68),(22.6,-55),(24.51,-63),(25.78,-70),(28.84,-69),(30.76,-58),(33.1,-62),(35.5,-68)])
  tilt=curve(t,[(15,24),(16.27,14),(18.88,14),(19.9,-21),(21.5,-15),(22.28,-31),(23,-15),(24.84,-27),(25.7,-20),(28.6,-26),(30.5,-14),(31.65,-23),(33,-29),(34,-11),(35.4,-23),(36.4,-21)])
  arms[1]=(.24,.31,-.32,1)
  arms[-1]=(-.19,.33,-.34,1)
 else:
  if t<19:
   angle=18;look=28+14*ramp(t,16.84,17.48);tilt=3+18*ramp(t,16.96,17.88)
   base.y+=.34*(1-ramp(t,17.35,18.9))
  else:
   angle=curve(t,[(20,61),(21.97,-14),(23.9,-13),(26,47),(28,58),(29.7,28),(31.9,52)])
   look=curve(t,[(20,86),(21.63,-27),(22,2),(23.28,50),(24.56,73),(25.8,103),(28.86,91),(29.86,45),(31.9,88),(35.8,89)])
   tilt=curve(t,[(20,17),(21.7,6),(22.8,7),(23.76,14),(25.55,23),(26.75,17),(28.3,21),(29.65,9),(31.7,19),(34.13,16),(35.85,26),(36.4,20)])
   bend=5*env(t,25.56,26.48,27.8,28.9)+4*ramp(t,34.37,36.29)
   arms[1]=(.26+.18*sin((t-26)*9),.405,-.063,env(t,25.57,25.96,26.77,27.24))
   arms[-1]=(-.37,.36,-.18,env(t,27.45,28.16,28.9,29.33))
   base+=V((-.052,-.07,0))*env(t,20.83,21.76,24.07,26.27)
 r=right(angle);f=fw(angle);rot=yaw(angle);stride=0
 if steps:
  base,_,phase=walk(t,*steps,0)
  if steps[-1]<t<steps[-1]+steps[-2]:stride=sin(phase*pi)
 if old:
  hips=base+Z*.152;torso=V((.401,.016,.916)).normalized();tr=Z.rotation_difference(torso)@rot
 else:
  hips=base+Z*(.882*size+breath-.031*abs(stride));torso=(Z+f*tan(radians(bend))).normalized();tr=Z.rotation_difference(torso)@rot
 shoulder=hips+torso*.512*size
 if old:shoulder.z+=breath
 shape('tunic',(hips+shoulder)*.5,(.216*size,.139*size,.329*size),main,tr,body)
 shape('belt',hips+torso*.115,(.184*size,.127*size,.048),dark,tr,bar)
 shape('robe',hips-torso*(.013 if old else .115),(.224*size,.16*size,.148 if old else .25*size),main,tr,cloth)
 shape('collar',shoulder+torso*.036,(.125,.119,.045),trim,tr,bar)
 neck=shoulder+torso*.103
 shape('neck',neck,(.078,.076,.115),skin,tr)
 head=neck+Z*.113+fw(look)*.022
 if old:head.x-=.035
 if not hall and n==1 and t>20:head.z-=.018*ramp(t,30,31)
 hr=yaw(look)@pitch(tilt)
 def headpart(k,xyz,sz,color,mesh=ball):
  shape(k,head+hr@V(xyz)*size,V(sz)*size,color,hr,mesh)
 hc='4B4A49' if old else hair
 headpart('face',(0,0,0),(.109,.113,.14),skin,face)
 headpart('nose',(0,-.109,-.019),(.019,.034,.023),skin)
 headpart('hair',(0,.015,.076),(.117,.124,.092),hc)
 headpart('nape',(0,.076,.012),(.109,.072,.112),hc)
 if n in [1,2,6]:
  headpart('bun',(0,.073,.164 if n!=2 else .116),(.059,.068,.065) if n!=2 else (.088,.098,.074),hc)
  headpart('tie',(0,.05,.144),(.063,.065,.018),trim,bar)
 else:
  headpart('wrap',(0,.022,.102),(.136,.132,.074),dark if n!=4 else '3F6082')
  headpart('scarf',(0,.007,.066),(.129,.139,.035),dark if n!=4 else '467EAC',bar)
 if old or n==3:
  headpart('chin',(0,-.061,-.121),(.067,.046,.071 if old else .04),hc,cloth)
  headpart('lip',(0,-.105,-.058),(.063,.015,.016),hc)
 for j in (-1,1):
  sign=str(j);headpart('ear'+sign,(j*.105,.007,-.024),(.023,.019,.033),skin)
  headpart('eye'+sign,(j*.045,-.102,.001),(.01,.008,.012),hair)
  headpart('brow'+sign,(j*.045,-.102,.026),(.03,.009,.006),hc)
  limb('collar'+sign,shoulder+r*j*.088+torso*.07+f*.09,shoulder+f*.124-torso*.095,.016,trim)
  hip=hips+r*.092*j
  if old:
   extended=j==-1
   foot=V((.297,-.55,.081)) if extended else V((.333,-.064,.081))
   knee=joint(hip,foot,Z,.414)
   shoe=yaw(-54 if extended else -77)
  else:
   foot=base+Z*.081+r*.115*j+f*j*.057
   if steps:
    foot=walk(t,*steps,(j+1)//2)[1]+Z*.081+r*.114*j
   if not hall and t>=20:foot=foot+V((-.026,-.034,0))*env(t,20.83,21.75,24.07,26.3)*j
   knee=joint(hip,foot,f,.409*size)
   shoe=yaw(angle+j*9)
  limb('thigh'+sign,knee,hip,.112,main,cloth,1.25)
  shape('knee'+sign,knee,(.102,.105,.101),main)
  limb('shin'+sign,foot,knee,.08,dark,cloth,1.13)
  shape('boot'+sign,foot+shoe@V((0,-.042,-.014)),(.071,.143,.066),boot,shoe)
  shape('sole'+sign,foot+shoe@V((0,-.049,-.058)),(.073,.151,.023),'242C36',shoe)
  shape('contact'+sign,V((foot.x,foot.y,.002)),(.097,.179,.002),'9F998C',shoe)
  anchor=shoulder+r*j*.184*size
  default=V((j*.251,.089+.204*j*stride,-.534+.058*abs(stride)))
  dx,dy,dz,amp=arms.get(j,(0,0,0,0))
  offset=default.lerp(V((dx,dy,dz)),amp)
  if old:
   if j<0:
    lift=env(t,21.45,22.25,24.88,25.8)
    offset=offset.lerp(V((-.213,.495,.121+.047*sin(5*t))),lift)
    offset=offset.lerp(V((-.226,.365,.205+.024*sin(6*t))),env(t,32.46,33.42,35.66,36.72))
   else:offset=offset.lerp(V((.215,.471,-.095)),env(t,23.2,24.26,25.05,26.25))
  wrist=shoulder+(r*offset.x+f*offset.y+Z*offset.z)*size
  elbow=joint(anchor,wrist,r*j*.74-f*.56-Z*.75,.294*size)
  shape('shoulder'+sign,anchor,(.093,.096,.095),main,tr)
  limb('sleeve'+sign,elbow,anchor,.105*size,main,cloth,1.31)
  limb('arm'+sign,wrist,elbow,.088*size,main,cloth,1.19)
  wristvec=(wrist-elbow).normalized()
  limb('trim'+sign,wrist,wrist-wristvec*.043,.089*size,dark,bar,1.1)
  shape('hand'+sign,wrist+wristvec*.057,(.052,.049,.082),skin,wristvec.to_track_quat('Z','Y'))
  if old and j<0:
   mid=wrist+wristvec*.104
   for side in [-1,1]:
    gesture=env(t,32.46,33.42,35.66,36.72);gap=.021*gesture
    limb('finger'+str(side),mid+f*gap*side,mid+f*gap*side+Z*(.009+(.075 if side>0 else .05)*gesture),.014,skin)
 if n==1:
  a=shoulder+r*.129+Z*.066+f*.012
  limb('cloth roll',a-f*.122,a+f*.111,.061,'F9F4DF',bar)
  shape('towel',a+f*.135-Z*.179,(.064,.028,.22),'FFFAE8',tr,bar)
 if old:
  h=hips-r*.195+Z*.125
  shape('bottle',h,(.081,.073,.112),'9D5738')
  shape('bottle top',h+Z*.115,(.055,.051,.069),'B97245')
  # Drape of the seated coat, tangent at x=1.275 m to the existing post P1.
  shape('back',V((1.12,0,.552+breath)),(.155,.134,.194),main)
  shape('shadow',base+Z*.003,(.30,.24,.004),'9D9688')
  shape('ponytail',head+hr@V((0,.132,-.126)),(.094,.086,.211),hc,hr,cloth)
def animate(frames):
 global fr
 for fr in frames:
  t=(fr-1)/24
  for n in ([1,2,3,4,5] if hall else [1,6]):
   if n==2 and t>12.64 or n==4 and t>2.55 or n==5 and t>3.91:continue
   person(n,t)
def visible(n,keys):
 for o in cols['C'+str(n)].objects:
  for frame,on in keys:
   o.hide_render=o.hide_viewport=not on
   o.keyframe_insert(data_path='hide_render',frame=frame)
   o.keyframe_insert(data_path='hide_viewport',frame=frame)
if hall:
 animate(sorted(set(range(1,371,3))|{370,103,104,60,93}))
 visible(4,[(1,True),(59,True),(60,False)])
 visible(5,[(1,True),(91,True),(92,False)])
else:
 animate(sorted(set(range(371,875,3))|{397,450,451,501,502,747,748,874}))
 visible(1,[(371,False),(396,False),(397,True),(450,True),(451,False),(501,False),(502,True)])
 visible(6,[(371,True),(396,True),(397,False),(450,False),(451,True)])
if not hall:
 foot=cache['C6 sole-1']
 assert (V((1.5,0,0))-V((1.12,0,0))).length-.225-.155<.00001
 for tick in (371,381,451,485,502,560,612,660,743,748,790,826,874):
  s.frame_set(tick)
  assert abs(foot.location.z-foot.scale.z)<.0001
  assert (foot.location.xy-V((.21,-.61))).length<.11
  assert (foot.rotation_quaternion@(-Y)).y<-.5
  assert abs(cache['C6 back'].location.x+cache['C6 back'].scale.x-1.275)<.00001
 print('checked heel, axis, floor and post',flush=True)
print('ready scene',len(cache),flush=True)
s.frame_set(s.frame_start);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(w/(site+'_review.blend')))
if 'all' in args:
 (w/'frames').mkdir(exist_ok=True)
 bpy.ops.render.render(animation=True)
 sys.exit(0)
for k in map(int,args[1:]):
 s.frame_set(k+1);print('render',k,s.camera.name,flush=True)
 s.render.filepath=str(w/f'p{k:03}.png')
 bpy.ops.render.render(write_still=True)

