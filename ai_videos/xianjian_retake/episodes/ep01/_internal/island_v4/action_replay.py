"""Replay saved game inputs into an isolated recording. Keep the entire marked event and the following state."""
from scout import *
base=R/'Pal98/_capture';sys.path.insert(0,str(base))
import replay as game
from frames import Frames
rec=rd(base/'route.json')
home=I/'thunder';home.mkdir(exist_ok=True)
def record(tag,first,last,extra=None):
 d=game.newfolder(home/tag)
 if (d/'capture.json').exists():return
 q=game.Quest(d,0,False);states={}
 try:
  moves=[]
  for j,(key,acts,_)in enumerate(rec[:first]):moves.extend(['K'+str(j)]+acts)
  q.send(game.compress(moves));print(tag,q.head(),q.party,flush=True)
  assert (q.scene,q.x,q.y)==tuple(rec[first-1][2][1:4])
  q.send('R')
  for j in range(first,last+1):
   key,steps,expected=rec[j];t0=q.time;q.send('K'+str(j))
   if extra and j in extra:q.send(extra[j])
   q.send(game.compress(steps))
   print(j,key,q.time,t0,q.party,flush=True)
   states[str(j)]=dict(token=key,start=t0,end=q.time,scene=q.scene,x=q.x,y=q.y,party=q.party,inputs=steps)
   assert (q.scene,q.x,q.y)==tuple(expected[1:4]),(q.head(),expected)
 finally:q.close()
 frames=Frames(d)
 wr(d/'capture.json',dict(route=sha(base/'route.json'),game=sha(base/'pal_rec.exe'),events=sha(d/'events.tsv'),raw=sha(d/'frames.dat'),frames=frames.n,states=states,extra=extra));frames.close()
 (d/'inputs.txt').write_text('\n'.join(q.moves),'utf8')
if __name__=='__main__':
 record('bank1',262,264)
 record('bank2',262,264,{263:'G....'})
 record('battle1',363,363)
 record('battle2',363,363,{363:'M3\nA-1 316 1 1 1 1 1 1'})

