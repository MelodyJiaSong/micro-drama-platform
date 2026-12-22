from rain_ready import *
work=out
log=ep/'_internal/request_log.md'
entries={};tasks=[read(f)for f in sorted((work/'ledger').glob('*.json'))]
with log.open('rb')as s:
 s.seek(max(0,log.stat().st_size-790000))
 body=s.read().decode('utf8','replace')
for line in body.splitlines():
 if '"stdout": "{' in line and 'submit_id' in line:
  try:
   row=json.loads(json.loads('{'+line.strip().rstrip(',')+'}')['stdout'])
   entries[row['submit_id']]=row
  except Exception:pass
out={}
for t in tasks:
 state=t['status']
 if state=='pending':
  x=entries.get(t.get('sid'),{})
  q=x.get('queue_info',{}) or {}
  state=q.get('queue_status',t.get('remote','收录'))
  if state=='Queueing':state+=str(q.get('queue_idx'))
 out[t['key'].split('_')[-1]]=state
print(stamp(),out)

