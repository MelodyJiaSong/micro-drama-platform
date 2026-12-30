from take110 import *
from tools.dreamina_receipt import classify_receipt
k='G12';d=W/k
s=read(d/'receipt.json');r=classify_receipt(s);print(r['stage'],r['failure_phase'],r['may_retry_upload'],flush=True)
assert r['may_retry_upload'] and not r['credit_count'] and not (d/'video.json').exists()
verify()
a=d/('upload-failed-'+s['submit_id'])
a.mkdir(exist_ok=False);stamp=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(a)))
save(a/'classify.json',dict(receipt=r,retry=stamp))
for name in ('err.txt','dispatch_error.txt','receipt.txt','receipt.json','sent.json'):
 p=d/name
 if p.exists():p.rename(a/name)
os.environ['MEDIA_GENERATION_ATTEMPT']=stamp
send(k)
for i in range(60):
 collect(k)
 if (d/'video.json').exists():break
 if (d/'status.json').exists() and read(d/'status.json')['status']in ['fail','failed','cancelled']:break
 time.sleep(28)
