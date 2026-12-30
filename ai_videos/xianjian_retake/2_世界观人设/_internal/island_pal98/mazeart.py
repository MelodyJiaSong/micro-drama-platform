"""按地图 6 和 25 的真实拼块建模。接驳叶、固定叶、石阵与湖底有各自的真实高度。"""
import sys,os;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from sitepack import *
from surface_pass import Grove,attach
from ecology import *
from math import radians
from estuary import view
import grid18 as grid
import random
def point18(u,v,z=0):return place(18,u,v,z)
def anchor(o,label):
 o['layout_ref']=label
 return o
def surface(o):
 o['support']=True;o['circulation']=False;return o
def materials():
 def scan(n,c,tex='mossy_rock',grain=.86,gloss=.65,blend=.51,gain=.721,depth=.011):
  m=goldstone(n,c,gloss,.01,.52)
  attach(m,tex,gain,blend,None,False,gloss,depth,grain)
  return m
 return {'brick':[scan('阴湿基石 '+str(i),c,grain=.665+i*.26,gloss=.546+U(-.04,.107),gain=.552,blend=.372)for i,c in enumerate(['555451','595A5A','615F58','686761'])],
 'chalk':scan('水桩 · 灰白条石','A4A39F',grain=.38,gloss=.48,blend=.256,gain=1.063,depth=.0036),
 'pore':scan('水桩 · 迎水面','747772',grain=.487,gloss=.31,blend=.211,gain=.688,depth=.008),
 'field':scan('台心密砾','746858','coast_sand_rocks_02',grain=.233,gloss=.618,blend=.66,gain=.684,depth=.0061),
 'lichen':scan('贴岸土与苔斑','505836','sparse_grass',grain=1.916,gloss=.794,blend=.8,gain=.727,depth=.015),
 'lip':scan('边石光面','656969',grain=.93,gloss=.44,blend=.293,gain=.686,depth=.004),
 'iron':scan('踏方石板','686B6A',grain=.397,gloss=.346,blend=.225,gain=.65,depth=.003),
 'big':scan('绝壁朱刻底石','3A3D39','mossy_rock',grain=1.38,gloss=.613,blend=.739,gain=.385,depth=.031),
 'glaze':scan('久淹岩腿','383C38',grain=.651,gloss=.329,blend=.576,gain=.377,depth=.007)}
def poly(R,name,center,r,z,t,mat,edge=.003,ratio=1,seed=0):
 # Apothem and flat faces line up with axes of the stone approach.
 shape=[(r,-.41421356*r),(r,.41421356*r),(.41421356*r,r),(-.41421356*r,r),(-r,.41421356*r),(-r,-.41421356*r),(-.41421356*r,-r),(.41421356*r,-r)]
 vv=[(x,y*ratio,h)for h in (-t/2,t/2)for x,y in shape]
 ff=[tuple(reversed(range(8))),tuple(range(8,16))]+[(a,(a+1)%8,(a+1)%8+8,a+8)for a in range(8)]
 ob=R.mesh(name,vv,ff,mat);ob.location=(center.x,center.y,z-t/2)
 if edge:
  m=ob.modifiers.new('钝口','BEVEL');m.width=edge;m.segments=2
 return ob
