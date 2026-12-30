"""独立 PAL98 复玩。只在本目录写入副本，新开临时目录，私有记录器按键，不共享用户存档。"""
from pathlib import Path
import collections,sys,hashlib,json,shutil,traceback
W=Path(__file__).resolve().parent; B=W.parent; D=B.parents[2]; GAME=W/'game'
GAME.mkdir(exist_ok=True)
for filename in ('walk.py','scout690.py','pole.py'):
 source=(B/filename).read_text('utf-8-sig')
 (W/filename).write_text(source.replace("w.parents[2]","w.parents[3]"),"utf8")
from scout690 import run,sweep,baseline,maps,g,p,source
def j(path):return json.loads(path.read_bytes())
def sha(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
steps=[(0,1),(-1,0),(0,-1),(1,0)]
maps['kitchen']=(baseline,['0000000000','11111111'],2,None)
maps['inn']=(source.with_name('before370.rpg'),[],5,(95,17))
maps['store']=(source,[],2,(66,32))
maps['bed']=(g/'1.rpg',[],2,(60,-14))
def bounds(k):
 if k=='inn':return lambda xy:85<=xy[0]<=105 and 16<=xy[1]<=24 or xy[1]==15 and 93<=xy[0]<=97
 if k=='store':return lambda xy:xy[1]<=32 and xy!=(65,20)
 if k=='bed':return lambda xy:xy[1]<=-14
 return None
def go(k):
 ck,warm,mid,start=maps[k]
 path=GAME/f'walkable_{k}.json'
 if not path.exists():sweep(k,ck,warm,mid,start,within=bounds(k))
 a=j(path);assert sha(ck)==a['sha']
 seen=set(tuple(pt)for pt in a['seen'])
 p0=tuple(a['trace'][0][0])
 def walk(p,t):
  q=collections.deque([(p,'')]);vis={p}
  while q:
   v,s=q.popleft()
   if v==t:return s
   for cmd,(dx,dy)in enumerate(steps):
    b=(v[0]+dx,v[1]+dy)
    if b in seen and b not in vis:
     vis.add(b);q.append((b,s+str(cmd)))
  raise ValueError((p,t))
 points=[(min if sign==-1 else max)(sorted(seen),key=lambda v:v[0]*a+v[1]*b) for a,b in [(1,1),(1,-1),(1,0),(0,1)]for sign in [-1,1]]
 points=list(dict.fromkeys(pt for pt in points if pt!=p0))
 for h,order in enumerate([points[::2]+points[1::2],list(reversed(points))],1):
  name=k+str(h);f=GAME/name/'walk.json'
  if f.exists():continue
  legs=[];v=p0
  for t in order+[p0]:
   legs.append(walk(v,t));v=t
  exits=a['exits']
  if exits:
   door=exits[0 if h==1 else -1]
   legs.extend([walk(v,tuple(door[0])),str(door[1])])
  run(name,legs,checkpoint=ck,warmup=warm,maps=(2,3,4,5))
  rec=j(f);got=[(v['u'],v['v'])for v in rec]
  print(k,'validated',got[:len(order)+2]==[p0]+order+[p0],flush=True)
if __name__=='__main__':
 for k in (sys.argv[1:] or ['inn','bed','store','west','middle','sickbed','kitchen','loft','hall']):
  try:go(k)
  except Exception:traceback.print_exc()

