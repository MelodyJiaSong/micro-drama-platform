from breezerefs import *
import common_s as m
from collections import Counter
def update():
 samples={}
 ids={}
 for k in keys:
  prompt=(pack(k)/'prompt.txt').read_text('utf8').strip()
  samples[k]=prompt
  f=T/'ledger'/(k+'.json')
  if f.exists() and rd(f).get('sid'):ids[rd(f)['sid']]=k
 r=subprocess.run([sys.executable,'tools/service_call.py','--target',rel(E),'--','dreamina','list_task','--limit=90'],capture_output=True,encoding='utf8')
 if r.returncode!=0:raise RuntimeError(r.stderr[-300:])
 data=json.loads(r.stdout)
 assert isinstance(data,list)
 out=[];matched=[]
 for row in data:
  key=row.get('prompt','').split('\n')[0].strip()
  if key not in keys and row.get('submit_id')not in ids:continue
  ref=ids.get(row.get('submit_id'),key)
  ismatch=row.get('prompt','').strip()==samples[ref]
  entry=dict(key=ref,match=ismatch,sid=row['submit_id'],state=row['gen_status'],reason=str(row.get('fail_reason',''))[:280])
  out.append(entry)
  if ismatch or row['submit_id']in ids:matched.append(entry)
 stamp=m.stamp()
 f=T/'history'/(stamp.replace(':','')+'.json')
 m.save(f,dict(when=stamp,seen=len(data),keys=matched,other=out))
 print('total',len(data),'current',len(matched),Counter(x['state']for x in matched),'exact',sum(z['match']for z in matched),flush=True)
 print('failed',[(x['key'],x['reason'][:110])for x in matched if x['state']=='fail'])
 return matched
if __name__=='__main__':update()
