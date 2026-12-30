from angles import *
from axisplan import scopekeys,live
import asr3,time
asr3.work=AA=AA/'porch';scopekeys=scopekeys[1:]
def collect(k):
 n=int(k[5]);f=AA/'ledger'/(k+'.json')
 for _ in range(120):
  r=rd(f)
  if r['status'] in ('failed','stored','check'):break
  time.sleep(10)
 if r['status']!='stored':
  print('waiting',k,r['status']);return
 p=R/r['path'];assert sha(p)==r['sha']
 count=int(next(s for s in info(p)if s.get('width'))['nb_frames'])
 grid(p,[(z,str(z))for z in np.linspace(1,count-3,35).astype(int).tolist()],'porch/r'+str(n),5,256)
 print(n,p.name,count,flush=True)
 try:print(n,asr3.voicecheck('new'+str(n),p)['text'],flush=True)
 except Exception as ex:print('ASR unavailable',n,str(ex)[:155])
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=3)as pool:list(pool.map(collect,scopekeys))
