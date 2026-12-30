from breezerelease import *
import time,shutil
shoot.work=T;shoot.groups=keys;shoot.pack=pack;shoot.auth=auth;shoot.scope=rd(T/'scope.json')
def pull(k):
 file=shoot.ledger(k);row=rd(file)
 if row['status']!='pending':return
 assert row.get('remote')=='success'
 sid=row['sid']; d=T/'staging'/k;dest=d/(k+'_'+sid[:8]+'.mp4')
 for j in range(4):
  tmp=d/('asset_pull%d'%j)
  if not tmp.is_dir():
   try:
    z=shot_take.query(E,sid,tmp);print(k,j,z.get('gen_status'),flush=True)
   except Exception as err:print(k,str(err)[:110],flush=True)
  for f in tmp.rglob('*.mp4'):
   if shot_take.media_problem(f,shoot.scope['packs'][k]['duration']):continue
   if rd(file)['status']!='pending':return
   shutil.copy2(f,dest);shoot.collect(row);return
  time.sleep(6)
 print('retrieve unresolved',k,flush=True)
if __name__=='__main__':
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(3) as pool:list(pool.map(pull,sys.argv[1:]))