def platforms(R,N,M):
 p=point18;B=R.block;grid_raw=grid.pixels(6)
 R.group('platforms','阵台十二座、草台两座与四格阵眼')
 tally=[]
 for j,(u,v)in enumerate(grid.pads+grid.large+[grid.trigger]):
  g=(u,v)in grid.large;key=(u,v)==grid.trigger
  r=4.111 if g else 1.951 if key else 1.896
  c=p(u,v);idx=j+1
  anchor(surface(poly(R,'草台'if g else'石阵心',c,r,.027,.32,M['lichen'if g else'field'],.006,1.032)),'石台'+str(idx))
  poly(R,'下缘湿脚',c,r*1.002,-.284,2.556,M['glaze'],.009,1.032)
  poly(R,'伸台线',c,r*1.021,-.148,.048,M['lip'],.003,1.032)
  # Three independently jointed masonry courses follow the octagonal edge.
  for n in range(8):
   a=n*T/8;l=.828427*r
   for row,z,depth,count,w in [(0,-.133,.202,round(l/.62),.122),(1,-.374,.268,round(l/.58)+1,.129),(2,.012,.074,round(l/.414),.182)]:
    step=l/count
    for i in range(count):
     t=step*(i+.5)-l/2;dist=r-w*.48+.025
     dx,dy=(dist*cos(a)-t*sin(a)),(dist*sin(a)+t*cos(a))*1.032
     surface(B('护缘条石'if row==2 else'淹水错缝',c.x+dx,c.y+dy,z+U(-.002,.002),w,step-.009,depth,random.choice(M['brick']),.008,(0,0,a)))
  if g:
   for m in range(85):
    angle=U(0,T);radius=math.sqrt(U(.129,1))*3.49
    x=c.x+radius*cos(angle);y=c.y+radius*sin(angle)
    N.geo.rock(random.choice(M['brick']if m%3==0 else N.lawn),(x,y,.027),(U(.068,.195),U(.064,.165),U(.006,.018)),9,4,.15)
    if m%11==0:
     for _ in range(8):
      t=U(0,T);N.geo.rod(random.choice(N.tree),(x+U(-.043,.043),y+U(-.043,.043),.023),(x+.06*cos(t),y+.06*sin(t),U(.053,.118)),.009,.001,4)
  else:
   if not key:
    positions=[(i,h)for i in range(-2,4)for h in range(-2,4)if grid_raw.get((int(u)+i,int(v)+h),(0,0))[0]in(69,70)]
    for i,h in positions:
     q=p(int(u)+i,int(v)+h);surface(B('武士足下踏方',q.x,q.y,.026,.596,.636,.01,M['iron'],.005))
   for m in range(43):
    a=U(0,T);rr=U(.817,1.495)
    N.geo.rock(random.choice(M['brick']),(c.x+rr*cos(a),c.y+rr*sin(a),.026),(U(.029,.085),U(.025,.059),.011),6,3,.25)
  tally.append([idx,u,v,r])
 N.geo.flush('点缀 · 台上碎砾与湿苔',True)
 R.group('walk','八段台间石梁与踏面')
 for i,j in grid.bridges:
  a,b=[p(*grid.pads[q])for q in (i,j)]
  vec=b-a;norm=vec.normalized();angle=math.atan2(vec.y,vec.x);length=vec.length-3.672;count=round(length/.646);w=.85
  surface(B('下承连续石梁',*(a+vec*.5)[:2],-.737,length,w-.088,1.398,M['glaze'],.014,(0,0,angle)))
  for n in range(count):
   c=a+norm*(1.836+length*(n+.5)/count)
   surface(B('丁砌踏梁',c.x,c.y,-.047,length/count-.006,w,.157,M['iron'] if n%3!=1 else M['field'],.008,(0,0,angle)))
   for side in (-1,1):
    surface(B('侧护足线',c.x-norm.y*side*.371,c.y+norm.x*side*.371,-.246,length/count-.008,.093,.253,random.choice(M['brick']),.005,(0,0,angle)))
 return tally
def pillar_at(R,M,pt,depth=0):
 u,v=pt;c=point18(u,v);z=.044-depth;r=.302
 if not depth:
  surface(poly(R,'柱冠承台',c,.318,z-.013,.092,M['pore'],.004,1.051))
 shaft=poly(R,'升柱' if u==89 else '湖桩',c,r-.016,z-.023,2.861,M['pore'],.007,1.051)
 surface(shaft);shaft['cell']=list(pt)
 cap=poly(R,'水蚀白顶',c,r,z,.063,M['chalk'],.005,1.051);surface(cap)
 poly(R,'背水暗线',c,r-.01,z-.084,.019,M['lip'],.002,1.05)
 if not depth:
  for i in range(8):
   a=T*i/8
   o=R.block('细凿棱',c.x+.285*cos(a),c.y+.297*sin(a),-.232,.021,.053,.331,M['chalk'],.003,(0,0,a))
 if pt==(89,9):anchor(cap,'阵心北柱')
 return cap
