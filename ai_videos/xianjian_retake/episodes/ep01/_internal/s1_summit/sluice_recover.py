from sluice_shoot import *
from tools.gen_turntable_videos import video_url
def recover(name):
 k='ep1_s1_'+name;p=shoot.ledger(k)
 row=read(p);sid=row['sid']
 if row['status']=='stored':return
 result=shot_take.query(ep,sid,None)
 print(k,result.get('gen_status'),str(result.get('queue_info',{}).get('queue_status')),flush=True)
 if result['gen_status']!='success' or not video_url(result) or read(p)['status']=='stored':return
 target=out/'staging'/k/'refresh.mp4'
 target.parent.mkdir(parents=True,exist_ok=True)
 if not target.exists():
  RequestLog(ep).download('dreamina',video_url(result),target,timeout=180,attempt=2)
 assert not shot_take.media_problem(target,shoot.scope['packs'][k]['duration'])
 print('refresh OK',k,target.stat().st_size,flush=True)
 save(target.with_suffix('.json'),dict(submit_id=sid,source=rel(target),sha=sha(target)))
 if read(p)['status']=='stored':
  print('already in ledger');return
 receipt=read(shot_take.pending_file(ep,k,sid,'final'))
 assert receipt['manifest']['prompt_sha256']==row['prompt']
 exists=[t.parent for t in (pack(k).parent/'renders').glob('*/generation.json') if read(t)['submit_id']==sid]
 if not exists and read(p)['status']=='stored':return
 folder=exists[0]if exists else shot_take.make_take(ep,k,sid,target,row['credits'],'seedance2.5',(receipt['prompt'],receipt['manifest']),meta=receipt['meta'])
 movie=folder/read(folder/'generation.json')['video']
 assert sha(movie)==sha(target)
 row.update(status='stored',remote='success',path=rel(movie),streams=probe(movie)['streams'],sha=sha(movie),saved=stamp(),recovered=True)
 save(p,row)
if __name__=='__main__':
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(3)as pool:list(pool.map(recover,sys.argv[1:]))

