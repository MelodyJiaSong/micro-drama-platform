from supply import *
def job(k):
 f=cache/k/'ticket.json'
 if take(k):return True
 if recorded(f):return resume(f)
 return run(k)
if __name__=='__main__':
 HotspotReviewGate().check(cache,'pre_audio')
 sp.model=jm
 todo=[]
 for k in cases:
  if take(k) or k in switch:continue
  t=cache/(k+'_el')/'ticket.json'
  if recorded(t):
   a=status(read(t)['request_id'])
   save(t.parent/'reconcile.json',a)
   if a['state']=='completed':replacement(k);continue
   if a['state']!='unknown' or a.get('artifacts')or a.get('result')or 'Connection timed out' not in (a.get('error')or''):continue
  todo.append(k)
 if len(sys.argv)>1:todo=todo[:int(sys.argv[1])]
 print(len(todo),todo[:6],flush=True)
 with ThreadPoolExecutor(4)as pool:
  for j in range(0,len(todo),8):
   results=list(pool.map(job,todo[j:j+8]))
   if not any(results):break
