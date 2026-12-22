from scout import *
base=R/'Pal98/_capture';sys.path.insert(0,str(base))
import replay as game
from frames import Frames
rec=rd(base/'route.json');dst=I/'lotus2/guard'
d=game.newfolder(dst);q=game.Quest(d,0,True)
try:
 moves=[]
 for j,(key,acts,_)in enumerate(rec[:194]):moves.extend(['K'+str(j)]+acts)
 q.send(game.compress(moves));assert q.scene==16
 q.send('M3')
 for j in range(194,198):
  q.send('K'+str(j))
  q.send('A-1 -1 -1 1 1 1 1 1 1 1 1 1 1')
  q.run(rec[j][0]);print(j,q.head(),flush=True)
finally:
 q.close();wr(dst/'walk.json',q.moves)
f=Frames(d)
logs=[dict(t=x.t,k=x.k,a=x.a,b=x.b,c=x.c)for x in f.logs if x.k in ('battle','foe','player','foemagic','hp','result','back','choose')];wr(dst/'evidence.json',logs)
print('logged',len(logs));f.close()
