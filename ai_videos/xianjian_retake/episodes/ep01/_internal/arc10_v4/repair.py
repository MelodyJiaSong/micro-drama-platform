from supply import *
from tools.media_audio import run_manifest
def recover(f):
 k=f.parent.name[:-3];a=read(f)
 if a['state']!='unknown' or take(k):return
 rid=a['id']
 b=status(rid)
 save(f.parent/'followup.json',b)
 if b['state']!='unknown' or b.get('artifacts') or b.get('result') or 'Connection timed out' not in b.get('error',''):return
 mf=f.parent/'manifest.json';req=a['request']
 assert req['model']==el and req['prompt']==cases[k][2]
 spec=dict(generation=dict(model=el,options=req['options']),items=[dict(id=k,text=req['prompt'])])
 save(mf,spec)
 if not (mf.parent/'_internal/records.json').exists():run_manifest(mf,[k])
 info=read(mf.parent/'_internal/records.json')['records'][k+'_s1.json']
 dest=f.parent/info['audio'];assert sha(dest)==info['sha256']
 save(f.parent/'result.json',dict(who=cases[k][1],text=cases[k][2],path=dest.name,sha=sha(dest),rid=info['job_id'],prev=rid))
if __name__=='__main__':
 for f in sorted(InternalArchive.glob(cache,'*_el/status.json')):
  try:recover(f)
  except Exception as exc:print(f.parent.name,str(exc)[:140],flush=True);break
