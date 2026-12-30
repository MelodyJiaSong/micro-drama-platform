import bpy,sys,math,random,json,os,csv
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from math import pi,sin,cos,sqrt,atan2
w=Path(__file__).resolve().parent
random.seed(38);rng=random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.fps=24;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.display.render_aa='FXAA';h=s.display.shading;h.light='STUDIO';h.color_type='MATERIAL'
h.studio_light='paint.sl';h.show_cavity=True;h.cavity_type='WORLD';h.curvature_ridge_factor=.19;h.curvature_valley_factor=1.4;h.cavity_ridge_factor=.11;h.cavity_valley_factor=1.25
h.show_shadows=True;h.show_specular_highlight=False;s.display.shadow_shift=.08;s.display.shadow_focus=.6
s.display.light_direction=(.42,-.58,.76)
s.view_settings.view_transform='Standard'
world=bpy.data.worlds.new('晨雾');s.world=world;world.color=(.68,.83,.90)
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0));O=V((0,0,0))
def sat(t):return min(1,max(0,t))
def ease(t):
 t=sat(t);return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def unit(x):return x.normalized() if x.length>.000001 else X.copy()
def rot(x):return Q(Z,x)
def look(a,b):return (b-a).to_track_quat('-Z','Y')
def mat(c):
 if c in bpy.data.materials:return bpy.data.materials[c]
 m=bpy.data.materials.new(c);m.diffuse_color=(*[(int(c[j:j+2],16)/255)**2.2 for j in (0,2,4)],1);return m
def link(name,data):
 o=bpy.data.objects.new(name,data);s.collection.objects.link(o);return o
def objmesh(name,vs,faces,c,smooth=False):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],faces);m.materials.append(mat(c))
 if smooth:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
 return m
cache={}
def geo(kind,c):
 k=kind,c
 if k in cache:return cache[k]
 if kind=='box':
  v=[(x,y,z)for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  f=[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
 else:
  n=12 if kind!='bloom' else 7
  rings={'ball':[(sin(i*pi/9),-cos(i*pi/9)) for i in range(10)],'bloom':[(.1,-1),(.85,-.53),(1,.21),(.6,.79),(.1,1)],'rod':[(.8,-1),(.98,-.85),(1,.82),(.75,1)],'coat':[(1.2,-1),(1,-.72),(.8,.66),(.68,1)]}[kind]
  v=[(r*cos(2*pi*j/n+i*.24),r*sin(2*pi*j/n+i*.24),z) for i,(r,z) in enumerate(rings) for j in range(n)]
  f=[(i*n+j,i*n+(j+1)%n,i*n+(j+1)%n+n,i*n+j+n)for i in range(len(rings)-1)for j in range(n)]
  f+=[tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))]
 cache[k]=objmesh(kind+c,v,f,c,kind in ['ball','rod']);return cache[k]
batch=None
def begin():
 global batch
 batch={}
def end(name):
 global batch
 for c,(vs,fs)in batch.items():link(name,objmesh(name,vs,fs,c))
 batch=None
def add(k,c,p,r,q=None,par=None,name=''):
 q=q or Q()
 if batch is not None:
  vs,fs=batch.setdefault(c,([],[]));m=geo(k,c);start=len(vs);A=q.to_matrix()@M.Diagonal(V(r))
  vs.extend([V(p)+A@v.co for v in m.vertices]);fs.extend([tuple(start+j for j in face.vertices)for face in m.polygons]);return
 o=link(name or k,geo(k,c));o.parent=par;o.location=p;o.scale=r;o.rotation_mode='QUATERNION';o.rotation_quaternion=q;return o
def stem(a,b,r,c,k='rod',par=None):
 a,b=V(a),V(b);return add(k,c,(a+b)/2,(r,r,(b-a).length*.53),unit(b-a).to_track_quat('Z','Y'),par)
def pivot(n):
 o=link(n,None);o.rotation_mode='QUATERNION';return o
def setkey(o,p,q=None,sz=None):
 o.location=p;o.keyframe_insert('location',frame=F)
 if q is not None:
  if q.dot(o.rotation_quaternion)<0:q.negate()
  o.rotation_quaternion=q;o.keyframe_insert('rotation_quaternion',frame=F)
 if sz is not None:o.scale=sz;o.keyframe_insert('scale',frame=F)
