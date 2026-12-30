from surface_pass import *
def bankdetail(R):
 R.zone('lotus','10 · 宫外长桥、两岸与莲潭');R.group('design','团莲柱头、双面石雕栏板及榫缝',True)
 random.seed(68193)
 s=R.scene
 # Translate the continuous original bridge and all extensions, not just rail posts.
 xs=[];remove=[]
 for o in list(s.objects):
  tag=o.get('part');nm=o.name
  if tag in ('stonegate.bridge','lotus.span','lotus.landing','lotus.nymphaea')and not nm.startswith(('岸边土层','池床')):
   o.location.x+=.67
   if nm.startswith(('石栏望柱','莲苞柱头','莲苞托','云栏')):
    o.location.y=-14.464+(o.location.y+14.464)*1.374/1.431
    if nm.startswith('云栏'):o.scale.y*=1.374/1.431
   if nm.startswith('莲苞柱头'):xs.append(tuple(o.location))
   if nm.startswith('团草'):remove.append(o)
  if nm.startswith(('圆砾散铺','石径褐土')):
   for v in o.data.vertices:
    t=min(1,max(0,(-v.co.y-2.7)/5.24));v.co.x+=.67*t*t*(3-2*t)
    if nm.startswith('圆砾散铺'):v.co.z=v.co.z*.652-.006
   o.data.update()
  if nm.startswith('石径褐土')and not o.location.length:pass
 if remove:bpy.data.batch_remove(ids=remove)
 print('栏望柱',len(xs),flush=True)
 relief=Earth(R)
 tone=goldstone('浅青阴刻','94907E',.69,.011)
 base0=R.M['wall']
 # A carved bud is made of two staggered rings of overlapping high-relief petals.
 def tube(m,seq,r=.012):
  for a,b in zip(seq,seq[1:]):relief.rod(m,a,b,r,r,7)
 for x,y,z in xs:
  for j in range(8):
   a=T*j/8;d=Vec((cos(a),sin(a),0));perp=Vec((-sin(a),cos(a),0))
   def curve(q):
    pitch=.16+(q**.855)*2.332;rr=.148*sin(pitch)
    return Vec((x,y,z-.14*cos(pitch)))+d*rr+perp*.039*sin(q*T)
   tube(tone,[curve(k/11) for k in range(12)],.009)
   for side in (-1,1):
    pts=[]
    for k in range(13):
     a0=k*T/12.;w=.027*(1-k/19.)
     p=curve(.505)+perp*(.036*side+w*cos(a0))+Vec((0,0,.02+w*sin(a0)))
     pts.append(p)
    tube(base0,pts,.008)
  for j in (-1,1):R.rim('莲苞压线',x,y,z-.112+j*.011,.103,.009,tone,N=23,K=6)
 for side in (-1,1):
  x=3.54+side*1.214
  for i in range(20):
   yc=-15.151-i*1.374
   for sign in [1,-1]:
    xx=x+sign*.059
    for j in range(3):
     y=yc+(j-1)*.358
     for q in [1,-1]:
      def spiral(u):
       angle=u*pi*2.31*q;r=.096*(1-u*.814)
       return xx,y+q*(.074+cos(angle)*r),.535+r*sin(angle)
      tube(tone,[spiral(k/19)for k in range(20)],.01)
     tube(base0,[(xx,y+.153*cos(k*T/26),.536+.113*sin(k*T/26))for k in range(27)],.007)
 relief.flush('复瓣式如意纹 · 勾云',True)
 # Grow a soft edge around the actual pebbles and bridge abutment.
 R.zone('stonegate','03 · 水月宫门与门前路');R.group('gardenedge','断续湿草、花瓣、竹丛和竹影')
 N=Grove(R)
 for j in range(7401):
  x=U(-11.685,11.682);y=U(-13.862,.311)
  t=min(1,max(0,(-y-2.7)/5));gap=abs(x-3.54*t*t*(3-2*t))
  if gap<.768+U(.0,.36) or -6.86<y<-5.864 and abs(x)>3.7 and j%4:continue
  if abs(y)<.3 and abs(x)<6.6:continue
  N.grass(x,y,-.019,6,.077,U(.062,.192))
 for j in range(3800):
  a=U(.02,13.83);t=min(1,max(0,(a-2.7)/5.));r=U(.876,1.387) if a>5.36 else U(.754,1.055)
  x=3.54*t*t*(3-2*t)+random.choice([-1,1])*r
  if j%4:N.grass(x,-a,-.021,4,.097,U(.075,.196))
  else:
   w=U(.017,.064)
   N.leaves.rock(random.choice(N.grey),(x,-a,-.019),(w,w*.698,.023),6,3,.101)
 for j in range(810):
  x=3.54+U(-1.214,1.216);y=U(-13.69,-13.031)
  N.geo.rock(random.choice(N.grey),(x,y,-.023),(U(.033,.09),U(.03,.074),.043),7,4,.093)
 N.geo.flush('小砾延接',True)
 for side in [-1,1]:
  for i in range(23):
   x=side*U(9.472,12.17);y=U(-12.931,-8.54)
   a=Vec((x,y,-.118));b=a+Vec((U(-1.1,1.5),U(-.9,.8),U(5.7,9.62)))
   N.geo.rod(random.choice(N.tree[:4]),a,b,.072,.027,11)
   for j in range(18):
    v=j/18.;pt=a.lerp(b,v);rr=(.072-.04*v)*1.066
    N.geo.rod(N.tree[3],pt,pt+Vec((0,0,.02)),rr,rr,9)
    if j<5:continue
    az=U(0,T);q=pt+Vec((cos(az),sin(az),U(.1,.7)))*U(.34,1.47)
    N.geo.rod(N.tree[2],pt,q,.013,.003,5)
    for k in range(22):
     w=az+U(-1.84,1.84)
     N.leaves.leaf(random.choice(N.tree),q.lerp(pt,U(-.036,.771)),Vec((.284*cos(w),.284*sin(w),U(-.17,.021))),.024,.029)
 N.flush('竹影')
def install(R):
 bankdetail(R)
 bank=graft(R);species(R,bank)
 from strand import contour
 contour(R,bank)
 art(R)
 R.scene['庭院']='门槛为坐标原点，入口朝南；护像中心靠近 x=3.64，长桥中心 x=3.54，石径向东弯。'
