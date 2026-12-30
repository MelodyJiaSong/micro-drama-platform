"""故障回读。不接触他人会话，不重发原请求或修改审计。只取原图任务的终态、尺寸和路径。"""
from stock import *
import datetime,sys
from collections import Counter
def inspect_error(p,logs):
 p=p.resolve();note=p.read_text('utf8',errors='replace').replace(chr(92)+'"','"')
 match=[(key,z)for key,z in logs.items() if z.get('request',{}).get('target') and Path(z['request']['target']).resolve()==p.with_suffix('.png')]
 assert len(match)==1,p
 key,log=match[0]
 rec=dict(file=p.relative_to(root).as_posix(),request=key,requestState=sorted(log),process=log['request'].get('pid'),log=sha(p))
 rec['terminalError']=bool('error'in log and '"status": "failed"'in note and 'FAILED:'in note)
 m=re.findall(r'"thread_id"\s*:\s*"([0-9a-f-]{36})"',note)
 rec['unknown']='结果未知'in note and not rec['terminalError']
 rec['thread']=m[0]if m else None
 rec['newPossible']=rec['terminalError']
 if m:
  tid=m[0]
  profile=Path.home()/'.codex'
  rec['matches']=[dict(path=f.name,bytes=f.stat().st_size,sha256=sha(f))for f in (profile/'generated_images'/tid).glob('*')if f.is_file()]
  rec['execution']=[]
  for f in (profile/'sessions/2026/12/29').glob('rollout-*-'+tid+'.jsonl'):
   allrows=[json.loads(l)for l in f.read_text('utf8').splitlines()if l.strip()]
   last=allrows[-1]
   out=str(last['payload'].get('output',''))
   stat=Counter(j['payload'].get('status')or j['payload'].get('type')or j['type']for j in allrows if 'image' in str(j['payload'].get('type','')))
   rec['execution'].append(dict(file=f.name,sha256=sha(f),last=last['timestamp'],imageEvents=stat,type=last['payload'].get('type'),connectionLost=any(t in out for t in ('BrokenPipe','transport failed','ServiceUnavailable'))))
  if rec['unknown']:
   rec['timeout']=('"timed_out": true'in note)
   rec['connectionLost']=any(r['connectionLost']for r in rec['execution'])
   rec['newPossible']=False
 if not rec['terminalError']and not rec['unknown']:rec['other']=note[-137:]
 return rec
def lookup():
 l=ar.photo_events(RequestLog(file('stonegate','front')).path);report=[]
 for p in root.glob('photos/hd*/*/*.log'):
  if not p.stat().st_size or p.with_suffix('.png').exists():continue
  if any(z.parent.parent.name>p.parent.parent.name for z in (root/'photos').glob('hd*/'+p.parent.name+'/'+p.name)):continue
  r=inspect_error(p,l);report.append(r)
  print(r['file'],r['request'][:8],r['thread'],r.get('process'),r['terminalError'],r.get('timeout'),r.get('matches'),[(q['last'],q['imageEvents'],q['connectionLost'])for q in r.get('execution',[])],r.get('other',''),flush=True)
 folder=root/'reconciliation';folder.mkdir(exist_ok=True)
 dump(folder/(datetime.datetime.now().strftime('%y%m%d_%H%M%S')+'.json'),report)
if __name__=='__main__':lookup()
