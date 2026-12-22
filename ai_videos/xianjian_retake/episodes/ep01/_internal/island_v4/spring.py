from scout import *
base=R/'Pal98/_capture';sys.path.insert(0,str(base))
import replay as game
from frames import Frames
rec=rd(base/'route.json')
dst=I/'lotus2';dst.mkdir(exist_ok=True)
label='spring'
d=game.newfolder(dst/label)
q=game.Quest(d,0,False)
try:
 moves=[]
 for j,(key,acts,_)in enumerate(rec[:248]):moves.extend(['K'+str(j)]+acts)
 q.send(game.compress(moves));print(q.head(),flush=True);assert q.scene==19
 shots=[];(dst/'screens').mkdir(exist_ok=True)
 def step(j,token):
  q.send('K'+str(j));a=q.time;x,y=q.x,q.y
  lm=len(q.moves);logs=q.run(token);p=dst/'screens'/(label+str(j)+'.png');pass
  z=dict(j=j,key=token,start=a,end=q.time,before=[x,y],after=[q.x,q.y],scene=q.scene,music=q.music,events=logs,dialogue=game.summarize(logs,400),path=str(p.relative_to(R)),moves=q.moves[lm:]);shots.append(z);print(j,token,q.x,q.y,q.music,z['dialogue'],flush=True)
  wr(dst/(label+'.json'),shots)
 for j in range(248,273):
  if j==210 and label=='alt':
   for jj,key in enumerate(['~247','~248','~236','~248','~247'],700):step(jj,key)
  step(j,rec[j][0].lstrip('~'))
  if j==270:break
finally:
 q.close()