def seg(o,a,b,r):
 setkey(o,(a+b)*.5,unit(b-a).to_track_quat('Z','Y'),(r,r,(a-b).length*.56))
def pt(x,y):return V(((x-1056)*.018,(760-y)*.036,0))
def flat(x):return V((x[0],x[1],0))
def near(y):return min((y-v).length for v in samples)
raw=[row for row in csv.reader(open(w.parent/'cave140/replay/events.tsv'),delimiter='\t') if row[2]=='17' and 1282958<=int(row[0])<=1337832]
loc=[(int(v[0]),pt(int(v[3]),int(v[4])),int(v[8]))for v in raw if v[5]=='step']
event=[(int(v[0]),pt(int(v[3]),int(v[4])))for v in raw if v[5] in ['search','touch']]
assert len(event)==14
A=pt(304,824);D=unit(X+Y);N=unit(X-Y);stone=A+D*1.35+N*.12;T=event[8][1];endpt=event[-1][1]
picks=['水果','水果','鼠儿果','止血草','水果','鼠儿果','水果','鼠儿果','结界','水果','鼠儿果','鼠儿果','水果','衣物']
# Waypoints from the recorded approach, retaining broad turns.
import bisect
def path(v):
 ps=[v[0]]
 for x in v[1:]:
  if (x-ps[-1]).length>.05:ps.append(x)
 for k in range(2):ps=[ps[0]]+[(a+2*b+c)/4 for a,b,c in zip(ps,ps[1:],ps[2:])]+[ps[-1]]
 lengths=[0]
 for a,b in zip(ps,ps[1:]):lengths.append(lengths[-1]+(a-b).length)
 def at(d):
  d=min(max(d,0),lengths[-1]);j=max(1,bisect.bisect_left(lengths,d))
  return ps[j-1].lerp(ps[j],(d-lengths[j-1])/(lengths[j]-lengths[j-1]))
 return at,lengths[-1],ps
samples=[];beats=[];time=7;prev=1283568;last=A
for j,(stamp,p) in enumerate(event):
 nodes=[last]+[P for t,P,m in loc if prev<t<=stamp]+[p]
 if j==9:nodes=[pt(1664,1120)]+[P for t,P,m in loc if 1322092<t<=stamp]+[p]
 at,L,track=path(nodes);samples.extend(track)
 dur=round(max(1.15,L/3.7)*24)/24
 hold=([1.7,1.15,1.28,2.45,1.12,1.15,1.08,1.25,3.25,1.15,1.1,1.16,1.5,3.35][j])
 hold=round(hold*24)/24
 direction=next(m for t,P,m in reversed(loc) if t<=stamp)
 u=[unit(-X-Y),unit(Y-X),D,N][direction]
 if j==8:u=D
 if j==13:u=N
 beats.append((time,time+dur,time+dur+hold,at,L,p,u))
 time+=dur+hold;prev=stamp;last=p
s.frame_start=1;s.frame_end=round(time*24)
print('scene seconds',time,flush=True)
dump=[dict(start=a,arrive=b,end=c,kind=picks[j],point=list(p),length=L,face=list(u))for j,(a,b,c,at,L,p,u)in enumerate(beats)]
(w/'beats.json').write_text(json.dumps(dump,ensure_ascii=False,indent=2),'utf8')
begin()
# River, mist layers and stone paths.
add('box','569598',(0,0,-.48),(95,95,.16))
for j in range(1450):
 x=rng(-36,36);y=rng(-36,36);add('bloom',random.choice(['83b6ac','accec2','48868b']),(x,y,-.316),(rng(.08,.78),.025,.006))
for j in range(60):
 a=j*pi/30;R=rng(49,74);z=rng(6,22)
 add('bloom',random.choice(['8cb0b3','9db7b5','a4c0be','bed4d0']),(R*cos(a),R*sin(a),-1),(rng(7,18),rng(7,14),z))
for j,x in enumerate(samples[::2]):
 add('bloom',random.choice(['849f71','8ca875','99ad76']),x-Z*.63,(2.35,2.32,.60),rot(rng(0,5)))
