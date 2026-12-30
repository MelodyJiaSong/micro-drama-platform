from pathlib import Path
import os,sys,subprocess as sp,hashlib,json,time,datetime,uuid
from collections import Counter
from tools import shot_take,video_review as vr
from tools.service_request import RequestLog
from tools.media_client import MediaClient
from tools.gen_turntable_videos import video_url
root=Path.cwd()
W=Path(__file__).resolve().parent.relative_to(root)
I=W.parent;E=I.parents[1];D=E.parents[1];H=I/'lotus_pass125'
K=H/'conform';P=E/'previews/ep03_lotus_photo127'
read=lambda p:json.loads(Path(p).read_bytes())
def write(p,x):
 p=Path(p);t=p.with_suffix('.'+str(os.getpid())+'.part')
 t.write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8');t.replace(p)
def sha(p):
 with Path(p).open('rb')as o:return hashlib.file_digest(o,'sha256').hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
bid='01fb0d8b520444219858eb48ae860ae3'
folder=vr.QUEUE/bid
review=read(folder/'review.json')
q=review['plan'];rows=q['rows'];target=P/'preview.json';doc=read(target);plan=read(K/'plan.json')
assert q['source_hash']==sha(target)==read(I/'lotus_photo127/ledger.json')['source'] and len(rows)==72
assert read(folder/'clicked.json')['digest']==vr.fingerprint(review)
assert read(I/'lotus_photo127/ledger.json')['digest']==vr.fingerprint(review)
assert [x['group']for x in rows]==[x['id']for x in plan['edit'] if x['action']=='planned_only']
assert len(set(x['group']for x in rows))==len(rows)
assert sha(K/'plan.json')==read(K/'precut.json')['manifest']
cache={x['id']:x for x in read(K/'precut.json')['files']}
log=RequestLog(target)
def receipts():
 result={}
 for j,r in enumerate(rows):
  n=r['group'];p=folder/f'{j}.json'
  if (folder/f'{j}.recovery.json').exists():p=folder/f'{j}.recovery.json'
  if not p.is_file():continue
  try:k=read(p)
  except Exception:continue
  assert k['request_id']==str(uuid.uuid5(uuid.UUID(bid),n))
  result[n]=k
 return result
def status():
 a=receipts();accepted={k:v for k,v in a.items()if 'receipt'in v}
 stopped={k:v for k,v in a.items() if 'stopped'in v}
 assert len(set(x['receipt']['submit_id']for x in accepted.values()))==len(accepted)
 stages={}
 for k,v in accepted.items():
  temp=W/k/'status.json'
  stages[k]='downloaded' if (W/k/'video.json').is_file()else read(temp)['state'] if temp.is_file()else v['receipt'].get('gen_status')or 'submitted'
 stats=dict(at=utc(),batch=bid,accepted=len(accepted),left=len(rows)-len(a),stopped=stopped,states=dict(Counter(stages.values())),byid=stages,creditsInReceipts=sum(v['receipt'].get('credit_count')or 0 for v in accepted.values() if isinstance(v['receipt'].get('credit_count'),(int,float))))
 return stats
if __name__=='__main__':
 data=status();print(str({k:v for k,v in data.items()if k!='byid'})[:500]);print('failures',[(k,v)for k,v in data['byid'].items()if v in ['fail','failed','cancelled','error']])

