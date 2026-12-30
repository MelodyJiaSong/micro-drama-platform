"""随客栈堂口镜头可见的沿巷借景。外延止于两个街角，街门外留出可用于出入的缓冲。"""
from roomlib import *
from courtdetail694 import age
def detail(r,pt):
 r.group('return','巷口收边、沿街廊檐与借景')
 rng=random.Random(124158);u=rng.uniform
 b=r.box;rod=r.rod
 slate=mat('黛色陶瓦','484846',.773,style='stone')
 moss=mat('旧石灰苔','716E55',.92,style='stone')
 dark=mat('远屋暗处','2B251D',.85)
 stone=mat('天井磉石','7A7769',.775,style='stone')
 walls=[mat('横街灰墙'+str(n),c,.91,style='stone') for n,c in enumerate(['AD9D83','AB9D85','988B74'])]
 for m in walls:age(m,'lime')
 for m in [slate,moss,stone]:age(m,'stone')
 glaze=mat('灰陶窑变','4F4B38',.344,style='stone')
 # The two facades on the north side meet the corner. Do not fill the alley opposite the inn.
 def cap(x,y,z,l):
  for h in [-1,1]:
   b('双披墙帽',x,y+h*.287,z,l,.649,.101,slate,.013,(-h*.285,0,0))
   for i in range(round(l/.251)):
    X=x-l*.5+(i+.5)*.251
    rod('压顶小筒瓦',(X,y,z+.157),(X,y+h*.599,z-.010),.036,slate,N=7)
  b('飞瓦脊',x,y,z+.178,l+.19,.108,.137,slate,.021)
 def screen(x,y,w,h,idx):
  b('邻院边墙',x,y,h*.5-.056,w,.287,h+.12,walls[idx%3],.012)
  cap(x,y,h+.058,w+.261)
  for j in range(3):
   b('灰砖下肩',x,y-.112,.084+j*.176,w,.211,.177,stone if j==1 else moss,.009)
  for off in [-1,0,1]:
   b('抱角短柱',x+off*(w/2-.16),y-.087,h*.5,.194,.314,h,walls[(idx+1)%3],.016)
   b('横巷础座',x+off*(w/2-.16),y-.123,.251,.32,.424,.52,stone,.015)
 for x,y,w,h,i in [(-14.15,-37.395,7.461,2.67,0),(-7.638,-37.376,5.57,2.258,1),(3.992,-37.58,9.062,2.433,2)]:
  screen(x,y,w,h,i)
 # Recessed street-side windows and stone footings at each end. Overlapping tiled roofs close the skyline behind.
 for sign,edge in [(-1,-17.7015),(1,8.4455)]:
  for j in range(6):
   y=-41.663+j*.899
   b('铺面铺地',edge-sign*.603,y,-.012,1.326,.887,.106,stone,.009)
  for j in (-1,1):
   x=edge-sign*.107;y=-39.466+j*1.693
   b('铺窗芯',x,y,1.838,.137,1.053,1.422,dark)
   for q in range(-4,5):b('铺窗棂',x-sign*.086,y+.114*q,1.838,.048,.04,1.339,'柜')
   for q in (-1,0,1):b('铺窗横叶',x-sign*.102,y,1.838+.661*q,.068,1.143,.076,'柱')
   b('檐边柱',x,y+j*.657,2.151,.211,.253,4.321,'柱',.009)
   b('铺门抱框',x,y-j*.566,1.513,.228,.172,3.027,'柱',.008)
   b('铺面石墩',x,y+j*.639,.192,.373,.361,.406,stone,.019)
   b('门边横楣',x,-39.47,2.72+.122*j,.236,4.728,.091,'柜',.007)
  b('挂檐枋',edge-sign*.512,-39.469,3.925,.277,5.139,.211,'柱',.007)
  for j in range(14):
   b('门头椽',edge-sign*.491,-41.876+j*.361,3.99,.967,.078,.09,'沿',.005,(0,-.129*sign,0))
  b('横街门阶',edge-sign*.431,-39.465,.097,.798,2.253,.131,stone,.021)
  for dy in [-.19,.19]:
   r.lathe('铺门钉座',edge-sign*.242,-39.465+dy,1.292,[(0,.074),(.031,.064)],r.bronze,16,(0,-sign*pi/2,0))
  # No silhouettes terminate at the edge of the ground.
  b('街口侧厢',edge+sign*1.777,-33.9,2.527,6.562,6.158,5.143,walls[2])
  b('街口侧檐',edge+sign*1.46,-36.642,4.928,7.305,2.04,.206,slate,.009,(.342,0,0))
  b('侧院灰地',edge,-35.2,-.177,9,8,.213,moss)
 # Hand-picked, irregular foliage and damp patches grow along the bases of walls.
 dyes=[mat('小巷草色'+str(j),c,.813,style='leaf',glow=.026)for j,c in enumerate(['657038','65702C','373F1C','727739','507132','968148','454E26','7D8652'])]
 def leaves(label,clusters):
  vert=[];polys=[];ids=[]
  for x,y,z,h,w,amount in clusters:
   for _ in range(amount):
    a=u(-pi,pi);d=V((cos(a),sin(a),0));s=V((-sin(a),cos(a),0))
    pt0=V((x,y,z))+d*u(.1,w)+s*u(-.07,.07)
    v=u(.052,.18);tip=pt0+d*v+V((0,0,u(-.05,h)));mid=pt0.lerp(tip,.5)+V((0,0,v*.175))
    t=s*(v*u(.11,.29));n=len(vert);vert.extend([pt0,mid-t,mid+V((0,0,.01)),mid+t,tip])
    polys.extend(((n,n+1,n+2),(n,n+2,n+3),(n+1,n+4,n+2),(n+2,n+4,n+3)))
    ids.extend([rng.choice([0,0,2,3,4,5,6,6,7])]*4)
  ob=r.mesh(label,vert,polys,dyes[0])
  for m in dyes[1:]:ob.data.materials.append(m)
  for poly,idx in zip(ob.data.polygons,ids):poly.material_index=idx
 plants=[]
 for j in range(92):
  x=rng.choice([u(-16.6,-5.108),u(.226,7.5)]);plants.append((x,u(-38.195,-37.899),.001,u(.094,.565),u(.123,.375),42))
 for j in range(71):
  x=u(-16.,7.)
  if not (-6.994 < x < -.887 or abs(x+8.996)<1.4 or abs(x-3.544)<1.526):
   plants.append((x,u(-41.651,-41.491),.002,u(.137,.419),u(.129,.273),39))
 for j in range(112):
  y=u(-18.614,-.512)
  x=(1 if j%2 else -1)*u(1.966,2.212)
  plants.append((*pt(x,y,.001),u(.092,.365),u(.074,.178),46))
 leaves('缝隙菖蒲',plants)
 # Low profiled river stones, tucked behind the line of play.
 for j in range(39):
  x=rng.choice([u(-15.711,-6.3),u(.511,7.)]);y=u(-38.353,-38.065)
  b('墙下青石',x,y,.034,u(.118,.321),u(.081,.263),u(.091,.197),moss,.035,(u(-.11,.116),u(-.1,.1),u(-.61,.62)))
 # Shutter joints, doorstep, roof crest and the top bars visible at the end of the lane.
 angle=-math.atan(.139)
 def box(label,x,y,z,a,c,h,m,tilt=0):return b(label,*pt(x,y,z),a,c,h,m,.005,(tilt,0,angle))
 for j in [-1,1]:
  box('过门盖瓦',0,-19.53+j*.447,3.243,4.372,.962,.125,slate,-.263*j)
  for k in range(-9,10):
   rod('院门压瓦',pt(.225*k,-19.53,3.45),pt(.225*k,-19.53+j*.912,3.198),.047,slate,N=9)
  box('抹头短枋',j*1.709,-19.51,2.658,.611,.411,.14,'柜')
  box('院门立槛',j*1.51,-19.505,1.41,.065,.227,2.743,'旧')
  x=j*.778
  box('远院窗影',x,-22.129,2.115,1.301,.186,1.769,dark)
  for k in range(-4,5):box('远院直棂',x+k*.146,-22.013,2.102,.052,.114,1.711,'柜')
  for k in [-1,0,1]:box('远院横撑',x,-22.008,2.102+k*.861,1.347,.119,.067,'柜')
  box('远院扶墙',x,-22.036,.439,1.393,.18,.927,stone)
 for j in range(-5,6):box('远门出挑',.38*j,-19.517,3.039,.093,1.59,.13,'旧')
 box('门顶脊',0,-19.54,3.477,4.557,.197,.166,slate)
 # Two side lanterns frame the inner gate, without text.
 for sign in (-1,1):
  x,y,z=pt(sign*1.52,-18.953,2.466)
  r.lathe('雨巷灯',x,y,z,[(-.295,.108),(-.231,.172),(-.013,.223),(.161,.207),(.266,.128)],mat('雨巷绢','BE6C41',.66,style='paper',glow=.18),28)
  for h in [-.282,.263]:r.lathe('灯圈',x,y,z+h,[(-.033,.14),(.026,.142)],wood('柜'),22)
  rod('灯索',(x,y,z+.258),(x,y,z+.596),.009,wood('墨'),N=8)
 for j in [(-15.784,-38.713,.737),(-16.52,-38.468,1.134),(6.481,-38.529,.791),(6.976,-38.776,.572)]:
  r.vessel('墙脚冬藏罐',j[0],j[1],-.002,j[2],'jar',glaze)