for j,(a,b,c,at,L,p,u) in enumerate(beats):
 for k in range(math.ceil(L/.56)):
  pos=at(k*.56);fwd=unit(at(k*.56+.22)-at(k*.56-.22));rt=fwd.cross(Z)
  for side in [-1,1]:
   add('bloom',random.choice(['bbb599','c6bda4','d4c6a8','c6c0a5']),pos+rt*side*.39-Z*.092,(rng(.42,.59),rng(.49,.63),.097),rot(atan2(fwd.y,fwd.x)))
  for side in [-1,1]:
   t=pos+rt*side*rng(1.06,1.8);add('bloom','607f58',t-Z*.08,(.32,.39,.22))
   for l in range(3):
    f=t+V((rng(-.2,.2),rng(-.2,.2),.15));stem(f,f+V((rng(-.1,.1),rng(-.1,.1),.21)),.018,'84ac59','bloom')
    add('bloom',random.choice(['fff5b8','f0ab82','f9d4b6']),f+Z*.22,(.058,.054,.043))
  for l in range(4):
   add('bloom',random.choice(['f1aeb3','fad0c4']),pos+rt*rng(-1,1)+Z*.022,(.041,.021,.012),rot(rng(0,6)))
def bridge(p,d,count,name):
 r=d.cross(Z);ang=atan2(d.y,d.x)
 for k in range(count):
  m=p+d*(.56*k)
  add('box','aaa994',m-Z*.16,(.28,1.24,.13),rot(ang))
  if k%3==0:
   for t in [-1,1]:
    b=m+t*r*1.15;add('box','99998b',b+Z*.25,(.1,.1,.45),rot(ang));add('bloom','c7bfa5',b+Z*.76,(.159,.159,.16))
    if k+3<count:stem(b+.57*Z,b+1.68*d+.57*Z,.073,'b8b4a2')
bridge(A-D*7,D,13,'entry');bridge(T+D*.25,D,20,'gate')
for t in [-1,1]:
 a=T+D*.55+N*t*1.47
 for z,r,c in [(.06,.53,'797f73'),(.21,.42,'b7b496'),(.37,.34,'808975')]:add('box',c,a+Z*z,(r,r,.095),rot(pi/4))
 add('coat','758477',a+Z*1.01,(.345,.37,.64))
 add('ball','91a18a',a+Z*1.78,(.238,.238,.3));add('bloom','697b70',a+Z*2.05,(.286,.29,.22))
 for side in [-1,1]:stem(a+Z*1.51+N*side*.31,a+Z*1.10-D*.28+N*side*.09,.103,'91a18a')
 stem(a-D*.32+N*t*.24+.23*Z,a-D*.32+N*t*.24+2.15*Z,.038,'555d56')
for j in range(42):
 a=endpt+N*rng(.75,7)+D*rng(-6,6)
 add('bloom','467c66',a-Z*.293,(.28,.30,.03))
 if j%3==0:add('bloom','f4a6b1',a-Z*.20,(.135,.127,.14))
end('水岸')

# Flowering orchard. Main branches divide above eye level.
begin()
woods=[];hide={};angles={}
def tree(base,height=3.6):
 global batch
 old=batch;begin()
 start=len(s.objects)
 lean=V((rng(-.43,.43),rng(-.43,.43),0))
 fork=base+lean+Z*height*.60
 mid=base-lean*.31+Z*height*.31
 stem(base-Z*.26,mid,.19,'64463e');stem(mid,fork,.145,'64463e')
 for j in range(6):
  a=j*2.4;side=V((sin(a),cos(a),0))
  knee=fork+side*rng(.41,.88)+Z*rng(.18,.63)
  top=knee+side*rng(.35,.81)+Z*rng(.0,.78)
  stem(fork,knee,.082,'583932');stem(knee,top,.055,'734539')
  for l in range(5):
   u=top+V((rng(-.62,.62),rng(-.62,.62),rng(-.23,.39)))
   r=rng(.29,.65)
   add('bloom',random.choice(['de798b','f19aab','f8bcbc','f7afa6','ed8d94']),u,(r,r*.92,.65*r),rot(a+l))
   if l<2:
    for b in range(3):add('bloom','ffe1d5',u+V((rng(-.33,.33),rng(-.33,.33),-.3)),(.082,.082,.066))
 end('桃花树')
 par=pivot('桃花树干')
 for o in list(s.objects)[start:-1]:o.parent=par
 woods.append((base,par))
 batch=old
for _ in range(80):
 pos=random.choice(samples)+rot(rng(0,6.28))@X*rng(2.8,6.8)
 if near(pos)>2.5 and (pos-T).length>4 and (pos-A).length>3:
  add('bloom','7e9a68',pos-Z*.69,(2.85,2.76,.72));tree(pos,rng(3.3,5.1))
