from prep import *
import screen,editing,align,sluice_tools as tools
for lib in [screen,editing,align,tools]:lib.work=z
from tools import reference_use
from concurrent.futures import ThreadPoolExecutor
def inspect_media(k):
 p=screen.clip(k)
 assert sha(p)==read(z/'ledger'/('ep1_s1_'+k+'.json'))['sha']
 t=2 if k in ['g1','g3'] else 3
 screen.sheet(p,k,t,w=214,cols=5)
 print('screened',k,flush=True)
 if k in ('g3','g8'):
  try:print(k,tools.voicecheck(k,p)['text'],flush=True)
  except Exception as er:print('ASR',k,str(er)[:160],flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(4)as pool:
  queue={'g1','g3','g8','st19','st21'};jobs=[]
  for x in range(370):
   for k in list(queue):
    f=z/'ledger'/('ep1_s1_'+k+'.json')
    if not f.exists():continue
    try:row=read(f)
    except Exception:continue
    if row['status']=='stored':
     jobs.append(pool.submit(inspect_media,k));queue.remove(k)
    if row['status']=='failed':queue.remove(k)
   if not queue:break
   time.sleep(6)
  for j in jobs:j.result()

