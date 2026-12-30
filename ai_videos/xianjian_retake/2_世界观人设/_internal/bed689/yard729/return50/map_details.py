from play import *
import numpy as np
import struct
p=walk.p; sss=(p/'run/sss.mkf').read_bytes()
def section(i):
 a,b=struct.unpack_from('<II',sss,i*4)
 return sss[a:b]
# Subscripts of source records start at one.
scenes=[(),*struct.iter_unpack('<4H',section(1))]
ev=[(),*struct.iter_unpack('<hHHhHHh9H',section(0))]
cols=range(81,121); rows=range(14,48)
m=np.load(p/'walk/1.npy')
def block(u,v):return bool(m[(u+v)//2,(u-v)//2,(u+v)%2]&8192)
parsed=[]
for i in range(scenes[5][3]+1,scenes[6][3]+1):
 e=ev[i];x,y=e[1:3]
 u,v=(x+2*y)/32,(2*y-x)/32
 if 81<=u<=108 and 14<=v<=38:
  parsed.append([i,u,v,e[8],e[6],e[7]])
blocked=[[u,v]for v in rows for u in cols if block(u,v)]
sweep=json.loads((W/'game/walkable_yard.json').read_text())
walked=set(map(tuple,sweep['seen'])); stopped=set(map(tuple,sweep['blocked']))
print('events',parsed)
print('static',[(u,v)for u,v in blocked if 90<=u<=107 and 20<=v<=32]); print('live minus static',[xy for xy in stopped if not block(*xy)])
old=json.loads((B/'yard729/sprite_check.json').read_text())
assert all(sha(Path(f))==h for f,h in old['source'].items())
out=dict(scene=5,map=scenes[5][0],event_columns=['id','u','v','sprite','state','mode'],events=parsed,collision_from_grid=blocked,collision_live_only=sorted(p for p in stopped if not block(*p)),src_grid=sha(p/'walk/1.npy'),historical_sprite_sources_verified=True)
assert out['map']==1
(W/'map.json').write_text(json.dumps(out,indent=1,ensure_ascii=False),'utf8')
