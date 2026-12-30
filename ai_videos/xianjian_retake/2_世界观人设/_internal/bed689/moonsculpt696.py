"""原创片场石雕。造像面朝 +X，衣褶、掌指、眉眼、须弥座作为可编辑的独立分组。"""
from moonlib696 import *
def carving(R,center,size,pose,outer=False,facing=0):
 seated=pose==0
 M=R.M
 fabric='green' if outer else 'cast' if seated else 'pale'
 shadow='bronze' if outer else 'ore' if seated else 'rim'
 face=fabric
 hair=shadow if seated else fabric
 C=V(center);G=Matrix.Rotation(facing,3,'Z')
 def P(x,y,z):return C+G@V((x*size,y*size,z*size))
 def A(n,x,y,z,a,b,c,m,rot=(0,0,0),N=27,K=19):
  return R.ball(n,*P(x,y,z),a*size,b*size,c*size,m,(G@Euler(rot).to_matrix()).to_euler(),N,K)
 def curve(n,pts,r,m,cyclic=False):return R.thread(n,[P(*q) for q in pts],r*size,M[m],True,cyclic)
 def L(n,z,profile,m,N=42):
  return R.lathe(n,*P(0,0,z),[(h*size,r*size)for h,r in profile],M[m],N)
 def form(n,sections,m,ribs=0,N=56):
  verts=[];faces=[]
  # Catmull-Rom profile with mirrored tangents at the ends
  for j in range((len(sections)-1)*4+1):
   i=min(len(sections)-2,j//4);t=j/4-i
   def inter(k):
    a,b,c,d=(sections[p][k]for p in (max(0,i-1),i,i+1,min(len(sections)-1,i+2)))
    return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
   z,px,py,rx,ry=[inter(k)for k in range(5)]
   for u in range(N):
    a=2*pi*u/N
    val=1+ribs*(sin(14*a-z*7)+.48*sin(26*a+z*5)+.44*sin(8*a-z*7))
    verts.append(P(px+rx*val*cos(a),py+ry*val*sin(a),z))
    if j:
     r=j*N+u;l=j*N+(u+1)%N
     faces.append((r-N,l-N,l,r))
  faces.extend([tuple(reversed(range(N))),tuple(range(len(verts)-N,len(verts)))])
  return R.mesh(n,verts,faces,M[m],smooth=True)
 # stacked lotus pedestal
 b=.443 if seated else .155
 d=.614 if seated else 1
 foot=L('莲座底',0,[(0,b*.963),(.013,b),(.036,b),(.044,.95*b),(.062,.90*b),(.083,b*.945),(.093,b*.932)],shadow,72)
 foot.scale.x=d
 for s in [-1,1]:
  for i in range(26 if seated else 16):
   ang=2*pi*(i+(.5 if s>0 else 0))/(26 if seated else 16)
   r=.892*b;dx,dy=d*r*cos(ang),r*sin(ang)
   A('仰覆莲瓣',dx,dy,.055+s*.011,b*.117,b*(.128 if seated else .217),.029,fabric,(0,-s*.36,ang),14,9)
 R.rim('仰莲金线',*P(0,0,.088),b*.928*size,.0032*size,shadow).scale.x=d
 if seated:
  for s in [-1,1]:
   # crossed calves and tucked knees
   fold=A('叠膝',.025,.201*s,.185,.228,.247,.107,fabric,(-s*.124,.03,s*.14),38,22)
   # Separate coiled legs are covered with one sculpted kasaya.
   A('跏趺',.147,.053*s,.211+.017*s,.078,.24,.063,fabric,(.107*s,-.116,s*.134),31,18)
   def lap(u,v):
    phi=(u-.48)*2.69
    baseY=.015+.439*sin(v*1.532)
    width=.286*(.989-.36*v**2-.559*v**10)
    crush=cos(phi)*.279
    vz=.188+.102*sin(phi)+.032*v
    q=5.84*phi+6.7*sin(v*2.579)-6.2*v-.39*s
    amp=.0124*sin(q)+.0057*sin(2*q+.499)+.0028*sin(17*v-5*phi)
    return P(.005+(width+amp)*cos(phi),s*(baseY-.03*u+.02*amp),vz+amp*sin(phi))
   R.sheet('垂膝袈裟',lap,M[fabric],64,45,.003*s*size)
   for k in range(9):
    def wave(u):
     phi=(k/9-.51)*2.29-.599*sin(pi*u)+.321*u
     return lap(phi/2.69+.48,u)
    R.thread('袈裟卷边',[wave(u/23) for u in range(24)],.0044*size,M[fabric],True)
   for j in range(6):
    pts=[]
    for k in range(13):
     u=k/12
     pts.append((.255-.113*u*u-.008*j,s*(.009+.383*u),.243-j*.012-.039*sin(pi*u)+.023*u))
    curve('垂膝衣纹',pts,.0058,fabric)
  form('盘坐式宽袍',[(.162,0,0,.16,.238),(.257,-.025,0,.178,.239),(.354,-.017,0,.15,.192),(.474,0,0,.151,.209),(.568,0,0,.139,.217),(.623,-.013,0,.13,.176),(.663,0,0,.078,.09)],fabric,.041)
  shoulders=.567;chin=.672;head=.801;f=.117
  for i in range(6):
   curve('腰际褶',[(.045,-.188,.393-i*.011),(.139,-.121,.315-i*.01),(.16,0,.31-i*.01),(.131,.103,.338-i*.01),(.013,.183,.4-i*.01)],.007,fabric)
 else:
  form('立像裙裾',[(.083,.002,0,.101,.132),(.137,.002,.001,.085,.123),(.224,-.009,.001,.068,.088),(.384,-.009,.004,.071,.094),(.456,-.003,.003,.067,.076),(.52,.001,.001,.058,.069),(.596,.004,0,.068,.079),(.655,-.002,0,.069,.104),(.706,-.005,0,.053,.085),(.748,0,0,.036,.037)],fabric,.065,72)
  shoulders=.663;chin=.752;head=.822;f=.066
  for s in [-1,1]:
   for j in range(5):
    curve('衣裾纹',[(.061,s*(.067-.008*j),.519),(.079,s*(.083-.015*j),.437),(.063,s*(.042-.008*j),.311),(.072,s*(.052-.009*j),.234),(.092,s*(.086-.013*j),.094)],.0039,fabric)
   A('覆足',.08,.037*s,.105,.042,.027,.02,fabric)
  for j in range(5):
   curve('璎珞',[(.021,-.102,.593-j*.042),(.071,-.07,.544-j*.049),(.085,.008,.522-j*.054),(.066,.076,.556-j*.042),(.013,.096,.62-j*.043)],.0029,shadow)
  # translucent-looking stone veil carved with alternating ridges
  for s in [-1,1]:
   def veil(u,v):
    d=.059+v*.079+.007*sin(16*u-v*8)
    return P(.021-.105*u+.012*sin(7*pi*v+u*4),s*(d+.007*cos(5*pi*v+7*u)),.894-.38*v-.047*u)
   R.sheet('披帛',veil,M[fabric],17,28,.006*size)
 # collar folds drape over the shoulders rather than hovering behind the forearms
 if seated:
  for sign0 in [-1,1]:
   def collar(t,h):
    y=(.064+.117*t)*sign0
    x=.018+.139*math.sin(h*1.304)+.036*t+.0068*math.sin(t*math.tau*3.38+2.542*h)
    return P(x,y,.669-.058*t-.25*h+.021*sin(t*pi))
   R.sheet('肩襟提褶',collar,M[fabric],42,18,.009*size)
  for j in range(12):
   z=.285+j*.0147
   pts=[(.148*cos(p)+.024,.16*sin(p),z+.045*(1-cos(p)))for p in [i*.086 for i in range(-17,18)]]
   curve('胸前垂纹',pts,.007,fabric)
 # neck and head, human facial planes face +x.
 A('颈',0,0,chin-.01,f*.577,f*.638,.078,face)
 def F(u,v,w):return (.012+u*f,v*f,head+w*f)
 def facial(s,u,v,w,a,b,c,m,rot=(0,0,0)):return A(s,*F(u,v,w),a*f,b*f,c*f,m,rot,26,17)
 facial('面轮廓',0,0,0,.918,.908,1.132,face)
 facial('颔',.398,0,-.525,.477,.654,.537,face)
 for s in [-1,1]:
  facial('耳',0,s*.914,-.13,.21,.147,.429,face,(s*.02,.161,0))
  facial('耳垂',.042,s*.9,-.527,.098,.123,.258,face)
  facial('颊',.697,s*.344,-.325,.155,.335,.322,face,(0,.11,.176*s))
  facial('阖目',.812,s*.358,-.042,.105,.24,.079,face,(.084*s,.061,-.262*s))
  for lbl,z,dx,m,th in [('眉峰',.183,0,fabric,.033),('上睑',-.06,.011,shadow,.014),('下睑',-.133,-.021,fabric,.019)]:
   curve(lbl,[F(.933-.136*t**1.18+dx,.115*s+.449*s*t,z+(.116 if z>.01 else -.033)*sin(t*pi)+.064*t) for t in [0,.18,.37,.59,.8,1]],th*f,m)
  facial("鼻翼",.932,.11*s,-.301,.103,.103,.071,face)
  if not seated:
   curve('耳珰',[F(.11,s*.964,-.321),F(.144,s*.989,-.611),F(.125,s*.971,-.96)],.024*f,shadow)
 facial('鼻梁',.914,0,-.113,.148,.103,.305,face,(0,-.293,0))
 facial('鼻尖',1.01,0,-.303,.131,.148,.099,face)
 for h,m,t in [(-.564,face,.056),(-.61,shadow,.016),(-.644,face,.044)]:
  curve('微抿',[F(.913-.092*abs(u)**1.8,.283*u,h+.065*u*u+.012*cos(u*2*pi))for u in [-1,-.7,-.37,0,.37,.7,1]],f*t,m)
 facial('发髻',-.122,0,.571,.89,.895,.723,hair)
 if seated:
  facial('顶髻',-.104,0,1.206,.54,.564,.328,hair)
  for j in range(7):
   for i in range(23):
    a=math.tau*(i+.46*(j%2))/23;d=.936*sqrt(1-(j/7.5)**2)
    facial('螺髻',d*cos(a)-.056,d*sin(a),.485+.136*j+.053*cos(a),.122,.121,.098,hair)
 else:
  facial('云髻',-.12,0,1.409,.642,.743,.838,hair)
  for j in range(4):
   R.rim('冠饰',*P(*F(-.08,0,.933+.181*j)),(.899-j*.066)*f*size,.049*f*size,fabric)
  for i in range(13):
   t=(i-6)/7*pi/2
   facial('冠珠',.689*cos(t),.797*sin(t),1.094+.269*cos(t),.119,.134,.269,fabric)
  facial('顶珠',0,0,2.14,.176,.18,.306,fabric)
 # sleeves, layering and hands; each figure has a different mudra
 for s in [-1,1]:
  if seated:
   shoulder=V((-.008,.19*s,shoulders));elbow=V((.079,.278*s,.349));wrist=V((.227,.065*s,.448))
   hand=V((.256,.018*s,.487));rr=.065
   curve('胸襟',[(.019,.129*s,.635),(.119,.133*s,.595),(.149,.104*s,.507),(.176,.03*s,.432)],.014,fabric)
  else:
   shoulder=V((0,.085*s,shoulders));elbow=V((.026,.121*s,.532))
   if pose*s>0:wrist=V((.116,.018*s,.547));hand=V((.137,.001*s,.562))
   else:wrist=V((.117,.049*s,.628));hand=V((.14,.046*s,.658))
   rr=.042
   curve('披肩',[(0,.06*s,.728),(.036,.101*s,.69),(.056,.085*s,.626),(.081,.015*s,.601),(.081,-.018*s,.534)],.007,fabric)
  for a,b,scale in [(shoulder,elbow,1.055),(elbow,wrist,.97)]:
   v=b-a;q=v.to_track_quat('Z','Y')
   A('宽袖',*((a+b)/2),rr*scale,rr*scale,v.length*.5+rr*.376,fabric,q.to_euler(),26,19)
   def sleeve(t,h):
    angle=t*math.tau
    radius=rr*(.981-.163*h+.107*sin(h*pi)+.042*sin(9*angle+h*3)+.037*sin(22*h+sin(2*angle)*1.34))
    return P(*(a+(b-a)*h+q@V((radius*cos(angle),radius*sin(angle),0))))
   R.sheet("袖褶浮雕",sleeve,M[fabric],54,27,.0018*size)
   for k in range(3):
    pos=a.lerp(b,.35+.15*k)
    R.rim('袖褶',*P(*pos),rr*size*(.909+.051*sin(k)),rr*.042*size,fabric,(G@q.to_matrix()).to_euler())
  if seated:
   # Bell sleeve and the silk gathered at each wrist, spilling in long arcs to the knee.
   def cape(u,v):
    a=u*math.tau
    along=.054+.169*v
    across=.253-.183*v
    top=.457-.007*v-.038*sin(pi*v)
    base=.198+.034*v+.034*sin(pi*v)
    phase=7*math.tau*v+2.82*sin(a)-a*.78+1.167
    fold=.006*sin(phase)+.003*sin(2*phase+1.03)+.001*cos(2.278*phase)
    x=along+(.127-.071*v+fold)*cos(a)+.019*sin(a)
    y=across+.074*cos(a)+fold*.355+.034*sin(a)*(1-v)
    z=base+(top-base)*(.5+.5*sin(a))+.034*cos(a)+fold
    return P(x,s*y,z)
   R.sheet('长袖袈裟',cape,M[fabric],66,88,.0046*size)
   for j in range(6):
    R.thread('衣纹浅线',[cape(.687+.058*j+.041*sin(i*.17+j*.92),i/31)for i in range(32)],.0029*size,M[fabric],True)
   def mantle(u,v):
    # From neck to wrist to the outside of the thigh
    width=.042+.103*v+(.213*v-.028)*sin(u*2.005)+.154*u**5
    y=width-.063*v*u**7
    z=.652-.034*v-.411*u+.028*sin(pi*v)*sin(pi*u*.747)-.042*u*sin(pi*v)
    x=.026+.149*sin(u*pi*.591)+.0104*sin(6.184*pi*v+4.023*u)-.024*v+.042*u-.137*u*v**4
    return P(x,y*s,z)
   R.sheet('袈裟肩帛',mantle,M[fabric],55,61,.0051*size)
   for i in range(9):
    R.thread('袈裟起伏',[mantle(t/43,.069+i*.103+.018*sin(.159*t+.86))for t in range(44)],.0025*size,M[fabric],True)
   for i in [0,1]:R.thread('披帛滚边',[mantle(t/43,i)for t in range(44)],.0056*size,M[fabric],True)
  if not seated:
   A('垂袖',-.024,s*.111,.423,.062,.044,.182,fabric,(-.16*s,.187,.145*s))
   curve('长披帛',[(.037,.121*s,.529),(.03,.151*s,.437),(.023,.135*s,.275),(-.026,.13*s,.165)],.017,fabric)
  R.rod('手腕',P(*wrist),P(*hand),f*.216*size,M[face],f*.19*size,N=18)
  A('手掌',*hand,f*.207,f*.193,f*.281,face,(0,.19,.276*s))
  for j in range(4):
   tip=hand+V(((j-1.5)*f*.087,-f*.127*s,f*(.343+.126*sin(pi*j/3))))
   mid=tip*.56+hand*.44+V((.002,.002*s,0))
   curve('修指',[hand,mid,tip],f*.056,face)
  curve('拇指',[hand+V((f*.163,0,-.01)),hand+V((f*.25,-f*.124*s,.002)),hand+V((f*.19,-f*.269*s,.013))],f*.077,face)
 return foot

