from live_plan import *
import screen,sluice_tools
screen.work=sluice_tools.work=t
import time
def inspect_media(k):
 r=read(t/'ledger'/('ep1_s1_'+k+'.json'))
 assert r['status']=='stored'
 f=root/r['path']
 assert sha(f)==r['sha']
 screen.sheet(f,k,2,w=254,cols=5)
 print(stamp(),k,'overview',flush=True)
 for tag,start,end,rate in ([('step',0,4,6),('attack',6,14,3),('in',17,20,4)]if k=='g1'else [('rise',0,4,3),('swing',6,11,4),('reach',10,15,5)]):
  screen.sheet(f,tag,rate,start,end-start,w=307,cols=4 if (end-start)*rate%4==0 else 5)
 screen.analyze(k)
 try:
  check=sluice_tools.voicecheck(k,f)
  print(stamp(),k,'ASR',str(check and check.get('text',''))[:160],flush=True)
 except Exception as err:print(stamp(),'voice not verified',k,str(err)[:160],flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(2)as pool:
  todo=set(selected);jobs=[]
  for ix in range(385):
   for k in list(todo):
    f=t/'ledger'/(k+'.json')
    if not f.exists():continue
    r=read(f)
    if r['status']=='stored':jobs.append(pool.submit(inspect_media,k.split('_')[-1]));todo.remove(k)
    elif r['status']in ['failed','check']:todo.remove(k)
   if not todo:break
   time.sleep(5)
  for future in jobs:future.result()

