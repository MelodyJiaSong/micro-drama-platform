"""原版门外定点复走，原件只读，临时存档在审查目录。"""
from scout690 import *
from pathlib import Path
import collections
game=w/'game';game.mkdir(exist_ok=True)
seed=source.with_name('before370.rpg')
seedhash=hashlib.sha256(seed.read_bytes()).hexdigest()
def info(loc):return json.loads(loc.read_bytes())
dest=game/'walkable_exits.json'
if not dest.exists():sweep('exits',seed,[],5,(95,17),within=lambda xy:92<=xy[0]<=119 and 15<=xy[1]<=46)
table=info(dest);assert table['sha']==seedhash
seen={tuple(t) for t in table['seen']};origin=(95,17)
for j in range(15,47):print(j,''.join(('.' if (i,j) in seen else 'X'if [i,j]in table['blocked']else ' ')for i in range(92,120)),flush=True)
def find(a,b):
 q=collections.deque([(a,'')]);stop={a}
 while q:
  n,commands=q.popleft()
  if n==b:return commands
  for i,(x,y)in enumerate([(0,1),(-1,0),(0,-1),(1,0)]):
   pos=n[0]+x,n[1]+y
   if pos in seen and pos not in stop:stop.add(pos);q.append((pos,commands+str(i)))
 raise ValueError(a,b)
def play(label,points):
 for i,k in enumerate(points):assert k in seen,k
 legs=[];z=origin
 for p0 in points:
  cmds=find(z,p0);z=p0
  for j in range(0,len(cmds),4):legs.append(cmds[j:j+4])
 where=game/label/'walk.json'
 if not where.is_file():run(label,legs,checkpoint=seed,maps=(5,))
 frames=info(where);assert len(frames)==len(legs)+1
 prev=origin
 for i,x in enumerate(frames):
  assert hashlib.sha256((where.parent/x['frame']).read_bytes()).hexdigest()==x['sha256']
  if i:
   for ch in legs[i-1]:
    dx,dy=[(0,1),(-1,0),(0,-1),(1,0)][int(ch)]
    prev=prev[0]+dx,prev[1]+dy
  if prev!=(x['u'],x['v']):print('MISMATCH',label,i,prev,x['u'],x['v'],flush=True);return
 print(label,'confirmed',points,flush=True)
if __name__=='__main__':
 south=max(sorted(seen),key=lambda q:q[1]-.01*abs(q[0]-107))
 east=max(sorted(seen),key=lambda q:q[0]-.03*abs(q[1]-18))
 for label,t in [('east',east),('south',south)]:play(label,[t,origin])
assert hashlib.sha256(seed.read_bytes()).hexdigest()==seedhash

