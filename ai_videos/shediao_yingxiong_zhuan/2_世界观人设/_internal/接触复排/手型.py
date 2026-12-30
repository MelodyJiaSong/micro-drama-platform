# 在动作骨架空间烘焙，长度单位为米。指骨由近到远，拇指至小指。
mats.extend([mat('枪缨',(.82,.018,.008)),mat('对位',(.18,.25,.36)),mat('落点',(.95,.76,.08)),mat('指节',(.9,.73,.42))])
for suf,color in [('.L',0),('.R',1)]:
 o=geom('掌面'+suf,[(-.008,.019),(0,.021),(.052,.026),(.08,.014)],color,'metacarpal'+suf)
 for v in o.data.vertices:v.co.x*=1.58;v.co.z*=.84
 for n,digit in enumerate(names):
  for j in range(3):
   name=digit+str(j)+suf
   r=[.011,.009,.0095,.0085,.008][n]
   o=geom(name,[(-.006,r*.5),(0,r),(.022,r),(.03,r*.93),(.034,r*.64),(.036,.0001)],color if j==0 else 9 if j==1 else 3,name)
   for poly in o.data.polygons:poly.use_smooth=True
held={'枪':.018,'担':.045,'杖':.037,'旗':.025,'桨':.034,'鞭':.017,'刀':.038,'棒':.024,'左绳':.012,'剑':.026,'左剑':.026,'弓':.02}
dynamic={}
def extra(key,name,bone,profile,c,shift=(0,0,0)):
 ob=geom(name,profile,c,bone)
 for v in ob.data.vertices:v.co+=V(shift)
 dynamic[ob]=key
 return ob
for i in range(18):
 ang=2*pi*i/18
 o=extra('tassel','红缨%02d'%i,'缨',[(-.19-.028*sin(i*8),.0045),(-.108,.008),(0,.006)],6)
 for v in o.data.vertices:
  r=.028-.20*v.co.y;v.co.x+=r*cos(ang);v.co.z+=r*sin(ang)
extra('avoid','道人·避让胸位','避让',[(-.56,.105),(-.15,.17),(0,.182),(.08,.151),(.14,.068),(.23,.094),(.315,.055)],7)
extra('heal','受术者·背部','受术',[(-.84,.16),(-.44,.158),(-.37,.202),(-.31,.164),(-.27,.057),(-.204,.065),(-.14,.101),(-.06,.087),(-.008,.041),(0,.004)],7)
extra('heal','肩位','受术',[(-.4,.067),(-.35,.076),(-.31,.048)],7,(-.172,0,0))
extra('flick','铁剑·平托','飞剑',[(0,.014),(.155,.015),(.16,.069),(.182,.069),(.185,.03),(.82,.025),(.97,.001)],3)
for i in range(9):extra('rod','钢杖%02d'%i,'rod'+str(i),[(0,.015),(.12,.015)],4)
extra('press','夺杖·竹棒','弧杖', [(-.59,.019),(.62,.019)],0)
extra('fan','折扇','grip.R',[(-.062,.015),(.06,.018),(.28,.035)],4)
for i in range(2):
 extra('iron','铁菱'+str(i),'rod'+str(i),[(-.024,.001),(0,.021),(.024,.001)],2)
flag=extra('banner','锦旗','grip.R',[(.64,.022),(1.36,.022)],6)
for v in flag.data.vertices:
 v.co.z=v.co.z*9.5-.17;v.co.x*=.25
for i in range(2):
 extra('avoid','心口标记'+str(i),'避让',[(-.008,.023),(.008,.023)],8,(0,.012,-.18)) if i==0 else None
cd2=bpy.data.cameras.new('手部特写');closecam=add('手部特写',cd2);cd2.type='ORTHO'
cd.type='ORTHO'
def ease(f,a,b):
 t=max(0,min(1,(f-a)/(b-a)));return t*t*(3-2*t)
def mix(f,*pairs):
 for (a,x),(b,y)in zip(pairs,pairs[1:]):
  if f<=b:return x+(y-x)*ease(f,a,b)
 return pairs[-1][1]
def reset(item):
 global axes
 axes={}
 k=int(item['id'][1:])
 for obj,tag in dynamic.items():
  on={'avoid':k==1,'tassel':k in (1,2,3,4),'heal':k==76,'flick':k==77,'rod':k in (57,81),'press':k==149,'fan':k==95,'iron':k==93,'banner':k==21}[tag]
  obj.hide_render=obj.hide_viewport=not on
 for n in ('缨','避让','受术','飞剑','弧杖'):
  rig.pose.bones[n].scale=(1,1,1)
