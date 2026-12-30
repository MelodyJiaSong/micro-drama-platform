from scout import *
from concurrent.futures import ThreadPoolExecutor
O=I/'tidewalk';O.mkdir(exist_ok=True)
a32=[(0,0),(50,1.62),(90,3.1),(124,4.36),(208,4.65),(272,5.7),(305,6.35),(338,7.4),(368,9.2),(382,10.17),(400,11.06),(404,11.27),(420,11.91),(446,12.22),(495,12.58),(524,13.64),(540,14.01),(559,14.38),(571,14.8),(585,15.1),(598,15.68),(606,16.01),(613,16.37),(631,17.12),(650,17.8),(688,18.85),(720,19.86)]
a33=[(0,19.86),(38,20.65),(65,21.56),(91,22.5),(108,22.8),(148,23.31),(206,24.05),(231,24.89),(238,25.13),(249,25.93),(283,27.81),(318,28.68),(337,29.18),(350,29.61),(355,29.8),(364,30.39),(374,30.99),(381,31.50),(399,32.31),(427,33.01),(461,33.64),(478,34.21),(483,34.57),(486,34.76),(501,35.96),(518,36.65),(532,37.24),(539,37.84),(563,38.82),(575,39.57),(578,39.76),(587,40.29),(608,41.43),(647,42.9),(720,48.5)]
parts={32:[(0,'停下来听风'),(64,'枝叶顺风倒向海边'),(109,'一簇叶子逆行'),(181,'盯住落点'),(237,'林中忽然安静'),(285,'落叶底下有动静'),(313,'两点红光'),(345,'屈膝举刀'),(383,'小怪蹬地跃起'),(400,'刀背接住第一扑'),(422,'卸力退半步'),(455,'稳住呼吸'),(527,'第二扑让开中线'),(560,'小怪触地回身'),(590,'回扑时斜劈'),(615,'小怪落地，叶片散开'),(661,'等了一会，只听见水声')],
33:[(0,'远处的叶丛开始隆起'),(49,'大妖从树后走出'),(93,'空地两端对峙'),(128,'卷起叶片'),(173,'风柱离地'),(204,'横穿空地'),(232,'举刀挡风，重心失守'),(254,'风过才站稳'),(290,'大妖跃过空地'),(328,'右藤扬起'),(352,'架开右藤'),(376,'伏身让过横扫'),(411,'看出藤条回收的间隙'),(464,'等它绷直'),(484,'进步断藤'),(517,'第二根藤回扫'),(534,'低头换步'),(563,'转髋反斩'),(589,'大怪倒下'),(632,'绕过残藤，望见荷塘')]}
def prepare(n):
 key='tide%d'%n;d=O/key;d.mkdir(exist_ok=True)
 prev=I/'breeze45'/('ep1_s%d_g1'%n)
 src=(prev/'anim.py').read_text('utf8')
 head=src[:src.index('rec=json.loads((here.parent')].replace('end=384','end=720').replace('end=546','end=720')
 tail=src[src.index('# Generate editable scene'):].replace('scene.frame_set(98)','scene.frame_set(399)' if n==32 else 'scene.frame_set(215)')
 stage=(I/'breeze45/gust.py').read_text('utf8')
 def splice(t,a,b,rep):return t[:t.index(a)]+rep+t[t.index(b,t.index(a)):]
 stage=stage.replace('13.25,0,-.081','20.75,0,-.081').replace('5.7+j//5*2.21','12.56+j//5*2.21')
 stage=stage.replace('xyz(6.47,.02,.24)','xyz(12.89,.02,.24)')
 stage=stage.replace('def track(t):','def track(t):\n u0=FRAME/24.;ff=FRAME;first=rec["n"]==32\n shifted=0. if first else 6.24*(1.-smooth(290,325,ff))')
 stage=stage.replace('  u=smooth(a,b,t);z=sin(pi*u);lift+=z','  u=smooth(a,b,t);z=sin(pi*u);lift+=z')
 stage=stage.replace(' feet={i:',""" if first:
  for i,aa,bb,cc,dd in [(1,521,536,555,576),(-1,527,542,563,581)]:
   v=pulse(ff,aa,bb,cc,dd)
   foot[i]+=xyz(-.16*v,.737*v,.137*sin(pi*v))
 feet={i:""")
 stage=stage.replace(' x=(foot[-1]',""" avoid=pulse(ff,521,539,557,576) if first else 0.
 dodge+=.84*avoid
 x=(foot[-1]""")
 stage=stage.replace(' grip=actor(clock,p,tilt,yaw,feet,p+right,p+left,.19*sin(t*2)-.25*dodge)',""" scan=ease([(0,.26),(32,.66),(53,-.54),(85,-.24),(130,.31),(190,-.35),(213,-.34),(239,.23),(272,-.16),(307,0),(520,0),(550,-.57),(579,0),(624,.16),(669,.33),(719,-.16)],ff) if first else .125*sin(clock*2)
 yaw+=.41*scan
 if first:
  tilt+=.108*pulse(ff,137,202,240,293)
  p.z+=.017*sin(u0*4.1)
 grip=actor(clock,p,tilt,yaw,feet,p+right,p+left,scan-.09*dodge)""")
 stage=stage.replace('rz(look)@ry(-tilt*.45+.076)','rz(look)@ry(-tilt*.44+.10+(.195*pulse(FRAME,123,181,371,385) if rec["n"]==32 else 0))')
 stage=splice(stage,' small=vecs',' if t>=17.83:',""" if first:
  # A standing leaf turns over in the slipstream. The creature isn't revealed until frame 285.
  if ff<313:
   for j in range(29):
    w=u0-j*.127
    if w<0:continue
    backwards=j in [8,9,11,14,16,21,25,28]
    b=smooth(4.16,7.45,u0-.024*j) if backwards else 0.
    # Normal drift is towards the sea (-X), amber strays travel inland (+X).
    xx=3.91-1.05*w+.2*sin(j*7)+b*(1.24*w-2.35)
    yy=.23+.54*sin(.97*j)+.21*sin(w*3+j)
    zz=max(.027,(2.07-.302*w)+.105*cos(j+4*w)+b*.072)+.23*sin(pi*b)
    if backwards and u0>7.25:
     v=smooth(7.25,9.4,u0)
     xx=lerp(xx,1.81+.34*sin(j),v);yy=lerp(yy,.07+.22*cos(j),v);zz=lerp(zz,.039,v)
    ell(fx,'leaf'+str(j),xyz(xx,yy,zz),(.13*(1.-.99*smooth(274,313,ff)),.049*(1.-.99*smooth(274,313,ff)),.013),saffron if backwards else fern,rz(w+2*j)@ry(.4*sin(w*4)))
  if 270<=ff<657:
   spawn=smooth(282,309,ff)
   fold=pulse(ff,356,381,383,389)+pulse(ff,508,526,530,534)
   r=.428*max(.013,spawn)*(1.-.975*smooth(625,655,ff))
   # Two distinct ballistic approaches and a low rebound. Hero steps out of the second line.
   def arc(a,b,t,h):u=clamp((t-a)/(b-a));return 4*h*u*(1-u)
   base=vecs([(0,(1.82,.10,-.21)),(305,(1.82,.10,0)),(358,(1.73,.06,0)),(382,(1.93,.03,-.078)),(401,(.61,-.287,.95)),(419,(2.23,.10,0)),(511,(2.12,-.46,0)),(530,(2.35,-.62,-.06)),(558,(-.80,-.72,0)),(570,(.12,-.69,0)),(585,(2.05,-.19,0)),(596,(1.95,-.18,.015)),(607,(1.11,-.13,.48)),(626,(2.45,.53,0)),(652,(2.47,.55,.02))],ff)
   base.z+=arc(383,400,ff,.81)+arc(402,419,ff,.42)+arc(530,558,ff,1.62)+arc(558,586,ff,.55)+arc(596,606,ff,.29)+arc(606,626,ff,.55)
   base=lerp(base,grip+direction*.52+xyz(.245,0,-.266),pulse(ff,396,400,402,406))
   base=lerp(base,point+xyz(.195,0,-.19),pulse(ff,603,605,607,610))
   if ff>=558 and ff<585:
    base.y-=.58*sin(pi*(ff-558)/27)
   monster(1,base,u0,r,-.12-.55*fold+.60*recoil+2.*smooth(610,631,ff),smooth(306,317,ff))
   if ff>395:debris(xyz(.74,-.11,1.48),(ff-400)/24,1)
   if ff>579:debris(xyz(1.21,-.246,.916),(ff-606)/24,1)
   if ff<361:
    for j in range(11):
     theta=2*pi*j/11;rr=.27+spawn*.42
     ell(fx,'sheath'+str(j),xyz(1.82+rr*cos(theta),.1+rr*sin(theta),.061+.073*sin(pi*spawn)),(.205,.091,.032),fern,rz(theta)@ry(.23))
  if ff>=649:
   for j in range(9):
    ell(fx,'quiet'+str(j),xyz(2.40+.26*sin(j),.48+.25*cos(j),.043),(.091,.031,.012),lime,rz(j))
 if not first:
""")
 stage=stage.replace(' if t>=17.83:\n  f=geom','  f=geom').replace('cycle=(FRAME+round(rec[\'offset\']*24)-426)/24','cycle=(FRAME-108)/24')
 stage=stage.replace('3.60-2.83*smooth(3.02,5.64,cycle)','9.40-8.32*smooth(3.02,5.64,cycle)')
 stage=stage.replace('center=xyz(3.86,.30+2.3*(1-smooth(19.15,21.83,t)),0)','''hop=sin(pi*clamp((ff-290)/35))
  emerge=smooth(5,46,ff)
  center=xyz(3.86+shifted,.30+2.18*(1-emerge),1.65*hop-.30*(1-emerge))''')
 stage=stage.replace('tip=xyz(3.34,center.y+i*.98,.24)','tip=xyz(3.34+shifted,center.y+i*.98,.24+1.58*hop+.34*(1-emerge))').replace('   if i<0:\n    v=lerp','   if ff<325:v=lerp(tip,v,smooth(312,325,ff))\n   if i<0:\n    v=lerp')
 stage=stage.replace('smooth(21.62,22.36,t)','smooth(30,60,ff)').replace('.784-.32*collapse','(.85-.39*collapse)*(.39+.61*emerge)')
 stage=stage.replace('   if i<0:', '   if i<0:').replace('tip=xyz(3.34+shifted,center.y+i*.98,.24+1.58*hop+.34*(1-emerge))','tip=xyz(3.34+shifted,center.y+i*.98,.24+1.58*hop+1.12*(1-emerge))')
 stage=stage.replace('  debris(xyz(2.76','  if 325<=ff<350:debris(xyz(3.72,.16,.05),(ff-325)/24,0)\n  debris(xyz(2.76')
 stage=splice(stage,' focus=xyz(.74+.52*x',' return p,cam,focus,lens', (O/'camera.txt').read_text('utf8'))
 stage=stage.replace('s=33\ntrees()',"""s=33
trees()
# Layered forest floor and ferns with space left clear for the attack.
rng=random.Random(317)
joint=xyz(-2.58,2.16,-.13)
for j,tip in enumerate([xyz(-2.37,2.08,1.25),xyz(-1.53,2.05,2.61),xyz(-1.92,1.98,4.13),xyz(-1.64,2.2,5.88)]):
 link(fn,'oldwood'+str(j),joint,tip,.32-j*.043,(.236,.297,.294))
 if j==2:
  link(fn,'spur',joint,joint+xyz(1.32,.27,.93),(.20,.08),rock,'taper')
  ell(fn,'spurleaf',joint+xyz(1.53,.39,1.04),(1.06,.73,.47),(.176,.422,.324))
 joint=tip
for j in range(28):
 x=rng.uniform(-4.8,14.2);y=rng.uniform(1.51,3.67)
 if x>8 and y<2.6:continue
 for a in range(7):
  z=rz(a*.91+.36*j)@ry(-(.12+.58*rng.random()));r=rng.uniform(.12,.37)
  ell(fn,'brush%d_%d'%(j,a),xyz(x,y,.02)+z@X*r,(r,.086,.017),(.11,.37,.235) if a%2 else (.19,.51,.277),z)
for j in range(105):
 x=rng.uniform(-5.8,12.5);y=rng.uniform(-1.37,1.54)
 ell(fn,'litter'+str(j),xyz(x,y,.013),(.063,.022,.008),(.51,.417,.26) if j%2 else (.29,.39,.18),rz(j))""")
 (d/'anim.py').write_text(head+stage+'\n'+tail,'utf8')
 gpu=(prev/'gl.py').read_text('utf8').replace('3.60-2.83*smoothstep','9.40-8.32*smoothstep').replace(".value=t-1.75;",".value=t-4.50;").replace('scale=16 if 3.<t<29.64 else 6.3','scale=16')
 (d/'gl.py').write_text(gpu,'utf8')
 return d
