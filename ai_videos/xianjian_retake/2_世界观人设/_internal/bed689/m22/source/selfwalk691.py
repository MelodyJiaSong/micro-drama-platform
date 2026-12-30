from walk import *
from scout690 import baseline
from collections import deque
from pathlib import Path
import json,sys
def check(card,pts,title):
 a=json.loads((w/'game'/('walkable_'+card+'.json')).read_bytes())
 pos=tuple(a['trace'][0][0])
 seen=set(map(tuple,a['seen']));way=[]
 for target in pts:
  q=deque([(pos,"")]);done={pos}
  while q:
   t,r=q.popleft()
   if t==target:break
   for i,(dx,dy)in enumerate([(0,1),(-1,0),(0,-1),(1,0)]):
    h=(t[0]+dx,t[1]+dy)
    if h not in seen or h in done:continue
    q.append((h,r+str(i)));done.add(h)
  else:
   print("unwalkable",card,target);continue
  way.append(r);pos=t
 run(title,way,checkpoint=baseline,maps=(a['map'],),warmup=a['warmup'])
 print(card,[(q['u'],q['v'])for q in json.loads((w/'game'/title/'walk.json').read_bytes())])
if __name__=='__main__':
 check("kitchen",[(91,57),(91,53),(89,48),(86,45),(92,46),(97,46),(95,50),(97,54),(87,55),(85,59)],'stoves691')
 check("middle",[(107,26),(105,22),(107,19),(111,22),(114,21),(116,19),(114,24),(112,29),(105,29)],'chamber691')
 check("west",[(37,6),(34,2),(33,-3),(37,-4),(40,-4),(42,-2),(45,-2),(47,-4),(45,1),(44,5),(41,8)],'guest691')
 check("loft",[(119,50),(119,61),(119,69),(120,55),(120,45),(126,45),(133,46),(139,45),(145,46),(146,45)],'gal691')
 check("hall",[(133,55),(135,64),(137,69),(132,68),(128,69),(125,67),(125,56),(135,52),(143,51),(145,57),(147,62),(144,69),(137,73)],'dining691')

