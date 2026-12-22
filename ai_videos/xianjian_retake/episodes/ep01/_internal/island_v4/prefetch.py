from send import *
import time
from concurrent.futures import ThreadPoolExecutor
def load(k):
 f=run11/'ledger'/(k+'.json')
 for u in range(28):
  row=read(f)
  if row['status']!='pending' or row.get('checked'):return
  sid=row['sid'];s=shot_take.query(ep,sid,None)
  status=s.get('gen_status')
  print(stamp(),k,status,flush=True)
  if status=='success'and shoot.video_url(s):
   cache=run11/'staging'/k
   if read(f).get('checked') or cache.exists():return
   cache.mkdir(parents=True,exist_ok=True)
   part=cache/'prefetch.mp4';dest=cache/(k+'_'+sid[:8]+'.mp4')
   RequestLog(ep).download('dreamina',shoot.video_url(s),part,timeout=300,attempt=1)
   err=shot_take.media_problem(part,read(run11/'timeline.json')[k]['seconds']);assert not err,err
   if not dest.exists():part.replace(dest)
   print(stamp(),k,'cached',flush=True)
   return
  if status in ('fail','failed'):return
  time.sleep(46)
with ThreadPoolExecutor(max_workers=5)as pool:list(pool.map(load,keys[::-1]))
