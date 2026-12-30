"""以实机行走点开实体工程查落脚、净高、提物转弯。移动渡叶只在上岸点接驳，不把水中跳转当成陆地。"""
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from walk import *
import grid18 as net
import projectwalk as metric
def area(g):
 return [tuple(map(int,v))for v in net.evidence(g)['seen']]
def plot(q,k,mode=''):
 u,v=q
 if k in (15,16,17,18,19):return tuple(place(k,u,v))[:2]
 if k=='cemetery':return metric.orchard(u,v)
 if k=='span':return (3.54+(u-77)*.61,-13.321-(v-26)*.65)
 raise KeyError(k)
def trail(title,pts,loc,spacing=.075,radius=.214):
 return title,grid({p:plot(p,loc)for p in pts}),spacing,radius
def examine(kind):
 if kind in ['island','island_robe','maze','maze_six','maze_open','mercy']:
  raised=kind=='maze_open';six=raised or kind=='maze_six'
  route=net.atlas(raised,six);frozen=set()if six else set(net.guards)
  pairs=[(metric.pond(p,not six),metric.pond(q,not six))for p,q in sorted(route['edges'])if not any(t in frozen for t in [p,q])]
  yield '步梁与浮叶',pairs,.05,.214
  yield '上下渡叶',[(metric.pond(p,not six),metric.pond(p,not six))for p in route['arrivals']],.041,.214
  if raised:yield '升柱',follow([place(19,89,v)for v in range(24,-26,-1)]),.035,.218
 if kind in ['island','island_robe']:
  for n,p,h,r in journeys(kind):
   if n in ['登埠穿林','洞天引桥'] or (n.startswith('地图')and n!='地图17'):yield n,p,h,r
  yield trail('登陆',area('coast'),15)
  yield trail('山口',area('cliff'),16)
 if kind in ['island','island_robe','lotus','tomb','tomb_after']:
  yield trail('荷花池北岸',area('other_bank'),17)
  yield trail('长桥',area('span'),'span')
  yield trail('墓地后园',area('west389'if kind.endswith('after')else'west275'),'cemetery')
  for n,p,h,r in journeys(kind):
   if n in ['东墓道','西墓道','长桥至殿','地图17']:yield n,p,h,r
def run(ver,key):
 dst,m,s=load(ver,key)
 result=dict(project=m['project'],paths={})
 savefile=dst/(key+'_coast.json')
 print('装入',key,flush=True)
 q=Survey(s)
 result['omitted']=q.exempt
 for name,pairs,gap,r in examine(key):
  report=q.route(pairs,gap,r,False)
  report.update(segments=len(pairs),radius=r)
  result['paths'][name]=report
  save(savefile,result)
  print(name,len(pairs),report['samples'],report['events'].most_common(7),flush=True)
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:run(ver,k)