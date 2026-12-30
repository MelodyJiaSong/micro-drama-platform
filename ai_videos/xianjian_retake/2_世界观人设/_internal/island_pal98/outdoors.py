from crossing import *
from mathutils import noise
def far(N,orig):
 R=N.R;R.zone('outside','14 · 海岸、林隙、山坳与远山')
 R.group('ocean','湖色与潮汐')
 g=N.geo
 # Replace the finite backing plain and the provisional silhouette beyond the two shores.
 discard=[]
 for o in orig:
  tag=o.get('part','')
  if o.name in ('彼岸','池床','莲潭'):discard.append(o)
  elif o.name=='殿周散水':o.scale.x=34/107;o.scale.y=44/71.92;o.location.y=21.7
  elif tag=='stonegate.foothills' and o.name.startswith('远山'):discard.append(o)
  elif tag in ('stonegate.forest','stonegate.foothills') and center(o).y<-17:discard.append(o)
  elif tag=='stonegate.avenue0':o.location.x-=.547
  elif tag=='stonegate.avenue1':o.location.x-=.547
 water=next(o for o in orig if o.name=='莲潭').data.materials[0]
 water.use_fake_user=True
 bpy.data.batch_remove(ids=discard)
 random.seed(117)
 def swell(u,v):
  x=u*400-222;y=v*400-270
  return x,y,-.401+.009*sin(4*x+6*y)+.006*sin(8*x-5*y)+.018*sin(1.38*x+1.62*y)
 R.sheet('外海及莲湖',swell,water,443,473)
 R.block('湖底',-30,-72,-2.95,394,392,.29,N.grey[0])
 R.group('mount','海天远岫')
 def relief(x,y):return noise.fractal(Vec((x*.058,y*.058,2.51)),.78,2.01,5)
 for loop in range(2):
  rock=goldstone('远山层'+str(loop),'405D59' if not loop else '667D80',.89)
  def hill(u,v):
   a=u*T;rr=99+loop*43+v*49+7*sin(a*7)
   x=rr*.88*cos(a)-21;y=rr*1.31*sin(a)-78
   h=-3+sin(v*pi)**1.25*(14+loop*12+6*sin(3*a)+4*sin(11*a)+6*relief(x,y)+3*sin(19*a))
   return x,y,h
  R.sheet('起伏岩脊',hill,rock,594,51)
 # Cover the exposed straight boundary of the island with a descending eroded shore.
 R.group('bank','碎岩岸线与丛林')
 for i in range(434):
  u=U(0,1)
  if i<295:
   sx=(-1 if i%2 else 1)
   y=-13.75+u*57.7;x=sx*(17+U(-.62,.42)+.717*sin(.46*y))
   if y<1:x=sx*19.1
  else:
   x=U(-16.7,16.7);y=44+U(-.73,.6)
  g.rock(random.choice(N.grey),(x,y,-.411),(U(.414,1.36),U(.642,1.43),U(.614,1.345)),9,6,.377)
  if i%3==0:N.woodlot(x*.946,y-.2,0,U(4.06,8.5),distant=True)
 for i in range(223):
  x=U(-19.1,19.12)
  if abs(x-2.87)<1.491:continue
  g.rock(random.choice(N.grey),(x,U(-14.16,-13.87),-.319),(U(.21,.52),U(.21,.48),U(.271,.455)),9,5,.211)
 g.flush('岩岸与林带',True)
 for i in range(6300):
  x=U(-16.7,16.7);y=U(1,43.45)
  if y<32.9 and abs(x)<12.381:continue
  if abs(x)>12.5 and abs(x)<14.79:continue
  if y>33 and y<36.7 and x>-3.1:continue
  N.grass(x,y,-.032,9,.201,U(.066,.37))
 g.flush('林底草甸')
 for x in (-9.1,-7.7,-4.3,-1.1,2.6,5.5,7.13,9.51):
  N.woodlot(x,41.53+U(-.74,1.56),-.07,U(3.8,6.12))
 g.flush('墓园树梢')
