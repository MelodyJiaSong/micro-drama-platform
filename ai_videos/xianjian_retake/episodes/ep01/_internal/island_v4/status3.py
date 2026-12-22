from send import *
import re
from concurrent.futures import ThreadPoolExecutor
def responses():
 f=ep/'_internal/request_log.md'
 with f.open('rb')as fh:
  fh.seek(max(0,f.stat().st_size-3900000));s=fh.read().decode('utf8','ignore')
 data={}
 for i in re.findall(r'\x60\x60\x60json\s+({.+?})\s+\x60\x60\x60',s,re.S):
  if 'multimodal2video'not in i:continue
  z=json.loads(i)
  if z['time']<'2026-12-22T07:00:00' or z.get('event')!='result' or not z.get('response',{}).get('stdout'):continue
  r=json.loads(z['response']['stdout']);k=r['prompt'].splitlines()[0]
  if k in keys:
   data[k]=dict(key=k,sid=r['submit_id'],time=z['time'],request=z['request_id'],result=r['gen_status'],reason=r.get('fail_reason',''),credit=r.get('credit_count'))
 return data
def verify(k):
 r=data[k];print('prev',k,r['sid'],r['result'],r.get('credit'),str(r['reason'])[-98:],flush=True)
 s=shot_take.query(ep,r['sid'],None)
 print(k,s.get('gen_status'),str(s.get('fail_reason',''))[-155:],bool(shoot.video_url(s)),flush=True)
 save(run11/('recover_'+r['sid']+'.json'),dict(original=r,queried_at=stamp(),state=s.get('gen_status'),reason=s.get('fail_reason'),file=bool(shoot.video_url(s))))
if __name__=='__main__':
 data=responses();todo=[k for k in keys if k in data and read(run11/'ledger'/(k+'.json'))['status'] in ('check','failed')]
 print('no response',set(keys)-set(data));save(run11/'submissions.json',data)
 with ThreadPoolExecutor(4)as pool:list(pool.map(verify,todo))
