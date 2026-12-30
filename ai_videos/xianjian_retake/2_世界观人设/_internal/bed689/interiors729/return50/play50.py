from pathlib import Path
import sys,json,collections,hashlib
R=Path(__file__).resolve().parent
B=R.parents[1]
sys.path.insert(0,str(B))
import walk,scout690 as s
# Override only destinations. Recorder, game, warmup handling and input protocol stay as shipped.
walk.w=R
s.w=R
exec(compile((B/'scout690.py').read_text('utf8').replace('seedfile.relative_to(w.parents[2])','seedfile.relative_to(B.parents[2])'),str(B/'scout690.py'),'exec'),dict(s.__dict__,B=B,w=R,__name__='interiors50'),s.__dict__)
# reset output root since import * in scout may assign it
s.w=R
(R/'game').mkdir(exist_ok=True)
start=s.baseline
up=['0','11','2222']
maps=dict(s.maps,bed=(start,up+['3'*22,'22'],2,None),store=(start,['3'*9,'2'],2,None))
def walkroute(name,actions,warm,seed=start):
 if not (R/'game'/name/'walk.json').exists(): walk.run(name,actions,checkpoint=seed,warmup=warm,maps=(2,3,4))
def pathrun():
 for room,(seed,warm,mid,at) in maps.items():
  if not (R/'game'/f'walkable_{room}.json').exists():
   try:s.sweep(room,seed,warm,mid,at)
   except Exception as e:print('failed',room,repr(e),flush=True)
  f=R/'game'/f'walkable_{room}.json'
  if not f.exists(): continue
  data=json.loads(f.read_text('utf8'))
  print(room,len(data['seen']),min(data['seen']),max(data['seen']),data['exits'][:25],flush=True)
  root=tuple(data['trace'][0][0])
  offsets=[(0,1),(-1,0),(0,-1),(1,0)]
  seen=set(map(tuple,data['seen']))
  # Search the reachable cells for opposed corners and exits, then replay the paths independently.
  def routes(a):
   paths={a:''}; queue=collections.deque([a])
   while queue:
    x,y=queue.popleft()
    for i,(dx,dy) in enumerate(offsets):
     z=x+dx,y+dy
     if z in seen and z not in paths:paths[z]=paths[x,y]+str(i);queue.append(z)
   return paths
  corners=[max(sorted(seen),key=lambda t:i*t[0]+j*t[1]) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  for k in range(2):
   curr=root;script=[]
   for x in [corners[k],corners[k+2],corners[(k+1)%4],root]:
    p=routes(curr)[x]; script += [p[n:n+5] for n in range(0,len(p),5)];curr=x
   walkroute(f'{room}_axis{k}',script,warm,seed)
  for k,(a,d,m,c) in enumerate(data['exits']):
   p=routes(root)[tuple(a)]
   walkroute(f'{room}_door{k}', [p[n:n+6] for n in range(0,len(p),6)]+[str(d),'0','33','11'], warm,seed)
if __name__=='__main__':pathrun()
