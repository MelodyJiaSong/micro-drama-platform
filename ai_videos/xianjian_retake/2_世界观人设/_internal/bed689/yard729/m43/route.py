from pathlib import Path
import json,hashlib,numpy as np,sys
e=Path(__file__).resolve().parent;sys.path.insert(0,str(e.parent))
from replay import run,walk,save,sha
walk.w=e
m=np.load(walk.p/'walk/1.npy')
def c(u,v):return '#'if m[(u+v)//2,(u-v)//2,(u+v)%2]&8192 else '.'
mymap=['    '+''.join(str((u//10)%10)if u%10==0 else ' 'for u in range(65,132)),'    '+''.join(str(u%10)for u in range(65,132))]
for v in range(16,69):
    mymap.append(str(v)+'  '+''.join(c(u,v)for u in range(65,132)))
(e/'grid.txt').write_text('\n'.join(mymap),'utf8')
print('\n'.join(mymap),flush=True)
for u in (100,101,102,103,104):
    run('south'+str(u),['0'*16,'3'*(u-95),'0000','0','00','00','00','00','00','00','000','000','000','000','000','000','000'])
run('westwall',['0'*20,'1111','0','1111','0','1111','0','1111','0','1111','0'])
run('eastwall',['0'*20,'33333','3333','3333','3333','00','3333','00','3333'])
