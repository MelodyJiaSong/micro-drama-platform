from shoot15 import *
from concurrent.futures import ThreadPoolExecutor,as_completed
def go():
 assert read(run11/'cold.json')['report']['conclusion'].lstrip('*').startswith('通过')
 if not (run11/'ready.json').exists():package()
 assert sha(run11/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=run11;shoot.groups=keys;shoot.pack=pack6;shoot.auth=auth;shoot.scope=read(run11/'scope.json')
 for k in keys:
  if not shoot.ledger(k).exists():shoot.guard(k)
 assert not shot_take.filming_checks(ep,keys)
 with ThreadPoolExecutor(2)as pool,ThreadPoolExecutor(4)as waiter:
  fs=[pool.submit(shoot.submit,keys[i])for i in (0,3,2,1)];pending=[]
  for fut in as_completed(fs):
   item=fut.result()
   if item['status']=='pending':pending.append(waiter.submit(shoot.collect,item))
  for f in as_completed(pending):f.result()
if __name__=='__main__':go()
