"""以原存档副本验证南篱外的道路，不修改存档。"""
from pathlib import Path
import sys,json,hashlib,numpy as np
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'yard729'))
import replay
from replay import walk,save,sha
w=R/'729/east';w.mkdir(exist_ok=True)
walk.w=w
m=np.load(walk.p/'walk/1.npy')
before=sha(save)
def route(name,seq):
 p=w/'game'/name/'walk.json'
 if not p.exists():replay.run(name,seq)
 data=json.loads(p.read_bytes())
 print(name,[(j['map'],j['u'],j['v'])for j in data],flush=True)
 for i,t in enumerate(data):assert t['sha256']==sha(p.with_name(str(i).zfill(2)+'.png'))
 assert sha(save)==before
 return sha(p)
def c(u,v):return '#' if m[(u+v)//2,(u-v)//2,(u+v)%2]&8192 else '.'
grid=['    '+''.join(str(u%10)for u in range(75,132))]+[str(v)+'  '+''.join(c(u,v)for u in range(75,132))for v in range(16,68)]
(w/'grid.txt').write_text('\n'.join(grid),'utf8')
D={}
for u in (101,100,98,102,103):
 D[str(u)]=route('south'+str(u),['0'*16,'3'*(u-95),'0000','0','0','0','00','000','000','000','222','222','222','222','222'])
D['east']=route('east',['00000','333333','33333','0000','333','333','333','333','333','333','333'])
D['eastwall']=route('eastwall',['0'*20,'33333','3333','3333','3333','00','3333','00','3333'])
(w/'source.json').write_text(json.dumps(dict(walks=D,checkpoint=before,game=sha(walk.p/'pal_rec.exe'),grid=sha(walk.p/'walk/1.npy'),code=sha(Path(__file__))),indent=2),'utf8')
