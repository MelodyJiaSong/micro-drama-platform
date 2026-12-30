from pathlib import Path
import sys,json,hashlib,collections
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent
B=O.parents[1]
D=B.parents[2]
R=O/'game';R.mkdir(exist_ok=True)
sys.path.insert(0,str(B))
import walk,scout690
walk.w=O
# Keep independent output in the assigned review directory, while retaining the repository's game checkpoint root.
ns=dict(scout690.__dict__,D=D,w=O)
src=(B/'scout690.py').read_text('utf8').split("if __name__")[0].replace('seedfile.relative_to(w.parents[2])','seedfile.relative_to(D)')
exec(compile(src,str(B/'scout690.py'),'exec'),ns)
ns['w']=O
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):return json.loads(f.read_bytes())
def dump(f,a):f.write_text(json.dumps(a,ensure_ascii=False,indent=1),'utf8')
arcs=[(0,1),(-1,0),(0,-1),(1,0)]
def hop(p,k):return tuple(a+b for a,b in zip(p,arcs[int(k)]))
def path(seen,p,d):
 q=collections.deque([(p,'')]);mark={p}
 while q:
  a,trail=q.popleft()
  if a==d:return trail
  for i in [3,0,1,2]:
   b=hop(a,i)
   if b in seen and b not in mark:q.append((b,trail+str(i)));mark.add(b)
 raise ValueError((p,d))
def group(name):
 f=B/'game'/f'walkable_{name}.json'
 if name in ['bed','store']:f=B/'interiors729/game'/('walkable_'+('hero' if name=='bed' else 'store')+'.json')
 guide=load(f)
 cp=D/guide['checkpoint']
 assert sha(cp)==guide['sha']
 new=R/f'walkable_{name}.json'
 if not new.exists():
  clip=(lambda xy:81<=xy[0]<=119 and 14<=xy[1]<=46) if name=='inn' else None
  ns['sweep'](name,cp,guide['warmup'],guide['map'],tuple(guide['trace'][0][0]),clip)
 live=load(new);seen=set(map(tuple,live['seen']));exits=live['exits']
 assert not (set(map(tuple,guide['seen']))-seen) or name=='inn'
 print('AREA',name,len(seen),len(live['blocked']),exits,flush=True)
 start=tuple(live['trace'][0][0]);sc=live['map']
 routes=[]
 def take(label,targets,gate=None):
  h=name+'_'+str(label)
  now=start;segments=[];expected=[(sc,*now)]
  for pt in targets:
   moves=path(seen,now,pt)
   for i in range(0,len(moves),4 if label=='south2' else 5):
    leg=moves[i:i+(4 if label=='south2' else 5)];segments.append(leg)
    for k in leg:now=hop(now,k)
    expected.append((sc,*now))
  if gate:
   assert now==tuple(gate[0]);segments.append(str(gate[1]));expected.append((gate[2],*gate[3]))
  f=R/h/'walk.json'
  if not f.exists():walk.run(h,segments,checkpoint=cp,warmup=guide['warmup'],maps=[sc])
  frames=load(f)
  assert all(sha(f.parent/r['frame'])==r['sha256']for r in frames)
  actual=[(i['map'],i['u'],i['v']) for i in frames]
  assert actual==expected,(h,len(actual),len(expected),[(j,i,k)for j,(i,k)in enumerate(zip(actual,expected))if i!=k][:6])
  routes.append(dict(route=h,points=targets,gate=gate,frames=len(actual),last=actual[-1]))
 targets=[max(sorted(seen),key=lambda p:p[0]*dx+p[1]*dy)for dx,dy in [(-2,1),(0,-1),(2,-1),(1,1),(-1,-1),(-1,2),(2,0)]]
 unique=list({(g[2],*g[3]):g for g in exits}.values())
 n=max(4 if name in ['bed','store']else 2,len(unique))
 for j in range(n):
  gate=unique[j%len(unique)]if unique else None
  tg=targets[j::n]+[targets[(j+3)%len(targets)],start]+([tuple(gate[0])]if gate else [])
  if name=='inn' and j==2:take('3new',[(95,18),(104,18),(104,36),(111,36),tuple(gate[0])],gate)
  else:take(j+1,tg,gate)
 if name=='inn':
  for label,tg in [('east',[(95,19),(108,19),(118,19),(106,18),(95,18)]),('south2',[(95,18),(106,18),(106,23),(106,28),(106,32),(106,37),(106,39),(106,43),(103,43),(106,43),(106,39),(106,37),(106,32),(106,28),(106,23),(106,18),(95,18)])]:
   take(label,tg+[start])
 assert sha(cp)==guide['sha']
 rec=dict(key=name,source=str(f.relative_to(B)),checkpoint=guide['checkpoint'],sha=guide['sha'],warm=live['warmup'],start=start,scene=sc,seen=len(seen),blocked=len(live['blocked']),gates=exits,routes=routes)
 dump(R/(name+'.json'),rec)
if __name__=='__main__':
 for n in sys.argv[1:] or ['inn','kitchen','hall','loft','bed','store','west','middle','sickbed']:
  try:group(n)
  except Exception as e:
   import traceback
   traceback.print_exc(file=sys.stdout)