def veins(R,N,net,M):
 seeded=random.Random(88103)
 veins=goldstone('碧叶金脉','7C8446',.557);ribs=goldstone('暖棕渡叶基脉','B27B44',.481)
 def pad(q,base,stroke,hero):
  u,v=q;c=point18(u,v)
  n=36 if hero else 23
  x,y=c[:2];r=U(.416,.474)if hero else U(.394,.414)
  z=-.064 if q==(80,12)else U(-.072,-.048)
  dirs=[U(.97,1.035)for i in range(n)]
  if (u-1,v)in net['cls']or (u+1,v)in net['cls']:r=min(r,.421)
  # A pad opens away from both cardinal crossing lines. Keep its original asymmetry.
  a=(seeded.randrange(4)+.5)*pi/2+.078+seeded.uniform(-.284,.284)
  def coord(i,s):
   d=a+i*(T-.156)/n
   h=1+.036*math.sin(d*4+u)+.032*math.cos(d*6+v)
   rad=dirs[i%n]*r*h*s
   return (rad*cos(d),rad*sin(d)*1.034,(.006 if s<.7 else (.015*(1+math.sin(d*5.5)*.646)+.014*s))*(s**3))
  points=[(0,0,0)]
  for j in (.232,.594,.874,1):points += [coord(i,j)for i in range(n+1)]
  faces=[(0,i+1,i+2)for i in range(n)]
  for j in range(3):
   for i in range(n):
    k=1+i+j*(n+1);faces.append((k,k+n+1,k+n+2,k+1))
  last=len(points)
  for j in (1,.926,.70,.228):
   for i in range(n+1):
    q1=coord(i,j);points.append((q1[0],q1[1],q1[2]-.025-.248*(1-j**6)))
  for i in range(n):
   k=last+i;faces.append((k-n-1,k,k+1,k-n))
   for j in range(3):
    f=k+j*(n+1);faces.append((f,f+n+1,f+n+2,f+1))
  a0=len(points);points.append((0,0,-.286))
  for i in range(n):faces.append((a0,a0-n+i,a0-n-1+i))
  edges=[0,1,1+(n+1),1+2*(n+1),1+3*(n+1),last,last+n+1,last+2*(n+1),last+3*(n+1),a0]
  faces += [tuple(reversed(edges)),tuple([i+n if i not in (0,a0)else i for i in edges])]
  o=surface(R.mesh('接驳赭叶'if hero else '浮行叶',points,faces,base,smooth=True))
  o.location=(x,y,z);o['cell']=list(q)
  if hero:o['渡点']=[list(dst)for src,dst in net['jumps']if src==q]
  if q in [(80,12),(55,12),(90,21),(90,42),(89,38),(90,32),(87,17),(79,26),(90,11),(99,1)]:anchor(o,'浮叶 %d,%d'%q)
  for i in range(0,n,2):
   def pos(t):
    p=coord(i,t);return Vec((x+p[0],y+p[1],z+p[2]+.003))
   for h,t in ((0,.591),(.591,.873),(.873,.957)):
    N.geo.rod(stroke,pos(h),pos(t),.0054*(1-.77*h),.0045*(1-.78*t),5)
   if hero and i%4==0:
    for d in (-1,1):
     p=coord(i+d,.71);N.geo.rod(stroke,pos(.56),Vec((x+p[0],y+p[1],z+p[2]+.002)),.0021,.0009,4)
  N.geo.rod(random.choice(N.tree),(x,y,z-.13),(x+.042*cos(a),y+.042*sin(a),-.567),.032,.019,9)
  return list(o.location)
 amber=[goldstone('赭色莲叶'+str(i),v,.475,.02,1.58)for i,v in enumerate(['925432','794329','A05D35','915337'])]
 padset=[goldstone('浮莲'+str(i),v,.437,.01,1.3)for i,v in enumerate(['51602B','384625','4C622D','52622C','526333'])]
 catalog={}
 for kind,desc in [('pillar','灰白水桩'),('low','水下未升石柱'),('ferry','褐色接驳叶'),('green','承重绿叶'),('flora','花与小浮叶')]:
  R.group(kind,desc)
  for q,code in net['cls'].items():
   if code!=kind:continue
   x,y,_=point18(*q)
   if code in ('pillar','low'):
    depth=.676 if code=='low'else 0
    cap=pillar_at(R,M,q,depth)
    catalog[q]=[x,y,.044-depth]
   elif code in ('ferry','green'):
    hero=code=='ferry'
    catalog[q]=pad(q,random.choice(amber if hero else padset),ribs if hero else veins,hero)
   else:
    N.lotus(x,y,-.349,U(.173,.311))
    if net['grid'][q][0]in (86,88,90)or random.random()<.087:
     flower(R,(x+.063,y,-.271),U(.079,.154))
     N.geo.rod(N.tree[4],(x,y,-.559),(x+.063,y,-.291),.007,.006,5)
  N.geo.flush('根茎及纹脉 · '+desc,True)
 return catalog
