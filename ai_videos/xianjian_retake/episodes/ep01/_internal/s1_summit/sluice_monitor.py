from sluice_tools import *
def view(k):
 sheet(clip(k),k,2 if k.startswith('st')else 1,w=208,cols=4 if k.startswith('st')else 5)
 print(k,'done',flush=True)
 if k in ['g3','g8']:print(k,voicecheck(k,clip(k))['text'],flush=True)
with ThreadPoolExecutor(3) as pool:
 seen=set()
 for _ in range(180):
  for p in sorted((work/'ledger').glob('*.json')):
   r=read(p);k=p.stem[7:]
   if k not in seen and not r.get('reused') and r['status']=='stored':
    seen.add(k)
    pool.submit(view,k)
  if len(seen)>=7:break
  time.sleep(7)

