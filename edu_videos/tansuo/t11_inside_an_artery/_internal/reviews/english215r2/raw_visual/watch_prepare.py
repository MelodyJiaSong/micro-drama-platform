import json,time,concurrent.futures
from pathlib import Path
from prepare_samples import one,EP,OUT
m=json.loads((EP/'reviews/english215r2/generation_plan.json').read_text(encoding='utf-8'));pending={x['shot']:x for x in m['shots']};done=[]
while pending:
 ready=[]
 for key,x in list(pending.items()):
  jp=EP/'renders/english215r2'/key/'job.json'
  try:j=json.loads(jp.read_text(encoding='utf-8'))
  except (FileNotFoundError,json.JSONDecodeError):continue
  if j.get('state')=='completed' and (jp.parent/'video.mp4').exists():ready.append(x)
 if ready:
  with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
   for key in pool.map(one,ready):done.append(key);pending.pop(key,None);print('READY '+key,flush=True)
 (OUT/'sampling_progress.json').write_text(json.dumps({'ready':done,'pending':list(pending),'total':len(m['shots'])},indent=2)+'\n',encoding='ascii')
 if pending:time.sleep(15)
print('ALL_12_SAMPLED',flush=True)
