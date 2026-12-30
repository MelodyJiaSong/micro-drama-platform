from play import *
from collections import deque
from itertools import groupby
data=json.loads((W/'game/walkable_yard.json').read_text())
nodes=set(map(tuple,data['seen']))
def path(p,t):
 q=deque([(p,'')])
 taken={p}
 if t not in nodes:
  print('unreachable target',t)
  return []
 while q:
  a,s=q.popleft()
  if a==t:return [''.join(g) for _,g in groupby(s)]
  for i,(x,y) in enumerate([(0,1),(-1,0),(0,-1),(1,0)]):
   nxt=(a[0]+x,a[1]+y)
   if nxt in nodes and nxt not in taken:
    q.append((nxt,s+str(i)));taken.add(nxt)
 raise ValueError(t)
def go(name,targets,extra=()):
 p=(95,17); keys=[]
 for t in targets:
  keys.extend(path(p,t))
  if t in nodes:p=t
 route(name,keys+list(extra))
assert inputs()==json.loads((W/'inputs.json').read_text('utf8'))
go('westA',[(90,19),(89,24),(89,27)],['1'])
go('westB',[(92,22),(89,28)],['1'])
go('east',[(103,19),(103,23),(105,21),(108,26),(104,30),(101,32),(104,34)])
go('well',[(96,25),(96,27),(96,29),(98,30),(100,28),(99,26),(97,27),(95,28),(94,29),(92,30)])
go('lane',[(91,24),(93,27),(91,31),(88,32),(88,34),(85,34),(82,31),(81,34)])
go('fence',[(100,24),(102,30),(100,34),(97,33),(95,34),(92,34)])
for u in (95,98,100,101,103):
 go('south'+str(u),[(u,34)],['000','0','0','0','000','000'])
go('outEast',[(108,20)],['333','333','333','333'])
assert inputs()==json.loads((W/'inputs.json').read_text('utf8'))
