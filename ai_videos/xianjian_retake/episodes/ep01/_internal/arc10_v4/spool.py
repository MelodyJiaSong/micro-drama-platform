from continue_audio import *
HotspotReviewGate().check(cache,'pre_audio')
sp.model=jm
def process(k):
 try:
  if take(k):return True
  if (cache/(k+'_el')/'ticket.json').exists():return False
  return job(k)
 except Exception as e:print(k,str(e)[:100],flush=True);return False
ks=[k for k in cases if int(k[:3])>=79 and k not in switch and not take(k) and not (cache/(k+'_el')/'ticket.json').exists()]
print('waiting',len(ks),flush=True)
with ThreadPoolExecutor(4)as pool:
 for j in range(0,len(ks),12):
  if (w/'pause').exists():break
  ok=list(pool.map(process,ks[j:j+12]))
  print('batch',j,sum(ok),flush=True)
  if sum(ok)<4:break