def span(n,p,q,f,place):
 vec=q-p;place(n,p,vec,f)
 t=rig.pose.bones[n];t.scale=(1,vec.length/lens[n],1);t.keyframe_insert('scale',frame=f)
def unit(x,fallback):
 return x.normalized() if x.length>1e-5 else fallback.copy()
def digits(k,tool,a,suf,f,H,D,axis,right,front,up,place,tipposes):
 from mathutils import Matrix
 use=tool in held and (tool in ('枪','担','杖','旗','桨') or (a>0)==(tool in ('左剑','左绳','弓')))
 grip=use or k in (57,81)
 if tool=='弓' and a<0:grip=False
 if k==81 and f>=50:grip=False
 if k==95 and a<0:grip=True
 if grip:
  B=axis.normalized();P=H+D*.084
  # 在垂直于杆轴的截面构造五指，手腕在掌根，避免指尖穿过杆心。
  normal=H-P;normal-=B*normal.dot(B)
  prev=axes.get(suf)
  if prev is not None:
   N=unit(prev-B*prev.dot(B),up)
  else:N=unit(normal,unit(up-B*up.dot(B),X))
  if normal.length>.016:
   T=normal.normalized()
   if T.dot(N)<0:T=-T
   N=unit(.84*N+.16*T,N)
  axes[suf]=N
  F=B.cross(N)*a
  r=held.get(tool,.015) if use else .016 if k==95 else .015
  knuckle=P+(r+.016)*N
  def ring(t,h,R):
   shift=(Y.rotation_difference(B)@Z)*(-.53*h*(.12 if h>0 else -.7)) if tool=='弓' else V((0,0,0))
   return P+B*h+R*(cos(t)*N+sin(t)*F)+shift
  for i,n in enumerate(names):
   rr=r+[.011,.009,.0095,.0085,.008][i]-.00025
   step=min(1.04,.027/rr)
   rr/=cos(.5*step)
   offset=[.038,.027,.009,-.009,-.027][i]
   vals=[ring((-.14-j*step) if i==0 else (.18+j*step),offset+(-.004*j if i==0 else 0),rr)for j in range(4)]
   for j in range(3):span(n+str(j)+suf,vals[j],vals[j+1],f,place)
  if use:tipposes.append((f,P.copy(),axis.copy(),tool,suf))
 else:
  B=unit(D.cross(up),right)
  if k==76 and a==-1:B=X
  if k==77:B=X
  if k==76 and a==1:B=Z
  if suf in axes and B.dot(axes[suf])<0:B=-B
  axes[suf]=B
  N=unit(B.cross(D),-Z)
  if k==77 and a==1:N=Z
  knuckle=H+D*.08
  ext=set()
  curl=.09
  if tool=='拳':curl=1.16
  if tool=='爪':curl=.81
  if tool=='指' and a<0:
   curl=1.14;ext={67:{2},68:{2,3,4},76:{1},77:{2},109:{1},146:{1,2},149:{1,2}}.get(k,{1})
  if k in (82,85):curl=.8 if a==-1 else .1
  if k in (24,62,99):curl=1.16 if a<0 else .08
  if k in (135,136,139,140,144):curl=.095
  if tool=='弓'and a<0:curl=1.11-ease(f,32,37)
  for i,n in enumerate(names):
   lateral=(i-2)*.019*a if k not in (76,77) else (i-1)*.019*a
   p=knuckle+B*lateral
   if i==0:p=H+.034*D-.03*a*B
   rate=0 if i in ext else curl
   if k==38 and a<0:rate=.87 if i in (1,2)else .15
   if k in (16,23,95,96,118):rate=.23+.68*(ease(f,17,30)-ease(f,37,51))
   for j in range(3):
    alpha=[.46,1.35,2.36][j]*rate
    if k==77 and a<0 and i==2:alpha=(1-ease(f,22,29))*[.2,1.05,2.1][j]+ease(f,35,45)*.61
    aim=D*cos(alpha)+N*sin(alpha)
    if tool=='爪' or k in [68,149]:aim+=B*(i-2)*.13*a
    if i==0:aim=D*.62+B*a*(-.67 if j==0 else .55)+N*.59
    if k==77 and a>0 and i==0:aim=D*.7+B*(-.66 if j==0 else .12)+N*.31
    if k==68 and a<0 and i in (0,1):
     dest=H+D*.112+B*.025+N*.048
     aim=dest-p
     if j==2:
      span(n+str(j)+suf,p,dest,f,place);break
     aim=aim.normalized()+B*(.42 if i==0 else -.42)
    q=p+unit(aim,D)*[.023,.03,.032,.029,.024][i]
    span(n+str(j)+suf,p,q,f,place);p=q
  if k in [67,68,76,77,109,146,149]and a<0:tipposes.append((f,p.copy(),D.copy(),tool,suf))
 # 掌面横轴随指根排列，纵轴从腕部延伸至掌骨。
 Yp=unit(knuckle-H,D);Zp=unit(B.cross(Yp),up);Xp=Yp.cross(Zp)
 name='metacarpal'+suf;bone=rig.pose.bones[name]
 q=Matrix([Xp,Yp,Zp]).transposed().to_quaternion()
 if name in axes and q.dot(axes[name])<0:q.negate()
 axes[name]=q;bone.location=H;bone.rotation_quaternion=q;bone.scale=(1,(knuckle-H).length/.08,1)
 for prop in ['location','rotation_quaternion','scale']:bone.keyframe_insert(prop,frame=f)

