"""按原请求逐项检查终态、进程、会话与文件。未知任务绝不批量重放。"""
from resolve_image import *
import datetime,subprocess
from concurrent.futures import ThreadPoolExecutor
def history(p,logs):
 return next(k for k,v in logs.items()if v.get('request',{}).get('target')and Path(v['request']['target']).resolve()==p)
def live(r):
 pid=int(r['process']);tid=r.get('thread')or ''
 assert not tid or re.fullmatch('[a-f0-9-]{36}',tid)
 cmd="$ErrorActionPreference='Stop';$key='"+tid+"';$hits=Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -eq "+str(pid)+" -or ($key.Length -gt 0 -and $_.Name -in ('codex.exe','node.exe','python.exe') -and $_.CommandLine -like ('*'+$key+'*')) };foreach($hit in $hits){Write-Output $hit.ProcessId}"
 return subprocess.check_output(['powershell.exe','-NoProfile','-NonInteractive','-Command',cmd],text=True,creationflags=subprocess.CREATE_NO_WINDOW).strip().split()
def prepare_retry(tag):
 k,v,a,b=tag.split('.');src=file(k,v,int(a));dst=file(k,v,int(b))
 assert not dst.exists()and not src.exists()and not dst.with_suffix('.log').exists()
 assert 0<int(a)<int(b)and len([p for p in (root/'photos').glob('hd*/'+k+'/'+v+'.log')if not p.with_suffix('.png').exists()])<3
 logs=ar.photo_events(RequestLog(src).path)
 r=inspect_error(src.with_suffix('.log'),logs)
 assert 'error'in r['requestState']and 'result'not in r['requestState']
 running=live(r);r['running']=running;assert not running,(src,running)
 if not r['terminalError']and not r.get('thread'):
  note=src.with_suffix('.log').read_text('utf8')
  assert 'Media service HTTP 409:'in note and 'timed out after 1800 seconds'in note
  # 外层进程由服务在 1800 秒终止，独立回查原键。任一结果可取或终态不明时不做新请求。
  snaps=[(p,json.loads(p.read_bytes()))for p in (root/'reconciliation').glob('recovery_*.json')]
  matching=[(p,v)for p,v in snaps if v.get('source')==r['log']]
  assert len(matching)>=2 and len({v['id'] for p,v in matching})==1
  assert all('Invalid recovery artifact'in v.get('failure','') and 'HTTP 409'in v['failure']and 'result'not in v for p,v in matching)
  assert 'timed out after 1800 seconds' in str(logs[r['request']]['error'])
  import uuid
  output=str(uuid.uuid5(uuid.NAMESPACE_URL,str(src.resolve())))
  assert output in note
  r['recoveries']=[dict(id=v['id'],receipt=p.name,digest=sha(p))for p,v in matching]
  assert not live(dict(process=r['process'],thread=output))
  r['terminalError']=True;r['basis']='服务明确终止外层命令。查两次原任务均返回 409 无效产物，目标和进程均不在。'
 elif not r['terminalError']:
  assert r.get('timeout')and r['unknown'] and not r['matches']and len(r['execution'])==1
  prev=r['execution'][0]
  stamp=datetime.datetime.fromisoformat(prev['last'].replace('Z','+00:00'))
  gap=(datetime.datetime.now(datetime.timezone.utc)-stamp).total_seconds()
  assert gap>240 and not prev['imageEvents'],(src,gap)
  r['lastEventAge']=gap
  pid=r['process']
  assert prev['type']in ('message','item_completed','function_call_output','function_call',None,'token_count','task_complete','turn_aborted','reasoning','agent_message')
  assert 'media service http 409'in src.with_suffix('.log').read_text('utf8').lower()
 orig=logs[r['request']]['request']['request'];refs=[]
 for f in orig['references']:
  p=Path(f['path'])
  assert p.exists()and p.stat().st_size==f['bytes']and sha(p)==f['sha256'];refs.append(p)
 if k in keys and keys[k][0]in extra and k!='after_hallway':
  assert refs[0]==file(keys[k][1],v),'底板已换版'
 if k=='after_hallway':
  from entry_views import state_ref
  assert refs[0].resolve()==file('hallway',v,state_ref[v]).resolve()
 f=root/'reconciliation'/('checked_'+r['request']+'.json')
 r.update(target=dst.relative_to(root).as_posix(),checked=datetime.datetime.now().astimezone().isoformat(),basis='原 CLI 已退出、日志为错误、无产物及结果回执。限所列原请求恢复一次。')
 assert not f.exists()
 dump(f,r)
 print(k,v,r['request'],'旧结果不可恢复，已核对',flush=True)
 return k,v,orig['prompt'],refs,'hd%02d'%int(b),f
def run(tag):
 a=prepare_retry(tag)
 k,v,_,_,h,p=a;dst=root/'photos'/h/k/(v+'.png')
 try:render(*a[:-1])
 finally:
  logs=ar.photo_events(RequestLog(dst).path);key=history(dst,logs)
  r=json.loads(p.read_bytes())
  dump(p.with_name('follow_'+r['request']+'.json'),dict(source=r['request'],check=sha(p),target=key,stage=sorted(logs[key].keys()),file=sha(dst)if dst.exists()else None))
if __name__=='__main__':
 jobs=sys.argv[1:]
 if not jobs:raise ValueError('显式指定原任务')
 with ThreadPoolExecutor(max_workers=2)as pool:
  for step in [pool.submit(run,t)for t in jobs]:
   try:step.result()
   except Exception as e:print(type(e),str(e)[:203],flush=True)
