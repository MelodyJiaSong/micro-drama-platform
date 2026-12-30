from pathlib import Path
import sys,uuid,json,time
I=Path(__file__).resolve().parent;sys.path.insert(0,str(I.parents[4]))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
p=I.parent/'cue/_internal/score';client=MediaClient();log=RequestLog(p)
m='jimeng_music'
def get(uri):return log.invoke('media_generation_service','GET '+uri,{'path':uri},lambda:client.request('GET',uri))
assert any(x['available']and x['id']==m for x in get('/v1/models')['models'])
for k,msg in [('chase','夜袭牛家村。全原创南宋武侠电影纯器乐动作配乐，130 BPM，开头一记低沉战鼓，急速马蹄般梆子、小鼓、低弦断奏交错，拨弦琵琶急轮，锣声突然止住，又爆发。压迫、危险、惊惶，节奏清晰，动态起伏。无歌声吟唱，不引用任何现存旋律。'),('farewell','放开的手。全原创电影纯器乐慢板，黎明前夫妻生离，稀疏古琴与深沉大提琴低音，二胡独奏弦上细颤，心痛与克制，没有鼓和流行节拍，无人声、无吟唱，不引用既有旋律，尾音留白。')]:
 q=p/(k+'.json');rid=str(uuid.uuid5(uuid.NAMESPACE_URL,'shediao-ep01-v2-'+msg))
 req=dict(model=m,request_id=rid,prompt=msg,options={},authorization='用户明确授权第一集全套声音与配乐及音频积分消耗')
 if not q.exists():
  q.write_text(json.dumps(req,ensure_ascii=False),'utf8')
  j=log.invoke('media_generation_service','POST /v1/jobs',req,lambda:client.generate(**req))
 print(k,rid,flush=True)
for a in range(18):
 waiting=0
 for k in ['chase','farewell']:
  if list((p/k).glob('*.wav')):continue
  rid=json.loads((p/(k+'.json')).read_text('utf8'))['request_id']
  j=get('/v1/jobs/'+rid);print(k,j['state'],flush=True)
  if j.get('artifacts'):log.invoke('media_generation_service','download',{'id':rid},lambda:client.download(rid,p/k))
  elif j['state'] in ('running','queued'):waiting+=1
 if not waiting:break
 time.sleep(30)