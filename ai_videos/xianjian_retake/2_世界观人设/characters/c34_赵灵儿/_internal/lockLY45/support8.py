from recut import *
from tools import image_fetch
from tools.service_request import RequestLog
def proof(j):
 k=f'face{j}'
 f=v8/(k+'.log');target=v8/(k+'.png')
 info=f.read_text(encoding='utf8',errors='ignore').replace('\\"','"')
 tid=re.search('thread_id.{1,10}?([a-f0-9-]{36})',info)[1]
 assert not target.exists()and tid in (chars/'_internal/request_log.md').read_text(encoding='utf8')
 assert not list((Path.home()/'.codex/generated_images'/tid).glob('**/*.png'))
 assert 'hit your usage limit'in info and '"status": "failed"'in info and '"returncode": 1' in info
 return dict(thread=tid,result='failed',reason='usage limit',files=[],proof=rel(f))
def fill(j):
 auth=read(v8/'approval.json')['permission']
 k=f'face{j}';target=v8/(k+'.png');out=v8/(k+'_el.png');job=out.with_suffix('.job.json')
 log=RequestLog(out)
 options=dict(model=image_fetch.DEFAULT_MODEL,aspect='16:9',quality='high',resolution='2K')
 secret=image_fetch.api_key()
 if job.exists():
  data=read(job);assert data.get('gid'),data['status']
 else:
  failed=proof(j);refs=[];bases=refs8(j);prompt=(v8/(k+'.txt')).read_text(encoding='utf8')
  data=dict(status='prepare',start=ts(),ref=[rel(b)for b in bases],sha256=[sha(b)for b in bases],options=options,authorization=auth,prior=failed,prompt=prompt)
  with job.open('x',encoding='utf8')as f:json.dump(data,f,ensure_ascii=False)
  for base in bases:
   def encode():
    refs.append(image_fetch.inline(base));return dict(reference=sha(base),count=len(refs))
   log.invoke('elevenlabs','image_fetch.inline',dict(image=base,authorization=auth),encode)
  data['status']='submitting';save(job,data)
  gid=log.invoke('elevenlabs','image_fetch.create',dict(**options,authorization=auth,references=bases,prompt=prompt,prior=failed),lambda:image_fetch.create(secret,prompt,refs=refs,target=out,**options))
  assert isinstance(gid,str)and gid
  data.update(gid=gid,status='submitted',sent=ts());save(job,data);print(ts(),k,gid,flush=True)
 if not out.exists():
  log.invoke('elevenlabs','image_fetch.wait_download',dict(generation_id=data['gid'],output=rel(out)),lambda:image_fetch.wait_download(secret,data['gid'],out))
 with Image.open(out)as im:
  data.update(status='stored',dims=im.size,hash=sha(out),stored=ts());im.verify()
 save(job,data)
 promote(out,target)
 print(ts(),k,'ready',data['dims'],flush=True)
if __name__=='__main__':
 if sys.argv[1]=='proof':
  for j in range(8):
   if (v8/f'face{j}.log').stat().st_size>500:print(proof(j)['thread'],j)
 else:
  with cf.ThreadPoolExecutor(3)as pool:list(pool.map(fill,[int(j)for j in sys.argv[1:]]))