for j in range(12):
 p=random.choice(samples)+Z*.18
 add('bloom','6f8c67',p+Y*2-Z*.35,(1.6,1.8,.38))
herbs=[];goods=[]
for j,(a,b,c,at,L,p,u) in enumerate(beats):
 if j in [8,13]:goods.append(None);continue
 r=u.cross(Z);put=p+u*.53+r*.16+Z*(.23 if j==3 else 1.19)
 goods.append(put)
 if j==3:
  for k in range(11):
   a=k*2.4;stem(put-Z*.21,put+V((.21*cos(a),.21*sin(a),rng(-.11,.06))),.046,'77a135','bloom')
  continue
 base=p+u*1.39+r*.14
 tree(base,3.38)
 stem(base+Z*.71,base+Z*1.64-u*.27,.063,'67483b')
 stem(base+Z*1.64-u*.27,put+Z*.133,.03,'684430')
 for k in range(5):
  f=put+u*.23+Z*.34+r*rng(-.43,.51)
  stem(f,f+r*.16+Z*.08,.067,'6f9638','bloom')
  add('bloom','f7adbc',f+Z*.12,(.16,.13,.13))
# Stump, blue jacket, flower pin and stone.
stump=endpt+N*1.52
add('rod','60463a',stump+Z*.47,(.64,.58,.60));add('rod','bd8e62',stump+Z*1.06,(.50,.49,.037))
for j in range(7):
 dr=rot(j*2*pi/7)@X;stem(stump+.59*Z+dr*.32,stump+dr*1.02-Z*.1,.14,'77513c')
add('box','334c7e',stump+Z*1.14,(.353,.28,.056),rot(pi/4))
for j in range(6):stem(stump+Z*1.163+D*(j*.10-.25),stump-N*.48+Z*.82+D*(j*.10-.25),.069,'4767a0')
stem(stump+Z*1.22+D*.13,stump+Z*1.22-D*.28,.017,'d3b177')
for j in range(5):add('ball','fff5d7',stump+Z*1.255-D*.22+rot(j*1.26)@X*.059,(.045,.04,.033))
add('bloom','838881',stone+Z*.57,(.37,.67,.94),rot(pi/4))
add('box','a8ab9d',stone+Z*.76,(.19,.395,.616),rot(pi/4))
add('bloom','738c52',stone+Z*1.411,(.34,.57,.13))
end('桃林与道具')
font=bpy.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
for j,c in enumerate('仙灵洞天'):
 t=bpy.data.curves.new('朱砂石刻','FONT');t.body=c;t.font=font;t.size=.267;t.align_x='CENTER';t.align_y='CENTER';t.extrude=.005;t.materials.append(mat('922c22'))
 o=link('石刻 '+c,t);o.location=stone-D*.372+Z*(1.209-.263*j)
 o.rotation_mode='QUATERNION';o.rotation_quaternion=M((N,Z,-D)).transposed().to_quaternion()
# Articulated clay performer. Local +Y faces forward.
skin='eab784';dark='302737';cloth='efd5a0';belt='644236';trim='9e4934';boot='463335';pants='70544b'
hips=pivot('重心');body=pivot('胸廓');head=pivot('眼神');tail=pivot('发束')
def part(parent,k,col,pos,sc,q=None):return add(k,col,pos,sc,q,parent)
part(hips,'coat',cloth,(0,0,-.044),(.261,.176,.202))
part(body,'ball',cloth,(0,0,.29),(.265,.179,.318))
part(body,'rod',belt,(0,0,.09),(.243,.18,.084))
part(body,'rod',trim,(0,0,.126),(.247,.183,.028))
part(body,'ball',skin,(0,0,.589),(.10,.10,.14))
for a in [-1,1]:
 stem((a*.16,.066,.515),(-a*.086,.155,.216),.036,'974b31' if a<0 else 'fff5da',par=body)
