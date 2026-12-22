from audition import *
def grab(i):
 f=screen/f'receipt{i}.json'
 try:
  if not f.exists():return
  r=read(f)
  if r.get('done')or not r.get('sid')or r.get('state')=='fail':return
  result=fetch(i)
  if result.get('done') or result.get('state')=='fail':print(i,result.get('state'),result.get('mean'),flush=True)
 except Exception as e:print('collect',i,str(e)[:70],flush=True)
for j in range(int(sys.argv[1])):
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(grab,[4,5,6,35,37,*roster]))
 states=[read(f)for f in screen.glob('receipt*.json')]
 print(time.strftime('%H:%M:%S'),len(states),sum(bool(s.get('done'))for s in states),flush=True)
 if len(states)>=36 and all(s.get('done') or s.get('state')=='fail'for s in states):break
 if j+1<int(sys.argv[1]):time.sleep(55)
