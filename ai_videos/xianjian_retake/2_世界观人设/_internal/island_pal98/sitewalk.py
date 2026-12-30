"""为环境核验采集连贯实机步序。取实测可达交集，拒绝自动转场或黑区并单独留档。"""
from survey import *
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.environment_review import check_grid
read=lambda f:json.loads(f.read_bytes())
def acquire(n,drop=None):
 src=root/'game'/n
 survey=read(src/'grid.json')
 observed=read(src/'play.json')
 save=drama/observed['save']
 assert sha(save)==survey['save'] and survey.get('complete',True)
 seen=set(map(tuple,survey['reachable']))
 blocked=set(map(tuple,survey['blocked']))
 changes={(tuple(q),key)for q,key,*rest in survey['changes']}
 if drop:
  mat=np.load(root/'map119.npy')
  empty={(u+v+h,v-u) for v,u,h in np.ndindex(mat.shape) if int(mat[v,u,h])&255 in (23,24)}
  filtered=seen&empty
 else:filtered=set()
 good=seen-filtered
 folder=root/'traversal'/n
 assert not (folder/'survey.json').exists()
 p=Play(save,folder)
 try:
  mid,start=p.act('R\nG....',True);assert mid==survey['map'] and start in good
  stack=[(start,None)];met={start};wall=set();trace=[]
  def step(pos,key,target):
   m,c=p.act('G'+str(key)+'....',len(trace)%47==0)
   if m!=mid or c not in (pos,target):raise RuntimeError((pos,key,target,m,c))
   trace.append([pos,key,c]);return c
  while stack:
   pos,enter=stack[-1]
   for key,(dx,dy)in enumerate(dirs):
    q=pos[0]+dx,pos[1]+dy
    if q in met or q in wall or (pos,key) in changes or not(q in good or q in blocked):continue
    to=step(pos,key,q)
    if to==pos:wall.add(q);continue
    assert to in good
    met.add(q);stack.append((q,key));break
   else:
    stack.pop()
    if stack:
     goal=stack[-1][0]
     assert step(pos,(enter+2)%4,goal)==goal
  rec=dict(map=mid,checkpoint=observed['save'],sha=sha(save),engine=sha(game/'pal_rec.exe'),seen=sorted(met),blocked=sorted(wall),trace=trace,excluded=dict(noScenery=sorted(filtered),automaticTransitions=survey['changes'],outOfReachOnSingleTrip=sorted(good-met)))
  pts,obs=check_grid(rec);dump(folder/'survey.json',rec)
  print(n,'地图',mid,'通行',len(pts),'阻挡',len(obs),'步数',len(trace),'另记空白',len(filtered),'未走到',len(good-met),flush=True)
 finally:p.close()
if __name__=='__main__':
 for n in sys.argv[1:]:
  try:acquire(n,n.startswith('grove17'))
  except Exception as ex:print(n,repr(ex),flush=True)