stem((-.17,.107,.53),(.215,.136,.054),.035,'785039',par=body)
part(body,'ball','90724e',(.249,-.094,.039),(.164,.127,.168))
part(body,'ball','caaf73',(.243,-.077,.161),(.096,.085,.081))
stem((-.274,.198,.128),(-.338,-.744,-.34),.04,'333947',par=hips)
stem((-.274,.206,.128),(-.274,.43,.24),.038,'693733',par=hips)
part(hips,'ball','d0a54a',(-.272,.17,.128),(.104,.038,.109))
part(head,'ball',skin,(0,.022,.025),(.204,.19,.245))
part(head,'ball',dark,(0,-.041,.107),(.226,.21,.234))
part(head,'ball',dark,(0,-.093,.331),(.105,.112,.114))
part(head,'rod',trim,(0,-.104,.298),(.121,.14,.04))
part(head,'ball',skin,(0,.205,.004),(.035,.041,.033))
part(head,'ball','8f5245',(0,.187,-.064),(.042,.012,.009))
for a in [-1,1]:
 part(head,'ball',dark,(a*.174,.08,.117),(.055,.071,.17),Q(Y,-a*.22))
 part(head,'ball',skin,(a*.197,.003,-.018),(.038,.047,.06))
 part(head,'ball','342439',(a*.084,.193,.034),(.019,.018,.029))
 stem((a*.048,.206,.087),(a*.129,.169,.102),.011,dark,par=head)
part(tail,'ball',dark,(0,-.077,-.186),(.078,.083,.266),Q(X,-.34))
part(tail,'coat',trim,(.071,-.08,-.129),(.023,.033,.227),Q(X,-.47))
limbs={}
for a in [-1,1]:
 limbs[a]=[add(k,c,O,(1,1,1),name=str(a)+name)for k,c,name in [('rod',pants,'大腿'),('rod',boot,'靴筒'),('ball',boot,'鞋'),('coat',cloth,'袖'),('rod',belt,'护腕'),('ball',skin,'掌')]]
fruits=[]
for j,loc0 in enumerate(goods):
 if loc0 is None:fruits.append(None);continue
 fruits.append(add('bloom',('ffb531' if picks[j]=='水果' else 'b24156')if j!=3 else '94c94d',loc0,(.097,.097,.113),name='采集 '+picks[j]))
def circle(name,c,width):
 cv=bpy.data.curves.new(name,'CURVE');cv.dimensions='3D';cv.bevel_depth=width;cv.bevel_resolution=1;cv.materials.append(mat(c))
 sp=cv.splines.new('POLY');sp.points.add(63);sp.use_cyclic_u=True
 for j,k in enumerate(sp.points):k.co=(*((N*cos(j*pi/32)+Z*sin(j*pi/32))),1)
 return link(name,cv)
waves=[circle('屏障波纹',c,r)for c,r in [('c9ffff',.022),('53c7e0',.03),('f2ffff',.013)]]
petals=[add('bloom',random.choice(['ffb8bf','ffe4ca','fcc2cf']),O,(.059,.023,.014),name='风中花瓣')for _ in range(32)]
cam=link('主机位',bpy.data.cameras.new('镜头'));s.camera=cam;cam.rotation_mode='QUATERNION';cam.data.lens=43;cam.data.clip_end=220
def ik(a,b,axis,L):
 diff=b-a;u=unit(diff);h=unit(axis-u*axis.dot(u));return (a+b)/2+h*sqrt(max(.001,L*L-diff.length_squared*.25))
