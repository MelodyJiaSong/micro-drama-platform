from gate53 import *
def recover(k):
 assert k in keys
 d=W/k
 s=read(d/'status.json');r=read(d/'receipt.json')
 assert s['sid']==r['submit_id'] and s['status']=='fail' and '不消耗积分'in s['reason']
 assert not list(d.glob('*.mp4')) and not (d/'video.json').exists()
 assert not list(d.glob('failed-*'))
 sid=s['sid']
 q=shot_take.query(E,sid,None)
 assert q['gen_status']=='fail'and '不消耗积分'in str(q['fail_reason'])and not video_url(q)
 assert sha(F)==sha(W/'ready.json')and read(d/'manifest.json')==groups[keys.index(k)]
 a=d/('failed-'+sid);a.mkdir()
 stamp=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(a)))
 save(a/'audit.json',dict(original=sid,query=now(),reason=q['fail_reason'],status=q['gen_status'],retry=stamp,manifest=sha(d/'manifest.json'),limit='首条无成片且回执明确未扣费，原样恢复此镜一次。'))
 for name in ('err.txt','dispatch_error.txt','receipt.txt','receipt.json','sent.json','status.json'):
  f=d/name
  if f.exists():f.rename(a/name)
 os.environ['MEDIA_GENERATION_ATTEMPT']=stamp
 send(k)
 save(a/'result.json',dict(original=sid,new=read(d/'receipt.json')['submit_id'],time=now()))
if __name__=='__main__':recover(sys.argv[1])