sequence={
1:(76,[(1,'旗鼓'),(14,'红缨起势'),(32,'收圆'),(41,'直搠'),(48,'避让'),(66,'回枪')]),
2:(78,[(1,'倒提'),(21,'背行'),(35,'拧腰'),(45,'回刺'),(64,'落步')]),
3:(65,[(1,'倒转'),(19,'低势'),(32,'横扫'),(46,'扫出'),(56,'收')]),
4:(70,[(1,'承上势'),(19,'沉柄'),(35,'上挑'),(46,'侧掼'),(61,'归位')]),
76:(172,[(1,'左掌抚胸'),(26,'顶心慢点'),(44,'后顶'),(59,'颈背'),(74,'沿背下行'),(89,'换位快点示节奏'),(95,'快点二'),(101,'快点三'),(119,'退出近身'),(132,'遥点示意'),(153,'肩头'),(168,'收势')]),
77:(52,[(1,'托剑'),(21,'中指扣蓄'),(29,'弹柄'),(35,'剑出'),(46,'收式')]),
57:(66,[(1,'左持杖头'),(14,'右握杖尾'),(32,'反向牵引'),(54,'拉直')]),
81:(78,[(1,'双手分持'),(25,'拉开'),(42,'杖直'),(52,'撒手'),(60,'合掌送出')])}
sequence.update({27:(72,[(1,'微屈'),(13,'内弯'),(41,'收圆'),(52,'示范推出')]),28:(68,[(1,'沉身'),(10,'举臂'),(36,'小圆'),(47,'留劲突围')]),29:(59,[(1,'掌风骤至'),(7,'右圈'),(25,'迎掌'),(32,'反震'),(46,'复稳')])})
def stance(k,f):
 h=.79;turn=0;y=0;side=0;lean=.04
 if k==1:
  e=ease(f,31,43)-ease(f,49,68)
  y=-.142*e;h=.83-.063*e;lean=.05+.19*e;turn=-.2+.22*e
 if k==2:
  turn=.2+pi*ease(f,22,40);y=-.26*ease(f,2,20)+.24*ease(f,33,46)
  h=.81-.085*sin(pi*ease(f,23,46));lean=.05+.19*(ease(f,33,46)-ease(f,50,68))
 if k==3:
  turn=mix(f,(1,-.34),(18,-.99),(44,.94),(65,.04));h=.79-.21*(ease(f,4,22)-ease(f,47,64))
 if k==4:
  turn=mix(f,(1,.12),(20,.48),(35,.06),(48,-.81),(70,-.14));h=mix(f,(1,.78),(20,.57),(37,.854),(51,.70),(70,.8))
 if k==76:
  h=.828-.076*(ease(f,52,74)-ease(f,95,113));y=.53*(ease(f,104,121)-ease(f,136,151));lean=.012
 if k in (27,28,29):
  begin,stop,hit={27:(13,41,52),28:(10,36,47),29:(6,21,26)}[k]
  recoil=(ease(f,26,32)-ease(f,34,51))if k==29 else 0
  push=ease(f,stop,hit)-ease(f,hit+3,hit+16)
  h=.824-({27:.07,28:.15,29:.038}[k])*(ease(f,1,begin)-ease(f,hit+4,hit+21))
  turn=-.23+.41*push+.23*recoil;lean=.04+.13*push-.22*recoil;y=-push*(.24 if k==28 else .09)+.13*recoil
 if k==77:h=.84
 if k in (57,81):h=.75;lean=.04
 center=V((side,y,h));R=Quaternion(Z,turn)@Quaternion(X,lean)
 goals=[]
 for a in (1,-1):
  v=V((.028,-.22,-.08))
  foot=V((a*.24,-a*.204,.069))
  if k in (27,28,29):
   t=ease(f,begin,stop);theta=2*pi*t;radius={27:.172,28:.129,29:.109}[k]
   if a<0:
    v=V((-.035+radius*cos(theta),-.283-.025*sin(theta)-push*(.264 if k==28 else .326),.023+radius*sin(theta)))
    v=v.lerp(V((-.045,-.61 if k!=28 else -.488,.016)),push)
   else:
    v=V((-.125,-.24-.06*push,-.126+.27*recoil))
   if k==28 and a>0:foot.y-=.22*ease(f,27,47);foot.z+=.07*sin(pi*ease(f,27,47))
  if k==2:foot.y-=.235*ease(f,1 if a>0 else 9,11 if a>0 else 21)
  if k==76:
   t=ease(f,104+(a+1)*4,115+(a+1)*4)-ease(f,136+(1-a)*4,146+(1-a)*4)
   foot.y+=t*.53;foot.z+=.075*sin(pi*t)
  goals.append((v,foot))
 return center,R,goals
