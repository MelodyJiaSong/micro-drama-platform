"""仅走仓库的媒体服务。已受理的请求按原编号查询，不换号重试。"""
from pathlib import Path
import sys,json,time,hashlib,subprocess as sp
I=Path(__file__).resolve().parent;D=I.parents[2];E=I.parent;R=I.parents[4];sys.path.insert(0,str(R))
from tools.media_audio import audio_request_id
from tools.service_request import RequestLog
from tools.media_client import MediaClient
root=E/'cue'/'_internal'
def get(p):return json.loads(p.read_text('utf8'))
def dump(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False),'utf8')
folder=root/'v2';folder.mkdir(exist_ok=True)
client=MediaClient()
log=RequestLog(folder)
def query(url):return log.invoke('media_generation_service','GET '+url,dict(path=url,purpose='风雪惊变全剧对白逐句核对'),lambda:client.request('GET',url,timeout=60))
catalog=query('/v1/models')
model=catalog['default_voice_model'];assert model=='seed_audio_1.5'
voices={v['id']:v['name']for v in next(x for x in catalog['models'] if x['id']==model and x['available'])['voices']}
lines=[]
for r in get(I/'timeline.json'):
 n=r['n'];k=r['who']
 if not k:continue
 v=get(root/f'c{k}'/'dialogue.json')['voice']['voice_id']
 if k==9:v='7595863434084749830'
 msg=r['text'];opts={'voice_id':v};rid=audio_request_id(model,msg,1,opts)
 if n==34:rid=get(root/'c9'/'prepare034.json')['submit_id']
 lines.append(dict(n=n,actor=r['speaker'],model=model,voice=voices[v],options=opts,request_id=rid,prompt=msg))
dump(folder/'roles.json',lines)
auth='用户明确要求《射雕英雄传》第一集全套 SeedAudio 配音，已授权音频积分消耗和返修。只用于声音。'
if 'submit' in sys.argv:
 for x in lines:
  n=x['n'];rid=x['request_id'];file=folder/(str(n)+'.json')
  if file.exists() or n in [2,3,6,34]:continue
  body=dict(model=model,prompt=x['prompt'],options=x['options'],request_id=rid,authorization=auth)
  dump(file,{'state':'reserved','id':rid})
  try:
   j=log.invoke('media_generation_service','POST /v1/jobs',body,lambda:client.generate(**body))
   assert j['id']==rid
   dump(file,dict(state=j['state'],id=rid));print(n,j['state'],flush=True)
  except Exception as e:
   print(n,str(e)[:250],flush=True);break
  time.sleep(3)
if 'check'in sys.argv:
 for x in lines:
  n=x['n'];rid=x['request_id'];file=folder/(str(n)+'.json')
  if n==34 or (not file.exists() and n not in [2,3,6]):continue
  if file.exists() and get(file).get('downloaded'):continue
  j=query('/v1/jobs/'+rid);req=j['request'];assert req['model']==model and req['prompt']==x['prompt'] and req['options']==x['options']
  meta=dict(id=rid,state=j['state'],error=j.get('error'),artifacts=j.get('artifacts',[]))
  if j.get('artifacts'):
   target=folder/f'take{n:03}'
   files=log.invoke('media_generation_service','download',dict(job_id=rid,target=str(target)),lambda:client.download(rid,target))
   for path in target.glob('*'):
    if path.suffix.lower() not in ['.mp3','.wav','.aac','.m4a','.flac']:continue
    d=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True);assert d>.12
    meta.update(downloaded=path.relative_to(R).as_posix(),seconds=d,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
  dump(file,meta);print(n,meta.get('downloaded',j['state']),flush=True)