from roomlib import *
def bedroom(R,C):
 B=R.box;pin=R.pin
 R.group('bed','07 床铺 / 草席 / 亚麻衾',True)
 # bed in walk grid footprint 56…59 x -25…-26
 x,y=1.22,5.80
 for dx in [-.964,.964]:
  for dy in [-.46,.46]:
   h=.357
   B('榻脚',x+dx,y+dy,h/2,.098,.098,h,'焦',.006)
   B('护脚',x+dx,y+dy,.014,.102,.102,.028,'旧',.004)
   R.rod('床销',(x+dx,y+dy-.052,.289),(x+dx,y+dy+.052,.289),.009,'墨')
  B('床侧围',x+dx,y,.301,.086,.834,.109,'旧',.005)
 for dy in [-.46,.46]:
  o=B('榻牙',x,y+dy,.301,1.844,.074,.109,'旧',.004)
 for i in range(3):
  B('穿带',x+(i-1)*.604,y,.288,.066,.866,.069,'旧',.003)
 pin('矮木榻',B('床榻',x,y,.382,2.06,1.055,.054,'柜',.007))
 # Recessed sliding wooden tongue on the inside of the foot rail. Its tip is below the seat, invisible from above.
 for dy in (-.061,.061):
  B('床沿内牙',2.103,5.524+dy,.267,.072,.036,.094,'柜',.003)
 B('床沿压牙',2.075,5.524,.311,.033,.163,.025,'焦',.003)
 R.rod('拨销',(2.107,5.463,.235),(2.107,5.59,.235),.006,'暖')
 B('榻内连杆',2.164,5.524,.058,.026,.026,.367,'焦',.002)
 B('床脚连杆套',2.163,5.524,.008,.065,.061,.019,'柜',.001)
 B('撑牙',2.171,5.524,-.123,.128,.027,.043,'柜',.002)
 B('楼板内销座',2.237,5.524,-.128,.124,.068,.052,'焦',.004)
 R.rod('活销回转轴',(2.164,5.495,-.118),(2.164,5.553,-.118),.009,'焦')
 pin('草席',B('草席',x,y,.434,2.004,1.002,.05,C['mat'],.015))
 for j in [-1,1]:
  B('席布镶口',x+j*.975,y,.449,.025,1,.023,mat('棉边','735038',.81,style='rush'),.005)
  R.rod('绞篾',(x-.994,y+j*.493,.455),(x+.994,y+j*.493,.455),.006,C['mat'])
 # woven reeds cross the bed and fold over its long front edge
 straw=[mat('经'+str(i),v,.84,style='rush') for i,v in enumerate(['978061','AF9773','A68E6C','796248','A68761'])]
 verts=[];faces=[];indices=[]
 for j in range(303):
  xx=x-.969+j*.0064;idx=random.randrange(len(straw))
  a=len(verts)
  for k in range(17):
   t=(k-1)/15
   z=.4595+.00041*cos(j*.93+k*pi)+.00021*sin(j*.8)
   yy=y-.50+t
   if k==0:yy=y-.501;z=.426
   if k==1:yy=y-.50;z=.453
   for q in [-1,0,1]:verts.append((xx+q*.00312,yy,z-.0006*q*q))
   if k:
    for q in (0,1):
     v=a+(k-1)*3+q;faces.append((v,v+1,v+4,v+3));indices.append(idx)
 reeds=R.mesh('细篾织纹',verts,faces,straw[0],smooth=True)
 for m in straw[1:]:reeds.data.materials.append(m)
 for f,i in zip(reeds.data.polygons,indices):f.material_index=i
 for j in range(20):
  yy=y-.469+j*.049
  R.rod('压席边',(x-.969,yy,.46),(x+.969,yy,.46),.00095,straw[j%3],N=6)
 # slightly indented stuffed cotton bolster, tied end seams
 px=.418
 def pillow(a,b):
  t=a*2*pi;edge=(abs(2*b-1))**16
  r=.114+.0018*sin(12*t+2*b)+.002*cos(t*6-4*b)-.014*edge+.0038*sin(18*t+b)*edge
  return (px+r*cos(t),5.446+.725*b+.008*sin(t+2*b),.565+max(-.104,.109*sin(t)*(r/.114))+.0016*cos(6*t+9*b))
 pin('长圆枕',R.sheet('粗麻圆枕',pillow,C['linen'],84,61,.002))
 for k in [0,1]:
  R.thread('滚边',[pillow(i/84,k) for i in range(84)],.003,C['seam'],cyclic=True)
  def cap(a,b):
   xx,yy,zz=pillow(a,k)
   t=a*2*pi
   return (px+(xx-px)*b, yy+(2*k-1)*(.014*(1-b*b)+.004*sin(14*t)*sin(b*pi)+.004*cos(26*t)*(b*b)),.565+(zz-.565)*b)
  R.sheet('枕沿',cap,C['linen'],84,16,.002)
 # Reflected light under the bed, kept local so the latch can be read at inspection scale.
 R.light('榻下木枋返光',(1.882,5.685,.137),(2.072,5.526,.271),.94,(1,.866,.723),.152)
 # settled warm hemp cover, from Blender cloth simulation
 N,M,v,faces=json.loads((w/'fold35.json').read_text())
 q=[]
 for i,(a,b,c) in enumerate(v):
  k=i%(N+1);j=i//(N+1)
  z=max(.468 if 1.1<a<2.239 and 5.281<b<6.301 else .39,c+.002)
  q.append((a,b,z if z<.469 else .468+(z-.468)*.78))
 hemp=mat('亚麻本色','887D70',.893,style='linen')
 o=R.mesh('亚麻衾',q,faces,hemp,smooth=True)
 relax=o.modifiers.new('柔软沉降','SMOOTH');relax.factor=.52;relax.iterations=3
 su=o.modifiers.new('轻柔细褶','SUBSURF');su.levels=2;su.render_levels=2
 o.modifiers.new('棉衾厚度','SOLIDIFY').thickness=.009
 R.pin('薄衾',o)
 for vs in [[j*(N+1)+k for k in range(N+1)]for j in (0,M)]+[[j*(N+1)+k for j in range(M+1)]for k in (0,N)]:
  R.thread('绗边',[q[i]for i in vs],.0035,hemp,True)
