from dub import *
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
sp.model=jm
HotspotReviewGate().check(cache,'pre_audio')
def pending():
 return [k for k in cases if k not in switch and int(k[:3])>=51 and not take(k) and not (cache/k/'ticket.json').exists()]
ks=iter(pending());net=[];fail=[]
print('ready',len(pending()),flush=True)
with ThreadPoolExecutor(max_workers=15)as workers:
 while True:
  while len(net)<15:
   k=next(ks,None)
   if not k:break
   net.append(workers.submit(run,k))
  if not net:break
  done,waiting=wait(net,return_when=FIRST_COMPLETED)
  net=list(waiting)
  fail.extend(not f.result()for f in done)
  if len(fail)>=10 and sum(fail[-10:])>=6:break
