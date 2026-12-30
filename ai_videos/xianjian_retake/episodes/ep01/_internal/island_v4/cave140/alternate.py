from cut import *
import sys
base=Path('Pal98/_capture').resolve();root=w.resolve();sys.path.insert(0,str(base))
import replay as game
route=read(base/'route.json');result={}
for label,tokens in [('direct',['213','214','212']),('repeat',['223','h','217','217','213','214','212'])]:
 q=game.Quest(game.newfolder(root/'variants'/label),0,False)
 try:
  moves=[]
  for j,(key,acts,_)in enumerate(route[:249]):moves.extend(['K'+str(j)]+acts)
  q.send(game.compress(moves));assert q.scene==17
  log=result[label]=[]
  for t in tokens:
   start=q.time
   try:ev=q.run(t)
   except game.Block as ex:print(ex);break
   log.append(dict(token=t,start=start,end=q.time,scene=q.scene,xy=[q.x,q.y],events=ev))
   print(label,t,q.scene,game.summarize(ev,32),flush=True)
 finally:
  q.close();dump(root/'variants.json',result)

