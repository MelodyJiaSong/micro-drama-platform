from send import *
from concurrent.futures import ThreadPoolExecutor
import time
shoot.work=run11;shoot.groups=keys;shoot.pack=pack6;shoot.auth=auth;shoot.scope=read(run11/'scope.json')
def go(k):
 p=shoot.ledger(k);j=read(p)
 if j['status']!='pending':return
 assert j['remote']=='success'
 sid=j['sid'];base=run11/'staging'/k
 dest=base/(k+'_'+sid[:8]+'.mp4')
 for i in range(4):
  tmp=base/f'pull{i}'
  if not tmp.exists():
   print(stamp(),'retrieve',k,i,flush=True)
   try:
    z=shot_take.query(ep,sid,tmp);print(k,z.get('gen_status'),str(z.get('raw',''))[-150:],flush=True)
   except Exception as e:print(k,str(e)[:170],flush=True)
  for f in tmp.rglob('*.mp4'):
   err=shot_take.media_problem(f,shoot.scope['packs'][k]['duration'])
   if err:print(k,'failed',str(err)[:75],flush=True);continue
   assert read(p)['status']=='pending'
   shutil.copy2(f,dest);shoot.collect(j);return
  time.sleep(7)
 print(k,'no downloaded movie',flush=True)
with ThreadPoolExecutor(2)as pool:list(pool.map(go,keys))
