from gate115 import *
from tools.dreamina_receipt import classify_receipt
k=sys.argv[1];d=W/k
s=read(d/'receipt.json');r=classify_receipt(s);print(r['stage'],r['failure_phase'],r['may_retry_upload'],flush=True)
assert k=='S37-G04-2' and s['submit_id']=='a7bc8c05-c492-42d9-a9ea-e72befe6ae95'
q=read(d/'prestore.json')
assert r['stage']=='submit_failed' and not r['credit_count'] and not q.get('credit_count')
assert q['gen_status']==s['gen_status']=='fail' and q['submit_id']==s['submit_id'] and q['fail_reason']==s['fail_reason']
assert 'resource_store' in q['fail_reason'] and 'dial tcp: lookup' in q['fail_reason'] and 'getaddrinfow:' in q['fail_reason']
assert not any((d/v).exists() for v in ['video.json','original.mp4','download.mp4'])
upload_review={'reason':'通用分类只识别 upload resource，本条为参考素材入库 resource_store。原回执及按原编号复查均明确 fail，建立上传连接之前 DNS 解析失败，素材入库请求未发到服务端，故未进入视频推理。两份回执均无费用字段，不声称实际扣费。','evidence':sha(d/'prestore.json'),'at':now()}
assert k in keys and not (d/'original.mp4').exists() and s['submit_id'] and s['gen_status']=='fail'
verify()
a=d/('upload-failed-'+s['submit_id'])
a.mkdir(exist_ok=False);stamp=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(a)))
save(a/'classify.json',dict(receipt=r,retry=stamp,upload_review=upload_review))
for name in ('prestore.json','err.txt','dispatch_error.txt','receipt.txt','receipt.json','sent.json','status.json'):
 p=d/name
 if p.exists():p.rename(a/name)
os.environ['MEDIA_GENERATION_ATTEMPT']=stamp
send(k)
