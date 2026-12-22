from current import *
q=l;keys=keys2
from common_s import RequestLog
from tools.gen_turntable_videos import video_url
def fetch(u,attempt):
 k=key(u);p=q/'ledger'/(k+'.json');row=read(p)
 if row['status']=='stored':print('stored',u);return
 assert row['remote']=='success';sid=row['sid'];sd=q/'restore'/u/str(attempt)
 sd.mkdir(exist_ok=True,parents=True);target=sd/'fresh.mp4'
 if not target.exists():
  state=shot_take.query(ep,sid,None);assert state.get('gen_status')=='success'
  url=video_url(state);assert url
  RequestLog(ep).download('dreamina',url,target,timeout=210,attempt=attempt)
 err=shot_take.media_problem(target,jobs()[k]['duration'])
 print('recovery',u,target.stat().st_size,err,flush=True)
 if err:return
 save(sd/'verified.json',dict(path=rel(target),sha=sha(target),sid=sid))
if __name__=='__main__':fetch(sys.argv[1],int(sys.argv[2]))
