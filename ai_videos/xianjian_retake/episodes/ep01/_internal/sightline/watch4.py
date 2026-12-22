from current import *
q=l;keys=keys2
import asr3
from concurrent.futures import ThreadPoolExecutor
screen.work=q;asr3.work=q
def pull(k):
 f=q/'ledger'/(k+'.json')
 for _ in range(650):
  try:r=read(f)
  except Exception:r={}
  if r.get('status')in ('stored','failed','check'):break
  time.sleep(6)
 if r.get('status')!='stored':print(k,r.get('status'));return
 file=root/r['path'];assert sha(file)==r['sha']
 u=part(k);screen.sheet(file,u,1.20,0,None,190,5)
 print(u,'sheet',stamp())
 try:
  v=asr3.voicecheck(u,file)
  print(u,v['text'] if v else '未转写')
 except Exception as ex:print('ASR error',k,str(ex)[:170])
with ThreadPoolExecutor(7)as pool:list(pool.map(pull,[key(x)for x in sys.argv[1:]]or keys))
