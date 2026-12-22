import watch
from watch import *
t=z/'natural';screen.work=t;tools.work=t;watch.z=t
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:
  queue={'g1','g3'};jobs=[]
  for x in range(380):
   for k in list(queue):
    f=t/'ledger'/('ep1_s1_'+k+'.json')
    if not f.exists():continue
    try:row=read(f)
    except Exception:continue
    if row['status']=='stored':
     jobs.append(pool.submit(inspect_media,k));queue.remove(k)
    if row['status']=='failed':queue.remove(k)
   if not queue:break
   time.sleep(6)
  for j in jobs:j.result()
