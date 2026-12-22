from light import *
from collections import Counter
def history(key):
 f=ward/'logs'/(key+'.log')
 if not f.is_file():return 'new'
 if not f.stat().st_size:return 'running'
 v=f.read_text(encoding='utf8',errors='replace').replace('\\"','"')
 if 'Resource deadlock avoided' in v and 'event": "request' in v:return 'not_sent'
 m=re.search(r'"thread_id": "([a-f0-9-]+)"',v)
 if not m:return 'check'
 d=Path.home()/'.codex';tid=m[1]
 if list((d/'generated_images'/tid).glob('*.png')):return 'recover'
 p=next((d/'sessions/2026/12/21').glob('*'+tid+'*.jsonl'),None)
 if not p:return 'check'
 ev=[json.loads(s)['payload']for s in p.read_bytes().splitlines()]
 calls=[e for e in ev if 'call'in str(e.get('type')) and not 'output' in str(e.get('type'))]
 out=[str(e.get('output','')) for e in ev if 'call_output'in str(e.get('type'))]
 if any(e.get('type')=='image_generation_call' and e.get('status')=='completed' for e in ev):return 'recover'
 if '"timed_out": true'in v and not calls and not out and 'Reconnecting' in v and not '"images": [{'in v:return 'not_sent'
 if out and len(calls)==len(out) and all('image generation failed' in a or 'network error: error sending request' in a for a in out):return 'failed'
 if '"status": "failed"' in v and '"status": "completed"'not in v and 'FAILED' in v:return 'failed'
 return 'check'
queue=read(ward/'jobs.json')
def state(t):
 if (root/t['out']).exists():return 'done'
 for suffix in ['_last','_lite','_sm','']:
  v=history(t['key']+suffix)
  if v!='new':return v+suffix
 return 'new'
def tiny(f,out,width):
 if not out.exists():
  out.parent.mkdir(exist_ok=True,parents=True)
  ff('-i',f,'-vf',f"scale='min(iw,{width})':-2:flags=lanczos",'-q:v',3,'-pix_fmt','yuvj420p',out)
  assert Image.open(out).width>=600
 return out
def resize(t,version):
 assert t['old']==sha(root/t['src'])
 folder=ward/'delivery_refs'
 f=tiny(root/t['src'],folder/(t['key']+'.jpg'),1060)
 person=folder/'X48.jpg'
 if version=='_last':f=tiny(root/t['src'],folder/(t['key']+'_retry.jpg'),920)
 return f,person
def run(t):
 key=t['key']
 current=state(t)
 if current in ('done','check','recover')or current.startswith('running'):return current
 count=sum((ward/'logs'/(key+s+'.log')).is_file()for s in ('','_sm','_lite','_last'))
 if count>=3:return 'stop'
 suffix='_lite'if not (ward/'logs'/(key+'_lite.log')).exists() else '_last'
 if count==2:suffix='_last'
 f,person=resize(t,suffix)
 dest=root/t['out'];q=ward/'prompts'/(key+suffix+'.txt');log=ward/'logs'/(key+suffix+'.log');out=ward/'redo'/(key+suffix+'.png')
 with lock:time.sleep(1.9)
 if log.exists()or dest.exists():return 'skip'
 with log.open('xb')as r:
  txt(q,instruction(t))
  code=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(q),'--ref',rel(f),'--ref',rel(person)],cwd=root,stdout=r,stderr=subprocess.STDOUT).returncode
 if out.exists()and not code:
  with Image.open(out)as im:
   w,h=im.size;im.verify()
   if 1.66<w/h<1.9 and w>1050:promote(out,dest);status='ok'
   else:status=f'format:{w}/{h}'
 else:status=history(key+suffix)
 print(ts(),key,status,flush=True)
 return status
if __name__=='__main__':
 states={t['code']:state(t)for t in queue}
 print(ts(),Counter(states.values()),flush=True)
 if len(sys.argv)>1:
  tiny(src,ward/'delivery_refs/X48.jpg',720)
  limit=int(sys.argv[1])
  if sys.argv[2]=='fresh':
   reserved=[t['code']for t in queue if t['code'] in old+order or t['code']<231 or t['code']>=600]
   group=[t for t in queue if states[t['code']]=='new' and t['code']not in reserved]
  elif sys.argv[2]=='failed':group=[t for t in queue if states[t['code']].startswith(('failed','not_sent'))and not states[t['code']].endswith('_last')]
  else:group=[t for t in queue if states[t['code']]=='new']
  group.sort(key=lambda t:(t['code']not in order,t['sid'],t['code']))
  if len(sys.argv)>3:group=group[:int(sys.argv[3])]
  print(len(group),[t['code']for t in group[:10]],flush=True)
  with ThreadPoolExecutor(limit)as pool:print(Counter(pool.map(run,group)),flush=True)

