"""两个原版地点用同一变换。二访新增可达位置按最近实际格位补入，不会为迁就旧移垫改换厅内坐标。"""
from walk import *
def observation(label):
 return {tuple(p)for p in read(D/'traversal'/label/'survey.json')['seen']}
def metric(after=False):
 source=read(base/'study/shuiyue_chart.json')
 reference={n:{tuple(t):p for t,p in q['positions']}for n,q in source.items()}
 interior=reference['shuiyue']
 assert set(interior)==observation('sanctuary_stable')
 primary=interior.copy()
 if after:
  points=observation('sanctuary_after')
  shared={p:q for p,q in interior.items() if p in points}
  delta={(95,23):(-8.929,31.207,0),(105,23):(-3.36,31.203,0),(98,52):(-7.184,15.367,0),(113,51):(1.12,15.96,0)}
  assert set(delta)==points-set(shared)
  interior={**shared,**delta}
 space=reference['stonegate'];forecourt={}
 for u,v in sorted(observation('stonegate')):
  if (u,v)in space:x,y,z=space[u,v]
  else:x,y,z=.61*(u-71.5),-.65*(v-5.5),0
  if v<6:
   x=-6.946+(u-63)*.565 if u<71 else 6.962+(u-80)*.568
   y=.168+(5-v)*.559
  elif v<=11 and u<=65:
   a=(12-v)/6;f=min(1,max(0,(67-u)/4))
   x=round(x*(1-a*f)+(-6.946+(u-63)*.565)*a*f,5)
   y=min(y,-.674-(v-6)*.556)
  elif v<=11 and u>=79:
   a=(12-v)/6;f=min(1,max(0,(u-77)/3))
   x=round(x*(1-a*f)+(6.962+(u-80)*.568)*a*f,5)
   y=min(y,-.672-(v-6)*.556)
  if v>=26:x=3.546+(u-77)*.599;y=-13.321-(v-26)*.65
  forecourt[u,v]=[x,y,z]
 return dict(shuiyue=interior,stonegate=forecourt)
def areas(after):
 m=metric(after)
 yield '主殿与两翼',grid(m['shuiyue']),.063,.214
 yield '殿前',grid(m['stonegate']),.058,.214
 yield '内外门槛',[(m['shuiyue'][a,79],m['stonegate'][z,6])for a in [110,111,112]for z in [71,72]],.034,.269
def fruitroute():
 # The player walks to adjacent cells, never through a tree or over the water.
 g=visible_cells()
 for (u,v),tile in cells(119).items():
  if tile!=230:continue
  nb=[q for q in [(u-1,v),(u+1,v),(u,v+1),(u,v-1)]if q in g]
  yield dict(tree=[u,v],approach=sorted(nb),position=list(place(17,u,v)))
def bridges():
 return follow([(3.55,-43.73),(3.53,-36.55),(3.54,-30.014),(3.52,-22.493),(3.53,-17.461),(3.51,-14.397),(3.498,-10.968)])
