from boards import *
from tools import image_fetch
from tools.service_request import RequestLog
auth='用户允许本轮缺图使用 ElevenLabs 的 GPT 图片服务，可能消耗额度。'
def resolve(base,k,target):
 audit=(chars/'_internal/request_log.md').read_text(encoding='utf8')
 evidence=[]
 for f in sorted(base.glob(k+'*.log'))+sorted((base/'attempts').glob(k+'*.log')):
  if f.stat().st_size<150:continue
  msg=f.read_text(encoding='utf8',errors='ignore')
  if 'Original request outcome unknown' in msg:continue
  tid=re.search('thread_id.{1,10}?([a-f0-9-]{36})',msg)[1]
  hits=list((Path.home()/'.codex/generated_images'/tid).glob('**/*.png'))
  assert not hits and 'failed' in msg and '429' in msg and tid in audit
  evidence.append(dict(thread=tid,reason='HTTP 429',result='failed',files=[],proof=rel(f)))
 assert evidence and not target.exists()
 return evidence
def generate(j):
 isportrait=isinstance(j,str)
 if isportrait:
  folder=w.parent/'expressions_v13';base=folder/'source.png';k=j;key=k+'_v3'
  target=folder/(key+'.png');prompt=(folder/(j+'_v1.txt')).read_text(encoding='utf8')
  assert not list(folder.glob(j+'*.png'))
  if j=='set2':prompt=prompt.replace('2:1','16:9').replace('正方形照片','8:9竖幅近照')
 else:
  folder=w;base=src;k=f'b{j:02}';key=k+'_gpt';target=folder/(k+'.png')
  assert not any(f.stat().st_size==0 for f in folder.glob(k+'*.log'))
  assert not list(folder.glob(k+'*.png'))
  prompt=(folder/(k+'.txt')).read_text(encoding='utf8')
  if j==8:prompt+='\n一二格均为白天古代客栈客房，女子衣衫完整看向逍遥。第三格青年护在女子前面，第四格两人对坐。'
  if j==11:prompt+='\n第四格林间回望时只拍灵儿，眼里噙着泪，身后是暖色阳光中的石阶。'
  if j==19:prompt+='\n第一格两人并坐看夕阳，后三格女主在白天明亮的苏州街头，视线高度随镜头变化。'
 out=folder/(key+'.png');job=out.with_suffix('.job.json');log=RequestLog(out)
 secret=image_fetch.api_key()
 options=dict(model=image_fetch.DEFAULT_MODEL,aspect=('16:9'if j=='set2'else '1:1') if isportrait else '16:9',quality='high',resolution='2K')
 if job.exists():
  data=read(job);assert data.get('gid'),data['status']
 else:
  failed=resolve(folder,k,target)
  data=dict(status='prepare',start=ts(),ref=rel(base),sha256=sha(base),options=options,authorization=auth,prior=failed,prompt=prompt)
  with job.open('x',encoding='utf8')as f:json.dump(data,f,ensure_ascii=False)
  refs=[]
  def encode():
   refs.append(image_fetch.inline(base));return dict(reference=sha(base),count=len(refs))
  log.invoke('elevenlabs','image_fetch.inline',dict(image=base,authorization=auth),encode)
  data['status']='submitting';save(job,data)
  gid=log.invoke('elevenlabs','image_fetch.create',dict(**options,authorization=auth,references=[base],prompt=prompt,prior=failed),lambda:image_fetch.create(secret,prompt,refs=refs,target=out,**options))
  assert isinstance(gid,str)and gid
  data.update(gid=gid,status='submitted',sent=ts());save(job,data);print(ts(),key,gid,flush=True)
 if not out.exists():
  log.invoke('elevenlabs','image_fetch.wait_download',dict(generation_id=data['gid'],output=rel(out)),lambda:image_fetch.wait_download(secret,data['gid'],out))
 with Image.open(out)as im:
  data.update(status='stored',dims=im.size,hash=sha(out),stored=ts());im.verify()
 save(job,data)
 if not isportrait:promote(out,target)
 print(ts(),key,'ready',data['dims'],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(generate,[int(k)if k.isdigit()else k for k in sys.argv[1:]]))