def west(R,C):
 B=R.box;pin=R.pin
 R.group('chest','08 三屉柜 / 植物 / 木剑',True)
 x,y=.438,4.002
 for dx in [-.237,.237]:
  for dy in [-.219,.219]:
   B('侧立柱',x+dx,y+dy,.457,.055,.059,.914,'旧',.002)
   B('屉柜脚',x+dx,y+dy,.045,.059,.061,.09,'旧',.003)
 for sign in [-1,1]:B('屉柜侧',x,y+sign*.219,.50,.472,.042,.819,'柜',.003)
 B('屉柜背板',x-.238,y,.486,.044,.399,.827,'柜',.003)
 pin('三屉柜',B('柜顶',x,y,.934,.559,.525,.052,'柜',.006))
 for i in range(4):B('抽屉枋',x+.238,y,.106+.266*i,.053,.408,.027,'旧',.002)
 for i in range(3):
  h=.238+i*.266
  drawer=B('抽屉',x+.208,y,h,.095,.38,.232,'暖' if i==1 else '柜',.003)
  B('抽屉面心',x+.255,y,h,.012,.367,.213,'柜',.003)
  R.rod('铜花片',(x+.263,y,h+.027),(x+.273,y,h+.027),.028,C['brass'],N=28)
  R.rod('提环插销',(x+.267,y,h+.026),(x+.295,y,h+.026),.009,C['brass'])
  if i==1:pin('柜拉手',drawer)
  R.thread('铜环',[(x+.292+.004*sin(t),y+.033*cos(t),h-.015+.043*sin(t))for t in [2*pi*j/36 for j in range(36)]],.0055,C['brass'],cyclic=True)
 z=.960
 pin('陶盆',R.lathe('釉盆',x,y,z,[(0,.076),(.014,.082),(.023,.08),(.056,.111),(.11,.126),(.15,.115),(.172,.089),(.193,.089),(.198,.098),(.208,.098),(.21,.08),(.186,.078)],C['pot'],60))
 R.lathe('盆土',x,y,z+.185,[(0,.08),(.005,.079)],C['dark'])
 plant=[mat('绿萝'+str(j),m,.62,style='leaf')for j,m in enumerate(['394327','3A522E','2B4227','486135','394E31'])]
 def sprig(angle,d,h,curl,k):
  start=V((x+.027*cos(angle*5),y+.031*sin(angle*3),z+.186));direction=V((cos(angle),sin(angle),0));side=V((-sin(angle),cos(angle),0))
  def stem(t):return start+direction*d*(t**1.32)+V((0,0,h*(t+.62*sin(t*2.06))-curl*t*t))
  R.thread('枝梗',[stem(i/12) for i in range(13)],.0026,C['leaf'],True)
  for i in range(5):
   t=.42+.142*i
   sign=-1 if i%2==0 else 1
   a=angle+sign*U(.51,1.35)
   A=stem(t);L=U(.054,.091);r=U(.012,.024);droop=U(.012,.066);bend=U(.002,.014)
   def blade(u,v):
    w=sin(u*pi)**.64*(2*v-1)
    return A+V((cos(a),sin(a),0))*u*L+V((-sin(a),cos(a),0))*w*r+V((0,0,.036*sin(pi*u)-u*u*droop-abs(w)*bend))
   R.sheet('绿萝',blade,random.choice(plant),10,4)
   R.thread('叶脉',[blade(j/8,.5)for j in range(9)],.00066,plant[3])
 for i in range(29):sprig(i*2.4,U(.067,.205),U(.104,.224),U(.015,.169),i)
 # small wooden sword leaning against the short south side. blunt point at floor
 base=V((.216,3.58,.0));axis=V((0,.173,.985)).normalized()
 def swordpt(k):return base+axis*k
 blade=[(-.017,0,.0),(.017,0,.0),(-.036,0,.65),(.036,0,.65),(.0,-.019,.073),(.0,.019,.073),(.0,-.019,.65),(.0,.019,.65)]
 blade=[(p[0],p[2]*axis.y+p[1]*axis.z,p[2]*axis.z-p[1]*axis.y)for p in blade]
 face=[(0,1,4),(1,0,5),(0,4,6,2),(4,1,3,6),(5,0,2,7),(1,5,7,3),(2,6,3,7)]
 o=R.mesh('练习木剑',blade,face,wood('剑',2),base,b=.001)
 pin('木剑',o)
 p=swordpt(.655);B('木剑格',*p,.168,.046,.029,'柏',.006,(-.186,0,.04))
 R.rod('木剑柄',swordpt(.666),swordpt(.856),.018,'剑',N=14)
 for j in range(11):R.rod('绕柄',swordpt(.673+.0145*j),swordpt(.68+.0145*j),.019,wood('暖',2),N=14)
 R.rod('剑首',swordpt(.845),swordpt(.879),.019,'柏',N=12)
 R.group('bench','09 墙边矮凳与低格盘',True)
 x,y=1,3.50
 pin('矮凳',B('单人凳面',x,y,.319,.391,.355,.048,'暖',.006))
 for dx in (-1,1):
  for dy in (-1,1):
   R.rod('凳足',(x+dx*.163,y+dy*.153,0),(x+dx*.131,y+dy*.121,.3),.041,'旧',.047,rect=True)
  B('座撑',x+dx*.152,y,.112,.028,.29,.028,'柜')
  B('穿撑',x,y+dx*.142,.087,.301,.028,.031,'柜')
 x,y=1,2.5
 pin('低格盘',B('贴地格盘',x,y,.106,.492,.488,.136,'柜',.006))
 for dx in (-1,1):
  for dy in (-1,1):
   B('盘脚',x+dx*.191,y+dy*.189,.021,.071,.068,.042,'旧')
  B('盘耳',x+dx*.241,y,.163,.018,.494,.041,'旧')
  B('盘耳',x,y+dx*.241,.163,.47,.018,.041,'旧')
 B('刻格面',x,y,.175,.451,.451,.009,'柏',.002)
 for i in range(-6,7):
  for j in range(2):
   B('浅刻线',x+.033*i*j,y+.033*i*(1-j),.1801,.0028 if j else .398,.398 if j else .0028,.0007,C['woodcut'],.00004)
 # southwest narrow fretwork locker
 R.group('corner','10 门内西角矮柜',True)
 x,y=.453,.533
 pin('角柜',B('门内小柜',x,y,.4,.42,.484,.682,'柜',.005))
 B('门内小柜面',x,y,.761,.458,.518,.041,'旧',.004)
 B('小柜开格底',x+.21,y,.414,.013,.396,.553,'墨')
 for i in range(-5,6):B('格柜棂',x+.222,y+i*.037,.415,.012,.01,.554,'柜',.001)
 for i in range(-7,8):B('格柜档',x+.222,y,.415+.037*i,.012,.393,.009,'柜',.001)
 for i in [-1,1]:
  for j in [-1,1]:B('小柜脚',x+.178*i,y+.19*j,.037,.048,.052,.074,'旧')
  B('格门边',x+.222,y+i*.214,.413,.039,.046,.68,'柜')
  B('格门边',x+.222,y,.413+i*.303,.042,.427,.055,'柜')