def cara(x,y,q):return unit(rot(atan2(x.x*y.y-x.y*y.x,x.dot(y))*q)@x)
def pose(t):
 global F
 i=next((k for k,v in enumerate(beats) if t<v[2]),13)
 a,b,c,at,L,p,u=beats[i];s0=t-b;dt=t-a
 walk=b-a;vel=L/walk;elapsed=sat(dt/walk);dist=L*elapsed
 cur=at(dist);forward=unit(at(dist+.58)-at(dist-.58));prev=beats[i-1][6]if i else D
 forward=cara(prev,forward,ease(dt/.32));forward=cara(forward,u,ease((s0+.32)/.42))
 stride=round(L/.71);phase=elapsed*stride*pi;run=ease((dt+.03)/.22)*ease((.17-s0)/.39)
 acc=ease((s0+.12)/.44)*ease((c-t)/.45)
 pick=acc if i!=8 and i!=13 else 0;fall=reach=glance=0;lean=run*.18+.21*pick
 if i==3:lean+=.83*pick
 if i==8:
  elapsed2=sat(s0/.6);kick=1-(1-elapsed2)**2
  cur-=D*1.2219*kick
  fall=ease((s0+.09)/.21)*ease((1.16-s0)/.74)
  lean+=-.62*fall+.3*ease((s0-.6)/.48)*ease((1.68-s0)/.64)
  glance=sin((s0-1.4)*4)*.46*ease((s0-1.32)/.4)
  reach=ease((s0+.47)/.32)*ease((2.25-s0)/.79)
 if i==13:lean+=acc*.34;glance=.32*ease((s0-1.75)/.65)
 if t<7:
  run=0;phase=0;cur=A-D*.44*(1-ease(t/1.0));forward=D;lean=.26*ease((t-.52)/1.2)*ease((6.5-t)/1.2)
  glance=-.97*ease((t-4.8)/.67);reach=0;pick=0
 right=forward.cross(Z);cycle=cos(phase)
 root=cur+Z*(.903-.062*run*cos(2*phase)-.10*run-.29*(pick if i==3 else 0)-.21*fall+.009*sin(t*4))
 yaw=rot(atan2(forward.y,forward.x)-pi/2)
 torso=yaw@Q(Z,.13*run*cycle+.23*glance)@Q(X,-lean)
 setkey(hips,root,yaw);setkey(body,root,torso)
 neck=root+torso@V((0,0,.788))
 tilt=-.2*pick-.16*(i==13)-(.22 if t<5.15 else 0)-.12*run
 hq=yaw@Q(Z,glance)@Q(X,tilt+.05*sin(phase)*run)
 setkey(head,neck,hq);setkey(tail,neck+hq@V((0,-.145,.31)),hq@Q(X,-.46*run+.24*sin(phase)*run-.2*fall))
 for side in [-1,1]:
  thigh,calf,foot,sleeve,bracer,hand=limbs[side]
  hip=root+right*side*.125
  ustep=(phase+(pi if side<0 else 0))%(2*pi)/(2*pi)
  # Stance half of each cycle is planted. Swing foot clears the paving.
  step=(.35-ustep*1.4)if ustep<.5 else -.35+.70*ease(2*ustep-1)
  lift=0 if ustep<.5 else .24*sin((2*ustep-1)*pi)
  ankle=cur+right*side*(.153+.082*fall)+forward*(step*run+.098*side*(1-run)+side*.31*fall)+Z*(.10+lift*run)
  knee=ik(hip,ankle,forward,.437)
  seg(thigh,hip,knee,.104);seg(calf,knee,ankle,.082)
  setkey(foot,ankle+forward*.068-Z*.011,yaw@Q(X,-lift*run),(.093,.18,.082))
  shoulder=root+torso@V((side*.228,0,.462))
  wrist=shoulder+right*side*.095+forward*(.13-.36*side*cycle*run)+Z*(-.58+.26*run+.08*run*cycle*side)
  if i==8 and t>=7:wrist=wrist.lerp(shoulder+right*side*(.16+.36*fall)+forward*(.60-.28*fall)+Z*(.04+side*.14),reach)
  if t<7 and side==1:wrist=wrist.lerp(shoulder+forward*.55-Z*.22,ease((t-.9)/.8)*ease((5.48-t)/.7))
  if i==13 and side==1:wrist=wrist.lerp(shoulder+forward*.48-Z*.32,acc)
  if side==1 and fruits[i] and t>=7:
   dest=goods[i];bend=ease((s0-.23)/max(.37,(c-b)*.43));target=dest.lerp(root+right*.24+Z*.18+forward*.24,bend)
   wrist=wrist.lerp(target,ease((s0+.23)/.47)*ease((c-t)/.27))
   if s0>=.23:
    size=.097*ease((c-t-.08)/.31)
    setkey(fruits[i],wrist,None,(size,size,size))
   else:setkey(fruits[i],dest,None,(.097,.097,.097))
  elbow=ik(shoulder,wrist,right*side*.61-forward*.24-Z,.338)
  seg(sleeve,elbow,shoulder,.117);seg(bracer,elbow,wrist,.073)
  setkey(hand,wrist,yaw,(.073,.084,.095))
 # Camera follows the route from alternating three-quarter and aerial views.
 center=cur+Z*1.03
 if t<7:
  eye=cur-D*(3.84-.6*ease(t/4))+N*(3.45-.18*ease(t/3))+Z*1.96
  target=stone.lerp(cur,.46)+Z*1.10
  if t>=2.54 and t<4.54:
   eye=stone-D*2.78+N*1.84+Z*1.33;target=stone-D*.29+Z*.84
  if t>=4.54:eye=cur+N*3.61+D*1.52+Z*1.63;target=center+Z*.21+N*.08
 elif i==8:
  if s0<-.91:
   eye=center+N*6.3-D*4+Z*3.55;target=center+D*.58
   if s0< -4.1:eye=center+N*3.0+D*3.4+Z*1.18;target=center
  else:eye=T+N*5.25-D*3.46+Z*1.56;target=T-D*.46+Z*1.01
 elif i==13:
  eye=cur+D*3.4-N*3.8+Z*2.13;target=center+N*.68
  if s0>1.15:eye=stump+D*2.28-N*.49+Z*1.89;target=stump+Z*1.10
 elif j0:= (i in [2,5,7,9] and s0<-.34):
  eye=center-Y*4.6+Z*8.1+X*1.6;target=center+forward*.65
 else:
  axis=u.cross(Z)
  eye=center+axis*(5.15 if i%2==0 else -4.79)+u*.38+Z*(1.17 if i!=3 else .98)
  target=center+u*.27
  if s0>-.3 and i in [0,3,6,10]:
   eye=center+axis*3.80+u*.50+Z*.66;target=center+u*.34-Z*(.46 if i==3 else -.154)
 shot=(i if t>=7 else -1, 1 if t<2.54 else 2 if t<4.54 else 3 if t<7 else 4 if s0<-.34 else 5)
 angles[F]=shot
 avoid=hide.setdefault(shot,set())
 for k,(base,root0) in enumerate(woods):
  delta=flat(eye-cur);u0=sat((base-cur).dot(delta)/max(.001,delta.length_squared))
  r0=(base-cur-delta*u0).length
  if (u0>.06 and r0<1.12 and eye.z*u0<3.9) or (eye.z>3.15 and r0<2.40 and 2.45<(eye.z-1)*u0+1<6.9) or (base-cur).length<.59:
   avoid.add(k)
 setkey(cam,eye,look(eye,target))
 for j,wave in enumerate(waves):
  e=t-beats[8][1]-j*.081
  rad=.07+1.63*ease(e/.82) if 0<e<.8 else .00001
  setkey(wave,T+D*.46+Z*1.07,None,(rad,rad,rad))
 for j,pet in enumerate(petals):
  e=t-beats[8][1]
  if -1<e<2.54:
   ep=ease((e+.08)/1.36)
   patch=T+D*(.38-ep*(1.85+(j%8)*.37))+N*(sin(j*7.43+ep)*1.30)+Z*(.09+(j%15)*.12+sin(ep*pi)*1.01)
  else:
   patch=V((sin(7.11*j+t*.24)*3.6,cos(j*3.27+t*.28)*3.37,(j*.733-t*.54)%4.4))
   patch+=A if t<7 else cur
  setkey(pet,patch,rot(j+t*2.4)@Q(X,t*4+j))
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
 check='check'in args
 frames=[1+round(t*24) for t in [.7,2.12,3.61,5.8]+[v for a,b,c,*_ in beats for v in [(a+b)*.5,b+.34]]]
 for F in (range(1,s.frame_end+1,6) if check else range(1,s.frame_end+1)):
  pose((F-1)/24)
 last=None
 for f,shot in angles.items():
  if last!=shot:
   for k,(base,ob) in enumerate(woods):
    if last is not None and (k in hide[shot])==(k in hide[last]):continue
    if last is not None:ob.keyframe_insert('location',frame=f-1)
    ob.location.z=-45 if k in hide[shot] else 0
    ob.keyframe_insert('location',frame=f)
   last=shot
 s.frame_set(1)
 if check:
  s.render.resolution_percentage=40
  for j,F in enumerate(frames):
   s.frame_set(F);s.render.filepath=str(w/f'test/{j:02}.jpg');bpy.ops.render.render(write_still=True)
 else:
  s.render.filepath='//frames/f'
  bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(w/'Peach.blend'),compress=True)
  if 'render'in args:bpy.ops.render.render(animation=True)
  if 'test'in args:
   s.render.resolution_percentage=50
   for j,F in enumerate(frames):
    s.frame_set(F);s.render.filepath=str(w/f'test/{j:02}.jpg');bpy.ops.render.render(write_still=True)

