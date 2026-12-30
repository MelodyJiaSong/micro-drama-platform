from repair import *
from voicefix import cast_audio
def resolve(k):
 if take(k):return True
 f=cache/(k+'_el')/'status.json'
 if not recorded(f):return False
 q=read(f)
 if q.get('state')!='unknown' or 'Connection timed out'not in q.get('error',''):return False
 if not (f.parent/'manifest.json').exists():
  try:recover(f)
  except Exception as exc:print('recovery',k,str(exc)[:95],flush=True)
 if take(k):return True
 if (f.parent/'manifest.json').exists():
  req=q['request']
  rid=audio_request_id(el,req['prompt'],1,req['options'],q['id'])
  a=status(rid)
  save(f.parent/'retry_status.json',a)
  if a['state']=='completed':recover(f)
  elif a['state']=='unknown' and 'Connection timed out'in a.get('error','')and not a.get('artifacts')and not a.get('result'):
   cast_audio(k)
 return bool(take(k))
def runcheck(k):
 try:return resolve(k)
 except Exception as exc:print(k,str(exc)[:150],flush=True)
if __name__=='__main__':
 HotspotReviewGate().check(cache,'pre_audio')
 for j in range(int(sys.argv[1])):
  pending=[k for k in cases if int(k[:3])>=86 and not take(k) and recorded(cache/(k+'_el')/'status.json') and not(cache/k/'recut/manifest.json').exists()]
  if pending:
   print('check',pending,flush=True)
   with ThreadPoolExecutor(2)as pool:list(pool.map(runcheck,pending))
  if all(take(k)for k in cases if int(k[:3])>=86):break
  if j<int(sys.argv[1])-1:time.sleep(30)
