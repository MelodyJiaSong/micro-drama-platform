"""逐句核对表演通道与剪后对白时钟。检查时间和形状，绝不推断遮挡处的画面已通过。"""
from masterJ import *
import sys,numpy as np
spoken=get(V/'retake/spoken_J.json')
def match(pl,version):
 assert pl=='turn'
 remap=next(t for t in spoken['items']if t['cue']=='e19_1')
 assert remap['key']==10
 remap['key']=12
 src=alternate(pl)/'cinema/raster' if version=='base'else V/'drawing'/pl/version/'raster'
 f=get(src/'source.json');file=src/'motion.npz'
 assert f['sha256']==sha(file)
 m=np.load(file);weights=m['weights']
 expressions=f['expressions'];roles={}
 for a,b,i,k in m['heads']:
  if k:roles[k]=(i,expressions[i]if type(expressions[0])==list else expressions)
 rows=[];drops=[]
 for cp in scene(pl,True)['cuts']:
  q=cue[cp['n']-1];sid=q['sid']
  a,b=cp['start']-1,cp['end'];n=b-a
  assert cp['sid']==sid and q['frames']==n
  masks={k:np.zeros(n,bool)for k in roles}
  for t in spoken['items']:
   if t['sid']!=sid:continue
   k=int(t['key']);row=dict(cue=t['cue'],sid=sid,role=k,mounted=k in roles)
   rows.append(row)
   if k not in roles:continue
   g,expr=roles[k]
   x=t['enter']-q['frame'];y=t['exit']-q['frame']
   assert x>=0 and y<=n
   masks[k][x:y]=True
   shape=np.array(t['shape'])
   u=1.16 if sid in ('a18','b25','d10','d23','e07')else .72 if sid in ('c34','c39','e26','e30')else 1.
   shape[:,0]*=u
   cols=['发声','圆唇','展唇'] if '圆唇'in expr else ['发声']
   curve=weights[a+x:a+y,g][:,[expr.index(s)for s in cols]]
   goal=shape[:,:len(cols)]
   error=np.abs(curve-goal)
   cy=curve[:,0];gy=shape[:,0]
   den=np.linalg.norm(cy)*np.linalg.norm(gy)
   row.update(channels=len(cols),start=x+a+1,end=y+a,present=int((cy>.07).sum()),expected=int((gy>.07).sum()),rms=float(np.sqrt((error*error).mean())),worst=float(error.max()),cosine=float((cy@gy)/max(1.e-8,den)))
  for k,(g,expr)in roles.items():
   actual=weights[a:b,g][:,expr.index('发声')]
   keep=actual[~masks[k]]
   nbad=int((keep>.03).sum())
   if nbad:drops.append(dict(sid=sid,role=int(k),frames=nbad,worst=float(keep.max())))
 meta=dict(roleOverride={'e19_1':{'from':10,'to':12,'reason':'第25场发令者为黑衣人。10号是押解军士。'}},data=sha(file),clock=sha(V/'retake/spoken_J.json'),source=sha(src/'source.json'),place=pl,revision=version,dialogue=rows,outside=drops)
 dump(V/'qc'/'diction'/(pl+'-'+version+'.json'),meta)
 missing=[q['cue']for q in rows if not q['mounted']]
 loose=[q['cue']for q in rows if q['mounted']and(q['worst']>.008 or q['channels']!=3)]
 print(pl,version,len(rows),'未匹配',missing,'口型通道误差',loose,'画外发声',sum(t['frames']for t in drops),flush=True)
if __name__=='__main__':
 (V/'qc/diction').mkdir(exist_ok=True)
 for k in sys.argv[1:]:match(*k.split('@'))