def staff(k,f,c,u,F,B):
 # 杆沿持枪手后端朝枪尖为正。枪花单独以角度小圆驱动，直刺时锁尖高。
 if k==1:
  ph=2*pi*ease(f,12,32);attack=ease(f,32,44)-ease(f,49,68)
  size=.062*(ease(f,6,12)-ease(f,32,36))
  pole=unit(-Y+X*(.166+size*cos(ph))+Z*(.042+size*sin(ph)),F)
  mid=V((-.227,-.24-.291*attack,1.244))
 elif k==2:
  pole=unit(F+.17*B+u*mix(f,(1,-.48),(20,-.62),(35,.05),(45,.204),(67,.055)),F)
  mid=c+.425*u+F*(.201+.214*(ease(f,32,45)-ease(f,50,67)))
 elif k==3:
  pole=unit(-F+u*mix(f,(1,-.12),(18,.46),(45,.41),(65,-.08)),F)
  mid=c+.33*u+.198*F
 else:
  pole=unit(-F+u*mix(f,(1,.04),(18,.77),(36,-.8),(44,-.31),(54,.27),(70,.06)),F)
  mid=c+.43*u+.23*F+u*mix(f,(1,.02),(19,-.104),(38,.108),(53,-.066),(70,0))
 return mid,pole
O=V((-.183,-.52,1.342))
# 仅选取原文几种节奏。定位点是几何替身，非独立穴位教学。
samples=[(26,O,V((0,-.24,-.971))),(44,O+V((0,.0756,-.047)),V((0,-.74,-.67))),(59,O+V((0,.0643,-.21)),V((0,-.99,-.12))),(74,O+V((0,.183,-.34)),-Y),(89,O+V((0,.1861,-.395)),-Y),(95,O+V((0,.1581,-.46)),-Y),(101,O+V((0,.1584,-.523)),-Y),(132,O+V((0,.17,-.44)),-Y),(153,O+V((-.172,.0536,-.318)),V((-.18,-.91,-.38)))]
def fingerpose(f,a):
 c,R,_=stance(76,f)
 if a>0:return unit(-X+.19*Z,-X),c+V((.107,-.202,.35))
 if f<10 or f>165:return unit(-Y+.65*Z,-Y),c+V((-.204,-.256,.432))
 knots=[]
 for n,P,A in samples:
  A=A.normalized()
  retreat= .086 if n in (89,95,101) else .15
  distance=.176 if n!=132 else .58
  for df,extra in [(-3 if n in (89,95,101)else -7,retreat),(0,0),(3 if n in (89,95,101)else 6,retreat)]:
   knots.append((n+df,P-(distance+extra)*A,A))
 neutral=V((-.204,-.256,1.26))
 knots=[(9,neutral,unit(-Y+.65*Z,-Y))]+knots+[(166,neutral,unit(-Y+.65*Z,-Y))]
 knots.sort(key=lambda t:t[0])
 for (i,H,U),(j,T,W) in zip(knots,knots[1:]):
  if i<=f<=j:
   t=ease(f,i,j)
   return unit(U.lerp(W,t),-Y),H.lerp(T,t)
