from pathlib import Path
import sys,json,tempfile
out=Path(__file__).resolve().parent
sys.path.insert(0,str(Path('Pal98/_capture').resolve()))
from replay import *
run=newfolder(tempfile.mkdtemp(prefix='isle112_'))
q=Quest(run)
route=json.load(open('route.json'))
try:
 q.send(compress([k for _,keys,_ in route[:249] for k in keys]))
 for j in range(249,264):
  tag,keys,exp=route[j]
  q.send(compress(keys)+'\nP')
  print(j,q.scene,q.map,q.x,q.y,summarize(q.log[-3:]),flush=True)
  assert [q.scene,q.x,q.y]==exp[1:4]
  if j in [257,259,260,261,262,263]:readpic(run).save(out/f'game{j}.png')
finally:q.close()