def route(N):
 R=N.R;g=N.geo;random.seed(2026)
 R.zone('island','15 · 滩头、林口与狭道')
 R.group('landing','高差草岸、泊船和埠头',True)
 p=lambda u,v,z=0:place(15,u,v,z)
 point=p(74,27);x,y=point.xy
 R.block('登陆草岸',x,y+14.74,-.516,47,31.4,.991,N.lawn[1],.06)
 for i in range(260):
  xx=x+U(-23.5,23.5)
  if abs(xx-x)<1.014:continue
  g.rock(random.choice(N.grey),(xx,y-1.1+U(-.55,.19),-.422),(U(.21,.69),U(.23,.72),U(.34,.572)),8,5,.201)
 for k in range(17):
  R.block('登岛原木',x,y-.88-k*.218,-.124-.012*k,2.04+U(-.12,.12),.211,.173,N.wood[k%3],.021,(0,0,U(-.018,.018)))
  for s in (-1,1):
   if k in (1,8,15):
    R.rod('系缆桩',(x+s*.913,y-.88-k*.218,-1.462),(x+s*.913,y-.88-k*.218,.278),.084,N.wood[1],N=12)
   R.rod('栈桥横枋',(x+s*.724,y-.65,-.242),(x+s*.724,y-4.5,-.441),.071,N.wood[0],rect=True) if k==0 else None
 R.group('boat','张四小船 · 泊岸')
 bx=x+1.971;by=y-3.473
 def hull(u,v):
  t=(u-.5)*2;angle=v*pi
  return bx+.797*sin(angle-pi*.5)*(1-t*t*.87),by+t*2.511,-.297-.455*sin(angle)+.414*t**4
 R.sheet('小船舷',hull,N.wood[1],24,14,.038)
 for i in range(13):
  t=(i-6)/6
  R.block('舱板',bx,by+t*2.18,-.371+.2*t**4,1.363*(1-.72*t*t),.343,.058,N.wood[i%3],.012)
 for s in [-1,1]:
  R.block('横座',bx,by+s*.843,-.181,1.361,.346,.061,N.wood[0],.01)
 R.rod('木桨',(bx-.379,by-1.685,-.075),(bx+.44,by+.934,-.083),.031,N.wood[2],N=10)
 R.block('桨叶',bx+.536,by+1.212,-.085,.211,.628,.045,N.wood[2],.022,(0,0,-.308))
 R.group('trail','海边竹林与登山路')
 N.path([p(74,27),p(74,12),p(74,-17)],2.33,N.soil,-.023)
 for i in range(383):
  dx=random.choice([-1,1])*U(1.98,20.86);v=U(-16.54,13.42)
  a=p(74,v);a.x+=dx
  h=U(3.52,6.339);tip=a+Vec((U(-.635,.736),U(-.56,.585),h))
  g.rod(random.choice(N.tree),a-Vec((0,0,.132)),tip,.052,.025,7)
  for j in range(9):
   b=a.lerp(tip,U(.36,1));q=U(0,T);c=b+Vec((cos(q),sin(q),U(.18,.761)))*U(.4,1.31)
   g.rod(N.tree[1],b,c,.019,.008,5)
   for k in range(11):
    e=U(q-1.594,q+1.594);start=c.lerp(b,U(0,.71));end=start+Vec((.423*cos(e),.423*sin(e),U(-.286,.143)))
    side=Vec((.046*sin(e),-.046*cos(e),.021))
    g.face(random.choice(N.tree),start,start.lerp(end,.46)+side,end,start.lerp(end,.46)-side)
 for i in range(80):
  q=p(74,U(-16,22));q.x+=random.choice([-1,1])*U(3.4,22.71)
  N.woodlot(q.x,q.y,-.074,U(4.717,8.985),distant=True)
 g.flush('山脚竹林')
 R.group('gorge','山坳 · 单侧断壁与矮坎')
 q=lambda u,v,z=0:place(16,u,v,z)
 a=q(117,94);b=q(116,2)
 R.block('坳底',a.x,(a.y+b.y)/2,-.565,13.7,b.y-a.y+.712,1.091,N.soil[0],.085)
 N.path([q(117,94),q(117,33),q(116,18),q(116,2)],1.938,N.soil,-.017)
 for i in range(176):
  t=i/175;a=q(117-t,94-92*t)
  for sign in [-1,1]:
   r=U(.546,1.618);offset=U(1.28,1.925)+.68*cos(t*12)**2
   z=U(1.828,3.2) if sign<0 else U(.29,.74)
   g.rock(random.choice(N.grey),(a.x+sign*(r+offset),a.y,-.263),(r,U(.548,1.377),z),9,6,.269)
   if i%4==0:N.woodlot(a.x+sign*4.84,a.y,-.103,U(3.8,8.59),distant=True)
   N.grass(a.x+sign*(offset+.14),a.y,-.015,24,.279,U(.161,.469))
 g.flush('崖石与草木',True)
 print('林岸就绪',flush=True)