def shoot(n):
 d=prepare(n);marks=[a for a,b in parts[n]]
 def call(cmd):subprocess.run([str(x) for x in cmd],cwd=d,stdout=log,stderr=subprocess.STDOUT,check=True)
 with (d/'log.txt').open('wb')as log:
  call(['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','-b','--factory-startup','-t','4','--python-exit-code','2','-P',d/'anim.py'])
  print('blend',n,flush=True)
  call([sys.executable,d/'gl.py','test','proof',*[(a+b)/48 for a,b in zip(marks,marks[1:]+[720])]])
  print('proof',n,flush=True)
  if 'test'in sys.argv:return
  call([sys.executable,d/'gl.py','frames',0,720])
  call(['ffmpeg','-nostdin','-v','error','-y','-framerate',24,'-i','frames/s%04d.jpg','-frames:v',720,'-c:v','libx264','-threads','5','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',O/f'motion{n}.mp4'])
  print('rendered',n,flush=True)
if __name__=='__main__':
 wr(O/'plan.json',{'tide'+str(n):dict(n=n,sub=1,offset=0,frames=720,times=[t/24 for t,name in parts[n]],knots=a32 if n==32 else a33,shots=[name for t,name in parts[n]])for n in (32,33)})
 with ThreadPoolExecutor(2)as ex:list(ex.map(shoot,[n for n in (32,33) if len(sys.argv)==1 or 'test'in sys.argv or str(n)in sys.argv]))