def flick(f,a):
 if a>0:return -Y,V((.04,-.408,1.2341))
 return -Y,V((.059,-.239-.03*ease(f,19,29),1.27))
def rodcurve(k,f,t):
 reach=ease(f,8,54 if k==57 else 42)
 launch=(f-60)*.098 if k==81 and f>60 else 0
 x=(.32+.16*reach)*t
 return V((x,-.31-launch,1.13+.195*(1-reach)*(1-t*t)))
def rod(k,f,a):
 x=rodcurve(k,f,a)
 v=unit(x-rodcurve(k,f,a*.78),X)*a
 if k==81:
  t=ease(f,46,60)
  x.x*=1-.89*t;x.y+=.09*sin(pi*t)+max(0,f-60)*.098
  x.z+=.07*sin(pi*t)
 return x,v
def special(k,f,P,wd,place):
 if k in (1,2,3,4):
  flutter=sin(f*.72)*(.18 if k==1 and f<34 else .07)
  place('缨',P+1.37*wd,wd+X*flutter+Z*(.128+.072*cos(.53*f)),f)
 if k==1:place('避让',V((0+.55*ease(f,31,42),-1.946,1.30)),Z,f)
 if k==76:place('受术',O,Z,f)
 if k==93:
  for i,launch in enumerate([20,38]):
   if f<=launch:axes['iron'+str(i)]=P.copy()
   shift=V((.144 if i else -.13,-1,-.087 if i else .12))
   place('rod'+str(i),axes['iron'+str(i)]+shift*(.16*max(0,f-launch)),shift,f)
 if k==77:place('飞剑',V((.04,-.4514-.14*max(0,f-29),1.27)),-Y,f)
 if k in (57,81):
  for i in range(9):span('rod'+str(i),rodcurve(k,f,i/4.5-1),rodcurve(k,f,(i+1)/4.5-1),f,place)
def view(c,at,eye,scale):
 c.location=V(at)+V(eye);c.rotation_euler=(-V(eye)).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
def finish(item,act,pts):
 k=int(item['id'][1:]);typ=item['tool'];s.camera=cam
 view(cam,(0,-.12,1.1),(5.2,-4.6,1.8),3.65 if typ not in held else 4.92)
 if k==1:view(cam,(0,-.60,1.025),(-5.55,-1.86,3.3),3.94)
 if k==76:view(cam,(0,-.05,.94),(5.7,-2.85,1.94),2.76)
 if k==77:view(cam,(0,-.65,1),(5,-1.2,1.82),3.52)
 if typ=='弓':view(cam,(0,-.44,1),(6,1.8,1.34),3.66)
 view(closecam,(-.15,-.435,1.25),(4.4,-1.6,2.85),1.16)
 if k==1:view(closecam,(-.205,-.385,1.245),(-3.4,-.82,3.52),1.12)
 if k==76:view(closecam,(-.158,-.343,1.22),(-4.2,-.21,1.07),.94)
 if k in (67,68,149,109,146):
  pt=pts[len(pts)//2][1]
  view(closecam,pt,(-3.8,-2.9,2.12),.98)
 if k==77:view(closecam,(0,-.472,1.25),(-3.1,-1.4,2.8),.91)
 act['角色编号']=item['key'];act['道具']=typ;act['原著行']=item['line'];act['版本']='手部复排'
 s['预演限制']='人偶预演。姿态、接触和换手推演，非镜头验收。'
 s.frame_set(26 if k==76 else 40 if k==1 else 23)
 s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=2;s.cycles.use_denoising=True
 for sc in bpy.data.screens:
  for a in sc.areas:
   if a.type=='VIEW_3D':
    reg=a.spaces.active.region_3d
    reg.view_perspective='CAMERA';reg.view_camera_zoom=9