def scrolls(R,C):
 B=R.box;R.group('scrolls','11 双轴墨竹',True)
 x=.083;h=1.552
 for j,y in enumerate((2.61,3.295)):
  o=B('立轴',x,y,h,.009,.448,1.408,C['paper'],.001)
  R.pin('竹画'+('甲' if j==0 else '乙'),o)
  B('画心',x+.0052,y,h,.003,.36,1.155,mat('宣纸','E3CBA3',.77,style='paper'),.0001)
  for z in (h-.707,h+.707):
   R.rod('挂轴轴头',(x,y-.246,z),(x,y+.246,z),.014,'旧',N=18)
   R.rod('纸轴',(x,y-.224,z),(x,y+.224,z),.016,C['paper'],N=18)
  R.thread('挂绳',[(x,y-.188,h+.71),(x-.032,y,h+.801),(x,y+.188,h+.71)],.0018,C['ink'])
  inks=[mat('浓淡松烟'+str(i),code,.89,style='paper')for i,code in enumerate(('362E23','49402D','594630','8F795A'))]
  for i in range(3):
   ink=inks[i] if j==0 else inks[i+1]
   a=y-.051+.045*i
   sign=1 if j==i else -1
   z=h-.572;n=(8,7,6)[i] if not j else (5,7,4)[i]
   for k in range(n):
    b=a+U(.002,.012)*sign+.009*cos(k*.593);t=z+U(.108,.152)
    R.rod('墨竹骨',(x+.0089,a,z),(x+.0089,b,t-.006),.0037-.00032*k,ink,N=6)
    if k>=2:
     for s in (1,-1):
      if k%2 and s==-1:continue
      p0=V((x+.0098+i*.00014,b,t-.01));p1=p0+V((0,U(.034,.086)*s,U(.023,.09)))
      R.rod('行笔',p0,p1,.00134,ink,.00045,N=5)
      p2=p0.lerp(p1,.52)+V((0,.039*s,-.012))
      R.rod('墨梢',p0.lerp(p1,.32),p2,.00092,ink,.00043,N=4)
      for l in range(8):
       if l==5:p1=p2
       ang=(l%5)*.75-U(1.18,.63)+.3*cos(k*2.4+l);L=U(.034,.093)
       off=V((0,L*s*cos(ang),L*sin(ang)))
       if abs((p1+off)[1]-y)>.173 or (p1+off)[2]>h+.569:continue
       R.mesh('写意竹叶',[tuple(p1),tuple(p1+off*.41+V((0,-.006*sin(ang),.010*cos(ang)))),tuple(p1+off+V((0,0,-U(.004,.017)))),tuple(p1+off*.48+V((0,.004*sin(ang),-.004*cos(ang))))],[(0,1,2,3)],ink)
    a=b;z=t

