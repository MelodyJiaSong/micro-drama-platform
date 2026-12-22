from innbase import *
from asr import voicecheck
from concurrent.futures import ThreadPoolExecutor
def pull(k):
 f=d/'ledger'/('ep1_s2_'+k+'.json')
 for _ in range(360):
  try:r=read(f)
  except Exception:r={}
  if r.get('status')in ('stored','failed','check'):break
  time.sleep(6)
 if r.get('status')!='stored':print(k,r.get('status'));return
 file=root/r['path'];assert sha(file)==r['sha']
 sheet(file,'inn'+k,0,float(r['streams'][0]['duration']),2,207,5)
 print(k,'sheet',stamp())
 v=voicecheck(k,file)
 print(k,v['text'] if v else '未转写')
with ThreadPoolExecutor(5)as pool:list(pool.map(pull,['g'+str(i) for i in range(1,6)]))

