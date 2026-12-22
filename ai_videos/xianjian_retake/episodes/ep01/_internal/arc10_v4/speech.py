from catalog import *
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
import hashlib,subprocess,time,re,concurrent.futures,threading
modeldb=read(w/'catalog.json')
model=modeldb['default_voice_model']
voices={x['name']:x['id']for m in modeldb['models'] if m['id']==model for x in m['voices']}
cache=w/'speech';cache.mkdir(exist_ok=True)
log=RequestLog(cache)
def call(op,info,fn):return log.invoke('media_generation_service',op,info,fn)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def status(rid):
 return call('GET /v1/jobs/'+rid,{'job_id':rid},lambda:MediaClient().request('GET','/v1/jobs/'+rid))
def original(tag):
 rid=read(ep/f'audio/preview/yu_hang_voice/{tag[:3]}/_internal/{tag}-request.json')['job_id']
 a=status(rid);save(cache/(tag+'.json'),a)
 print(tag,rid,a.get('state',a.get('status')),len(a.get('artifacts',[])),str(a.get('error'))[:60])
def asset(i):
 path=next(chars.glob(f'c{i}_*/views/*_audio.mp3'))
 if i in (4,5,19):
  source=next(path.parent.parent.glob('*_turntable.mp4'))
  path=cache/f'full{i}.mp3'
  if not path.exists():subprocess.run(['ffmpeg','-loglevel','error','-i',source,'-vn','-ac','1','-ar','48000','-b:a','192k',path],check=True)
 fp=cache/f'c{i}.json'
 if not fp.exists():
  r=call('POST /v1/assets',{'path':str(path),'sha256':sha(path)},lambda:MediaClient().upload(path))
  save(fp,dict(id=r['id'],sha=sha(path)))
 a=read(fp);assert a['sha']==sha(path)
 return a['id']
def render(row):
 key,who,voice,body,style=row
 folder=cache/key;folder.mkdir(exist_ok=True)
 ticket=folder/'ticket.json'
 if (folder/'result.json').exists():return
 c=MediaClient()
 if not ticket.exists():
  if type(voice)==int:
   opts={'reference_asset_ids':[asset(voice)]}
   prompt=f'严格保持参考音色和年龄，标准普通话。{style}，自然有停顿、语气像真人对话。单人干声，没有环境声、音乐、音效或旁白，不读提示词和参考原话。只说一次引号内的台词。「{body}」'
  else:
   opts={'voice_id':voices[voice]};prompt=body
  rid=audio_request_id(model,prompt,1,opts)
  req=dict(model=model,request_id=rid,prompt=prompt,options=opts,authorization='本剧 EP01–10 分镜预览，按用户要求修复缺少的台词，仅补听审声音。')
  with ticket.open('x',encoding='utf8') as f:json.dump(req,f,ensure_ascii=False)
  job=call('POST /v1/jobs',req,lambda:c.generate(**req))
  assert job['id']==rid
 else:
  rid=read(ticket)['request_id'];job=status(rid)
 for j in range(15 if model!=modeldb['default_voice_model'] else 85):
  state=job.get('state',job.get('status'))
  if state in ('completed','failed','error','cancelled','unknown'):break
  time.sleep(9);job=status(rid)
 save(folder/'status.json',job)
 if state!='completed':
  print(key,state,str(job.get('error'))[:85],flush=True);return
 files=call('GET artifacts',{'job_id':rid,'output':str(folder)},lambda:c.download(rid,folder))
 audio=next(Path(i) for i in files if Path(i).suffix.lower() in ('.wav','.mp3','.m4a'))
 save(folder/'result.json',dict(who=who,text=body,path=audio.name,sha=sha(audio),rid=rid))
 print(key,'ok',audio.stat().st_size,flush=True)
if __name__=='__main__':
 HotspotReviewGate().check(cache,'pre_audio')
 if sys.argv[1]=='test':
  for tag in ['s19_02','s19_03','s19_04','s20_05']:original(tag)
  render(['049_1','张四',29,'你这一去就是一天一夜，我差点就以为你回不来了！','船上候了一天的朋友终于见到对方，口气又急又喜'])
  render(['096_1','孩子','阳光小男孩','马儿快跑，马儿快跑，马儿不吃墙头草……',''])
 else:
  rows=read(w/'speechplan.json')
  with concurrent.futures.ThreadPoolExecutor(max_workers=int(sys.argv[1])) as pool:list(pool.map(render,rows))
