from gate115 import *
from tools.dreamina_receipt import classify_receipt
k=sys.argv[1];d=W/k
s=read(d/'receipt.json');r=classify_receipt(s);print(r['stage'],r['failure_phase'],r['may_retry_upload'],flush=True)
assert r['may_retry_upload'] and not r['credit_count'] and not (d/'video.json').exists()
assert k in keys and not (d/'original.mp4').exists() and s['submit_id'] and s['gen_status']=='fail'
verify()
a=d/('upload-failed-'+s['submit_id'])
a.mkdir(exist_ok=False);stamp=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(a)))
save(a/'classify.json',dict(receipt=r,retry=stamp))
for name in ('err.txt','dispatch_error.txt','receipt.txt','receipt.json','sent.json','status.json'):
 p=d/name
 if p.exists():p.rename(a/name)
os.environ['MEDIA_GENERATION_ATTEMPT']=stamp
send(k)
