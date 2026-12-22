from audition import *
def run(i):
 try:request(i)
 except Exception as e:
  print('check',i,type(e).__name__,str(e)[:140],flush=True)
ids=[i for i in [5,6,35,37,*roster]if not (screen/f'ticket{i}.json').exists()]
if ids:
 with gate(ids):
  with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
   for k in range(0,len(ids),3):
    batch=ids[k:k+3]
    list(pool.map(run,batch))
    status=[read(screen/f'receipt{i}.json') if (screen/f'receipt{i}.json').exists() else {} for i in batch]
    if any((s.get('queue') or {}).get('queue_idx',0)>120 for s in status) or not any(s.get('sid') for s in status):break
