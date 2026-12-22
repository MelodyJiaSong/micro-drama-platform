from make3 import *
import asr3
from common_s import RequestLog
from tools.gen_turntable_videos import video_url
fix=q/'seated';k=key('s6g1');p=fix/'ledger'/(k+'.json')
for _ in range(230):
 row=read(p)
 if row['status']=='stored':break
 if row['status']!='pending':raise ValueError(row['status'])
 if row.get('remote')=='success' and (datetime.now()-datetime.fromisoformat(row['checked'])).total_seconds()>100:
  sid=row['sid'];state=shot_take.query(ep,sid,None);url=video_url(state);assert url
  fp=fix/'recovered.mp4'
  RequestLog(ep).download('dreamina',url,fp,timeout=200,attempt=4)
  assert not shot_take.media_problem(fp,14)
  if read(p)['status']=='stored':row=read(p);break
  receipt=read(shot_take.pending_file(ep,k,sid,'final'));assert receipt['manifest']['prompt_sha256']==row['prompt']
  take=[t.parent for t in (live(k).parent/'renders').glob('*/generation.json')if read(t)['submit_id']==sid]
  folder=take[0]if take else shot_take.make_take(ep,k,sid,fp,row['credits'],'seedance2.5',(receipt['prompt'],receipt['manifest']),meta=receipt['meta'])
  movie=folder/read(folder/'generation.json')['video'];assert sha(movie)==sha(fp)
  row.update(status='stored',path=rel(movie),streams=probe(fp)['streams'],sha=sha(fp),saved=stamp());save(p,row);break
 time.sleep(5)
assert row['status']=='stored'
f=root/row['path'];assert sha(f)==row['sha'];assert read(live(k)/'manifest.json')['prompt_sha256']==row['prompt']
screen.work=q;screen.sheet(f,'seat',1.5,0,None,220,5)
asr3.work=fix;print(f.name);tr=asr3.voicecheck('s6g1',f);print(tr['text'])
