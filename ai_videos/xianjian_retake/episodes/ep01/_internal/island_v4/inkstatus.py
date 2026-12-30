from watchwind import *
import leafstatus as s
for d in [s.dest,U/'boat',U/'watch']:
 req=rd(d/'request.json');rid=req['request_id']
 try:
  q=invoke('GET /v1/jobs',dict(job_id=rid,purpose='林战故事板原请求进度查询'),lambda:mc.request('GET',f'/v1/jobs/{rid}',timeout=45))
  print(d.name,q['state'],len(q.get('artifacts',[])),flush=True)
  save(d/'board_status.json',q)
  if q['state']=='completed':
   if not (d/'take.json').exists():
    paths=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:mc.download(rid,d))
    p=next(Path(x)for x in paths if Path(x).suffix.lower()in ['.mp3','.wav','.m4a','.aac'])
    assert p.resolve().is_relative_to(d.resolve())
    save(d/'take.json',dict(src=rel(p),sha=sha(p)))
   s.dest=d; print(''.join(x['text'] for x in s.words()))
 except Exception as ex: print(type(ex),str(ex)[:90])
