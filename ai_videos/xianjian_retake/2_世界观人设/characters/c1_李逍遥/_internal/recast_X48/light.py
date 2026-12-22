from run48 import *
from PIL import Image
def condensed(f,q,width):
 if not q.exists():
  q.parent.mkdir(exist_ok=True,parents=True)
  ff('-i',f,'-vf',f"scale='min(iw,{width})':-2:flags=lanczos",'-q:v',2,'-pix_fmt','yuvj444p',q)
  assert Image.open(q).width>600
 return q
def confirmed(k):
 log=ward/'logs'/(k+'.log')
 if not log.exists():return 'new'
 raw=log.read_text(encoding='utf-8',errors='replace').replace('\\"','"')
 if not raw:return 'running'
 if 'Resource deadlock avoided' in raw and 'event": "request' in raw:return 'nosend'
 m=re.search(r'"thread_id": "([a-f0-9-]+)"',raw)
 if not m:return 'unknown'
 tid=m[1];codex=Path.home()/'.codex'
 if list((codex/'generated_images'/tid).glob('*.png')):return 'recover'
 p=next((codex/'sessions/2026/12/21').glob('*'+tid+'*.jsonl'),None)
 if not p:return 'unknown'
 ev=[json.loads(s)['payload']for s in p.read_bytes().splitlines()if len(s)<100000]
 if any(e.get('type')=='image_generation_call' and e.get('status')=='completed'for e in ev):return 'recover'
 v=[e for e in ev if e.get('type')=='task_complete']
 if any(e.get('type')=='image_generation_call'and e.get('status')=='failed'for e in ev)or ('"status": "failed"' in raw and v and str(v[-1].get('last_agent_message','')).startswith('FAILED')):return 'failed'
 return 'unknown'
def warm(t):
 if (root/t['out']).exists():return 'done'
 return confirmed(t['key'])
def prepare(t):
 f=root/t['src'];assert sha(f)==t['old']
 return condensed(f,ward/'transfer'/(t['key']+'.jpg'),1280)
def runone(t):
 key=t['key'];f=prepare(t);log=ward/'logs'/(key+'_sm.log')
 if (root/t['out']).exists():return 'done'
 if log.exists():return 'prior'
 q=ward/'prompts'/(key+'_sm.txt');out=ward/'redo'/(key+'_sm.png');out.parent.mkdir(exist_ok=True,parents=True)
 txt(q,instruction(t))
 with lock:time.sleep(1.72)
 with log.open('xb')as r:
  rc=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(q),'--ref',rel(f),'--ref',rel(ward/'transfer/X48.jpg')],cwd=root,stdout=r,stderr=subprocess.STDOUT)
 if out.exists() and rc.returncode==0:
  with Image.open(out)as im:
   w,h=im.size;im.verify();assert 1.67<w/h<1.89 and w>1100
  promote(out,root/t['out']);status='ok'
 else:status=confirmed(key+'_sm')
 print(ts(),key,status,flush=True)
 return status
if __name__=='__main__':
 tasks=read(ward/'jobs.json');stat={t['code']:warm(t)for t in tasks}
 print(ts(),collections.Counter(stat.values()),flush=True)
 if len(sys.argv)>1:
  condensed(src,ward/'transfer/X48.jpg',826)
  avoid=old+[900,902,604,618,627,635,637,639,663,679,719,601,326,600,603,605,611,613,614,620,621]
  group=[t for t in tasks if stat[t['code']]in ('failed','nosend') or (stat[t['code']]=='new' and t['code']not in avoid)]
  group=[t for t in group if not (ward/'logs'/(t['key']+'_sm.log')).exists()]
  group.sort(key=lambda x: (stat[x['code']]=='new', x['code']not in order,x['code']))
  if len(sys.argv)>2:group=group[:int(sys.argv[2])]
  print(len(group),[t['code']for t in group][:10],flush=True)
  with ThreadPoolExecutor(int(sys.argv[1]))as pool:print(collections.Counter(pool.map(runone,group)),flush=True)

